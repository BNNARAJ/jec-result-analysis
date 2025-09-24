"""
JEC Result Analysis Package

A Python package for automated extraction and analysis of student results 
from Jabalpur Engineering College (JEC) examination portal.

Author: Prabal Pratap Singh Rathore
Course: B.Tech Artificial Intelligence and Data Science
Roll No: 0201AI221051

Features:
- Automated web scraping with Selenium
- CAPTCHA solving using Google Cloud Vision API
- Data processing and cleaning
- Interactive visualization support
"""

__version__ = "1.0.0"
__author__ = "Prabal Pratap Singh Rathore"

# Package imports
from .scraper import JECScraper
from .captcha import CAPTCHASolver
from .parser import ResultParser
from .analysis import ResultAnalyzer

__all__ = [
    "JECScraper",
    "CAPTCHASolver", 
    "ResultParser",
    "ResultAnalyzer"
]