"""
Selenium-based scraper for the JEC results portal.

This class encapsulates the flows seen in the notebooks:
- Navigate to program selection
- Enter roll number and semester
- Download captcha image and solve it via CAPTCHASolver
- Submit and capture result page DOM for parsing
"""
from __future__ import annotations

import os
import time
import urllib.request
from dataclasses import dataclass
from typing import Optional, Tuple, List, Dict

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import UnexpectedAlertPresentException, NoSuchElementException

from .captcha import CAPTCHASolver
from .utils.config import load_config, get_setting
from .utils.logging_utils import get_logger, log_function_call


logger = get_logger(__name__)


@dataclass
class JECScraper:
    base_url: str
    chromedriver_path: str
    page_load_timeout: int = 30
    implicit_wait: int = 10
    headless: bool = False
    window_size: Tuple[int, int] = (1920, 1080)
    temp_captcha_path: str = "c.jpg"

    driver: Optional[webdriver.Chrome] = None

    @classmethod
    def from_config(cls, config_path: Optional[str] = None) -> "JECScraper":
        cfg = load_config(config_path)
        base_url = get_setting(cfg, "portal.base_url")
        chromedriver_path = get_setting(cfg, "webdriver.chromedriver_path")
        page_load_timeout = int(get_setting(cfg, "webdriver.page_load_timeout", 30))
        implicit_wait = int(get_setting(cfg, "webdriver.implicit_wait", 10))
        headless = bool(get_setting(cfg, "webdriver.headless", False))
        window_size = tuple(get_setting(cfg, "webdriver.window_size", [1920, 1080]))
        temp_captcha_path = get_setting(cfg, "captcha.temp_image_path", "c.jpg")
        return cls(
            base_url=base_url,
            chromedriver_path=chromedriver_path,
            page_load_timeout=page_load_timeout,
            implicit_wait=implicit_wait,
            headless=headless,
            window_size=(int(window_size[0]), int(window_size[1])),
            temp_captcha_path=temp_captcha_path,
        )

    def _build_driver(self) -> webdriver.Chrome:
        options = webdriver.ChromeOptions()
        if self.headless:
            options.add_argument("--headless=new")
        options.add_argument(f"--window-size={self.window_size[0]},{self.window_size[1]}")
        service = Service(executable_path=self.chromedriver_path)
        driver = webdriver.Chrome(service=service, options=options)
        driver.set_page_load_timeout(self.page_load_timeout)
        driver.implicitly_wait(self.implicit_wait)
        return driver

    @log_function_call(logger)
    def open(self):
        if self.driver is None:
            self.driver = self._build_driver()
        self.driver.get(self.base_url)

    @log_function_call(logger)
    def select_course(self):
        # Based on notebooks: ID "radlstProgram_1" was used
        assert self.driver is not None
        self.driver.find_element(By.ID, "radlstProgram_1").click()

    @log_function_call(logger)
    def enter_roll_and_sem(self, roll: str, semester: str):
        assert self.driver is not None
        self.driver.find_element(By.ID, "txtrollno").clear()
        self.driver.find_element(By.ID, "txtrollno").send_keys(roll)
        self.driver.find_element(By.ID, "drpSemester").send_keys(semester)

    @log_function_call(logger)
    def _download_captcha(self) -> None:
        assert self.driver is not None
        if os.path.exists(self.temp_captcha_path):
            os.remove(self.temp_captcha_path)
        src = self.driver.find_element(By.XPATH, '//*[@id="pnlCaptcha"]/table/tbody/tr[1]/td/div/img').get_attribute("src")
        urllib.request.urlretrieve(src, self.temp_captcha_path)

    @log_function_call(logger)
    def solve_and_submit_captcha(self, solver: CAPTCHASolver):
        assert self.driver is not None
        self._download_captcha()
        image_bytes = CAPTCHASolver.read_file(self.temp_captcha_path)
        solved = solver.solve(image_bytes)
        self.driver.find_element(By.ID, "TextBox1").clear()
        self.driver.find_element(By.ID, "TextBox1").send_keys(solved)
        time.sleep(1.5)
        self.driver.find_element(By.ID, "btnviewresult").click()

    @log_function_call(logger)
    def extract_tables(self) -> Dict[str, List]:
        """
        Extracts the two result tables the notebooks reference:
        - Student info table (class 'mytable')
        - Subjects/grades table (class 'gridview')
        Returns a dict with keys: student_info, subjects_rows, footer_row
        """
        assert self.driver is not None
        data = {"student_info": [], "subjects_rows": [], "footer_row": []}

        # Student info table
        table1 = self.driver.find_element(By.CLASS_NAME, "mytable")
        rows1 = table1.find_elements(By.TAG_NAME, "tr")
        for row in rows1:
            cells = row.find_elements(By.TAG_NAME, "td")
            if len(cells) >= 2:
                data["student_info"].append(cells[1].text)

        # Subjects table
        table2 = self.driver.find_element(By.CLASS_NAME, "gridview")
        rows2 = table2.find_elements(By.TAG_NAME, "tr")
        for row in rows2:
            cells = row.find_elements(By.TAG_NAME, "td")
            row_data = [cell.text for cell in cells]
            if row_data:
                data["subjects_rows"].append(row_data)

        # Footer row (GPA/Result)
        xpath_row = '//*[@id="pnlDetailsGrading"]/table/tbody/tr[4]/td/table/tbody/tr[2]'
        try:
            row_element = self.driver.find_element(By.XPATH, xpath_row)
            cells = row_element.find_elements(By.TAG_NAME, "td")
            for i in range(min(2, len(cells))):
                data["footer_row"].append(cells[i].text)
        except NoSuchElementException:
            logger.warning("Footer row not found via XPath; continuing without it.")

        return data

    @log_function_call(logger)
    def reset_form(self):
        assert self.driver is not None
        self.driver.find_element(By.ID, "btnReset").send_keys(Keys.ENTER)

    @log_function_call(logger)
    def close(self):
        if self.driver is not None:
            try:
                self.driver.quit()
            finally:
                self.driver = None
