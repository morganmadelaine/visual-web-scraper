"""
Visual Web Scraper
==================

Intelligent web scraping tool using computer vision to extract data 
from visual interfaces without APIs.

Author: Morgan Madelaine
License: MIT
"""

__version__ = "1.0.0"
__author__ = "Morgan Madelaine"

from .scraper import VisualScraper
from .vision import VisionEngine
from .automation import AutomationController
from .data_processor import DataProcessor

__all__ = [
    "VisualScraper",
    "VisionEngine",
    "AutomationController",
    "DataProcessor",
]
