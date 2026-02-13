"""
Unit tests for Visual Web Scraper
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
import numpy as np
from PIL import Image

from src.vision import VisionEngine
from src.automation import AutomationController
from src.data_processor import DataProcessor
from src.scraper import VisualScraper


# Fixtures
@pytest.fixture
def sample_config():
    """Sample configuration for testing"""
    return {
        "browser": {
            "type": "chrome",
            "headless": True,
            "window_size": [1920, 1080]
        },
        "ocr": {
            "engine": "tesseract",
            "languages": ["eng"],
            "confidence_threshold": 60
        },
        "automation": {
            "click_delay": 0.5,
            "wait_after_load": 2
        },
        "data": {
            "output_format": "csv",
            "number_parsing": {
                "decimal_separator": ",",
                "thousands_separator": " "
            }
        },
        "storage": {
            "local": {
                "raw_path": "data/raw",
                "processed_path": "data/processed"
            }
        },
        "logging": {
            "level": "INFO"
        },
        "targets": {
            "test_target": {
                "name": "Test Target",
                "url": "https://example.com",
                "enabled": True,
                "selectors": {
                    "price": ".price"
                }
            }
        }
    }


@pytest.fixture
def sample_image():
    """Create a sample image for testing"""
    img_array = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
    return Image.fromarray(img_array)


# VisionEngine Tests
class TestVisionEngine:
    """Tests for VisionEngine class"""
    
    def test_initialization(self, sample_config):
        """Test VisionEngine initialization"""
        vision = VisionEngine(sample_config)
        assert vision.ocr_engine == "tesseract"
        assert vision.confidence_threshold == 60
    
    def test_preprocess_image(self, sample_config, sample_image):
        """Test image preprocessing"""
        vision = VisionEngine(sample_config)
        processed = vision.preprocess_image(sample_image)
        
        assert isinstance(processed, np.ndarray)
        assert len(processed.shape) == 2  # Grayscale
    
    @patch('pytesseract.image_to_data')
    def test_extract_text_tesseract(self, mock_tesseract, sample_config, sample_image):
        """Test Tesseract OCR extraction"""
        # Mock Tesseract output
        mock_tesseract.return_value = {
            'text': ['Test', 'Price', '123'],
            'conf': [85, 90, 88]
        }
        
        vision = VisionEngine(sample_config)
        result = vision.extract_text_tesseract(sample_image)
        
        assert isinstance(result, dict)
        assert 'text' in result
        assert 'confidence' in result
    
    def test_find_template(self, sample_config):
        """Test template matching"""
        vision = VisionEngine(sample_config)
        
        # Create sample images
        screenshot = np.random.randint(0, 255, (500, 500, 3), dtype=np.uint8)
        template = screenshot[100:200, 100:200]  # Extract a region
        
        result = vision.find_template(screenshot, template, threshold=0.5)
        
        assert result is not None
        assert len(result) == 4  # (x, y, width, height)


# DataProcessor Tests
class TestDataProcessor:
    """Tests for DataProcessor class"""
    
    def test_initialization(self, sample_config):
        """Test DataProcessor initialization"""
        processor = DataProcessor(sample_config)
        assert processor.decimal_sep == ","
        assert processor.thousands_sep == " "
    
    def test_parse_price_eur(self, sample_config):
        """Test EUR price parsing"""
        processor = DataProcessor(sample_config)
        
        result = processor.parse_price("1 234 567,89 €")
        
        assert result is not None
        assert result['value'] == 1234567.89
        assert result['currency'] == "EUR"
    
    def test_parse_price_usd(self, sample_config):
        """Test USD price parsing"""
        processor = DataProcessor(sample_config)
        
        result = processor.parse_price("$1,234,567.89")
        
        assert result is not None
        assert result['value'] == 1234567.89
        assert result['currency'] == "USD"
    
    def test_parse_number(self, sample_config):
        """Test number parsing"""
        processor = DataProcessor(sample_config)
        
        result = processor.parse_number("1 234,56")
        
        assert result == 1234.56
    
    def test_parse_percentage(self, sample_config):
        """Test percentage parsing"""
        processor = DataProcessor(sample_config)
        
        assert processor.parse_percentage("+2.5%") == 2.5
        assert processor.parse_percentage("-1.23%") == -1.23
    
    def test_clean_text(self, sample_config):
        """Test text cleaning"""
        processor = DataProcessor(sample_config)
        
        dirty_text = "  Hello   World!  \n  "
        clean = processor.clean_text(dirty_text)
        
        assert clean == "Hello World!"
    
    def test_create_dataframe(self, sample_config):
        """Test DataFrame creation"""
        processor = DataProcessor(sample_config)
        
        data = [
            {"price": 100, "title": "Item 1"},
            {"price": 200, "title": "Item 2"}
        ]
        
        df = processor.create_dataframe(data)
        
        assert len(df) == 2
        assert "price" in df.columns
        assert "scraped_at" in df.columns


# AutomationController Tests
class TestAutomationController:
    """Tests for AutomationController class"""
    
    def test_initialization(self, sample_config):
        """Test AutomationController initialization"""
        automation = AutomationController(sample_config)
        assert automation.browser_config["type"] == "chrome"
    
    @patch('selenium.webdriver.Chrome')
    def test_setup_browser(self, mock_chrome, sample_config):
        """Test browser setup"""
        automation = AutomationController(sample_config)
        automation.setup_browser()
        
        assert mock_chrome.called


# Integration Tests
class TestVisualScraper:
    """Integration tests for VisualScraper"""
    
    @patch('src.scraper.yaml.safe_load')
    @patch('builtins.open')
    def test_initialization(self, mock_open, mock_yaml, sample_config):
        """Test VisualScraper initialization"""
        mock_yaml.return_value = sample_config
        
        scraper = VisualScraper("config/config.yaml")
        
        assert scraper.vision is not None
        assert scraper.automation is not None
        assert scraper.data_processor is not None


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
