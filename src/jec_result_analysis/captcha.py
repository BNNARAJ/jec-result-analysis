"""
CAPTCHA solving utilities using Google Cloud Vision API.

This module wraps the Vision API to extract text from the JEC captcha image.
It supports credentials from config or GOOGLE_APPLICATION_CREDENTIALS env var.
"""
from __future__ import annotations

import io
import os
import time
from dataclasses import dataclass
from typing import Optional

from google.cloud import vision
from google.oauth2 import service_account

from .utils.config import load_config, get_setting
from .utils.logging_utils import get_logger, log_function_call


logger = get_logger(__name__)


@dataclass
class CAPTCHASolver:
    credentials_file: Optional[str] = None
    max_retries: int = 5
    retry_delay: float = 1.0

    @classmethod
    def from_config(cls, config_path: Optional[str] = None) -> "CAPTCHASolver":
        cfg = load_config(config_path)
        credentials_file = get_setting(cfg, "captcha.credentials_file")
        max_retries = int(get_setting(cfg, "captcha.max_retries", 5))
        retry_delay = float(get_setting(cfg, "captcha.retry_delay", 1))
        return cls(credentials_file=credentials_file, max_retries=max_retries, retry_delay=retry_delay)

    def _client(self) -> vision.ImageAnnotatorClient:
        if self.credentials_file:
            credentials = service_account.Credentials.from_service_account_file(self.credentials_file)
            return vision.ImageAnnotatorClient(credentials=credentials)
        # Fallback to env var GOOGLE_APPLICATION_CREDENTIALS
        return vision.ImageAnnotatorClient()

    @log_function_call(logger)
    def solve(self, image_bytes: bytes) -> str:
        """
        Solve the captcha and return the extracted text (uppercase, spaces removed).
        """
        attempt = 0
        while attempt < self.max_retries:
            attempt += 1
            try:
                client = self._client()
                image = vision.Image(content=image_bytes)
                response = client.text_detection(image=image)

                if response.error.message:
                    raise RuntimeError(response.error.message)

                extracted_text = ""
                for annotation in response.text_annotations:
                    extracted_text = annotation.description
                    break

                if not extracted_text:
                    raise ValueError("No text detected in captcha image")

                cleaned = extracted_text.upper().replace(" ", "").strip()
                logger.debug(f"Captcha extracted: raw='{extracted_text}', cleaned='{cleaned}'")
                return cleaned

            except Exception as e:
                logger.warning(f"Captcha solve attempt {attempt} failed: {e}")
                if attempt >= self.max_retries:
                    raise
                time.sleep(self.retry_delay)

    @staticmethod
    def read_file(path: str) -> bytes:
        with open(path, "rb") as f:
            return f.read()
