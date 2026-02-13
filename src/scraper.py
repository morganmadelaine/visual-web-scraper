"""
Main Visual Scraper Module
Orchestrates computer vision, automation, and data processing
"""

import yaml
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
from selenium.webdriver.common.by import By
from loguru import logger

from .vision import VisionEngine
from .automation import AutomationController
from .data_processor import DataProcessor


class VisualScraper:
    """
    Main scraper class that coordinates:
    - Browser automation
    - Computer vision analysis
    - Data extraction and processing
    """
    
    def __init__(self, config_path: str = "config/config.yaml"):
        """
        Initialize Visual Scraper
        
        Args:
            config_path: Path to configuration YAML file
        """
        self.config = self._load_config(config_path)
        self._setup_logging()
        
        # Initialize components
        self.vision = VisionEngine(self.config)
        self.automation = AutomationController(self.config)
        self.data_processor = DataProcessor(self.config)
        
        # Storage paths
        self.raw_path = Path(self.config["storage"]["local"]["raw_path"])
        self.processed_path = Path(self.config["storage"]["local"]["processed_path"])
        self.raw_path.mkdir(parents=True, exist_ok=True)
        self.processed_path.mkdir(parents=True, exist_ok=True)
        
        logger.info("VisualScraper initialized successfully")
    
    def _load_config(self, config_path: str) -> Dict:
        """Load configuration from YAML file"""
        try:
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
            logger.info(f"Configuration loaded from: {config_path}")
            return config
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            raise
    
    def _setup_logging(self) -> None:
        """Configure logging based on config"""
        log_config = self.config.get("logging", {})
        
        logger.add(
            log_config.get("file", "logs/scraper.log"),
            rotation=log_config.get("rotation", "10 MB"),
            retention=log_config.get("retention", "7 days"),
            level=log_config.get("level", "INFO"),
            format=log_config.get("format", "{time} | {level} | {message}")
        )
    
    def scrape_target(
        self, 
        target_name: str,
        save_screenshot: bool = True
    ) -> Optional[Dict[str, Any]]:
        """
        Scrape data from a configured target
        
        Args:
            target_name: Name of target in config (e.g., 'real_estate', 'stock_market')
            save_screenshot: Whether to save screenshots
            
        Returns:
            Extracted data dictionary or None
        """
        try:
            # Get target configuration
            target_config = self.config["targets"].get(target_name)
            
            if not target_config:
                logger.error(f"Target '{target_name}' not found in configuration")
                return None
            
            if not target_config.get("enabled", True):
                logger.info(f"Target '{target_name}' is disabled")
                return None
            
            logger.info(f"Starting scrape for target: {target_config['name']}")
            
            # Navigate to URL
            url = target_config["url"]
            if not self.automation.navigate_to(url):
                logger.error(f"Failed to navigate to {url}")
                return None
            
            # Take full page screenshot
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            screenshot_path = None
            
            if save_screenshot:
                screenshot_path = self.raw_path / f"{target_name}_{timestamp}_full.png"
                full_screenshot = self.automation.take_screenshot(str(screenshot_path))
            else:
                full_screenshot = self.automation.take_screenshot()
            
            logger.info("Full page screenshot captured")
            
            # Extract data using selectors
            extracted_data = {}
            selectors = target_config.get("selectors", {})
            
            for field_name, selector in selectors.items():
                try:
                    # Try to get text directly from element
                    text = self.automation.get_element_text(By.CSS_SELECTOR, selector)
                    
                    if text:
                        extracted_data[field_name] = text
                        logger.debug(f"Extracted {field_name}: {text}")
                    else:
                        logger.warning(f"No text found for selector: {selector}")
                        
                except Exception as e:
                    logger.warning(f"Failed to extract {field_name}: {e}")
            
            # Extract data from screenshot area using OCR
            screenshot_area = target_config.get("screenshot_area")
            if screenshot_area:
                x = screenshot_area["x"]
                y = screenshot_area["y"]
                width = screenshot_area["width"]
                height = screenshot_area["height"]
                
                # Capture region
                region_screenshot = self.automation.take_screenshot(region=(x, y, width, height))
                
                # Save region screenshot
                if save_screenshot:
                    region_path = self.raw_path / f"{target_name}_{timestamp}_region.png"
                    region_screenshot.save(str(region_path))
                
                # Extract text using OCR
                ocr_result = self.vision.extract_text(region_screenshot)
                extracted_data["ocr_text"] = ocr_result["text"]
                extracted_data["ocr_confidence"] = ocr_result["confidence"]
                
                logger.info(f"OCR extracted: {ocr_result['text'][:100]}...")
            
            # Process and parse extracted data
            processed_data = self._process_extracted_data(
                extracted_data, 
                target_name
            )
            
            # Add metadata
            processed_data["target"] = target_name
            processed_data["url"] = url
            processed_data["scraped_at"] = datetime.now().isoformat()
            processed_data["screenshot_path"] = str(screenshot_path) if screenshot_path else None
            
            logger.info(f"Scrape completed for {target_name}")
            return processed_data
            
        except Exception as e:
            logger.error(f"Scraping failed for {target_name}: {e}")
            return None
    
    def _process_extracted_data(
        self, 
        raw_data: Dict[str, Any],
        target_name: str
    ) -> Dict[str, Any]:
        """
        Process and parse raw extracted data
        
        Args:
            raw_data: Raw extracted data
            target_name: Name of target
            
        Returns:
            Processed data dictionary
        """
        processed = {}
        
        # Parse based on target type
        if target_name == "real_estate":
            # Parse price
            if "price" in raw_data:
                price_data = self.data_processor.parse_price(raw_data["price"])
                if price_data:
                    processed["price_value"] = price_data["value"]
                    processed["currency"] = price_data["currency"]
            
            # Clean title and location
            if "title" in raw_data:
                processed["title"] = self.data_processor.clean_text(raw_data["title"])
            if "location" in raw_data:
                processed["location"] = self.data_processor.clean_text(raw_data["location"])
        
        elif target_name == "stock_market":
            # Parse stock price
            if "price" in raw_data:
                price = self.data_processor.parse_number(raw_data["price"])
                if price:
                    processed["stock_price"] = price
            
            # Parse percentage change
            if "change" in raw_data:
                change = self.data_processor.parse_percentage(raw_data["change"])
                if change:
                    processed["price_change_pct"] = change
            
            # Parse volume
            if "volume" in raw_data:
                volume = self.data_processor.parse_number(raw_data["volume"])
                if volume:
                    processed["volume"] = volume
        
        # Keep raw data for reference
        processed["raw_data"] = raw_data
        
        return processed
    
    def scrape_multiple_targets(
        self,
        target_names: Optional[List[str]] = None,
        save_screenshots: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Scrape multiple targets sequentially
        
        Args:
            target_names: List of target names (None = all enabled)
            save_screenshots: Whether to save screenshots
            
        Returns:
            List of scraped data dictionaries
        """
        results = []
        
        # Get all enabled targets if not specified
        if target_names is None:
            target_names = [
                name for name, config in self.config["targets"].items()
                if config.get("enabled", True)
            ]
        
        logger.info(f"Starting scrape for {len(target_names)} targets")
        
        # Setup browser once for all targets
        self.automation.setup_browser()
        
        try:
            for target_name in target_names:
                logger.info(f"Processing target: {target_name}")
                
                result = self.scrape_target(target_name, save_screenshots)
                
                if result:
                    results.append(result)
                    logger.info(f"Successfully scraped {target_name}")
                else:
                    logger.warning(f"Failed to scrape {target_name}")
                
                # Delay between targets
                time.sleep(2)
        
        finally:
            # Cleanup
            self.automation.close_browser()
        
        logger.info(f"Scraping completed. {len(results)} targets successful")
        return results
    
    def save_results(
        self, 
        results: List[Dict[str, Any]],
        filename_prefix: str = "scraped_data"
    ) -> bool:
        """
        Save scraping results to file
        
        Args:
            results: List of scraped data
            filename_prefix: Prefix for output filename
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not results:
                logger.warning("No results to save")
                return False
            
            # Create DataFrame
            df = self.data_processor.create_dataframe(results)
            
            # Generate filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filepath = self.processed_path / f"{filename_prefix}_{timestamp}"
            
            # Export based on config
            success = self.data_processor.export_data(df, str(filepath))
            
            if success:
                logger.info(f"Results saved successfully: {filepath}")
            
            return success
            
        except Exception as e:
            logger.error(f"Failed to save results: {e}")
            return False
    
    def run(
        self,
        targets: Optional[List[str]] = None,
        save_screenshots: bool = True,
        save_results: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Main execution method - scrape targets and save results
        
        Args:
            targets: List of target names to scrape
            save_screenshots: Whether to save screenshots
            save_results: Whether to save results to file
            
        Returns:
            List of scraped data
        """
        logger.info("=" * 60)
        logger.info("Visual Web Scraper - Starting execution")
        logger.info("=" * 60)
        
        # Scrape targets
        results = self.scrape_multiple_targets(targets, save_screenshots)
        
        # Save results
        if save_results and results:
            self.save_results(results)
        
        logger.info("=" * 60)
        logger.info(f"Execution completed - {len(results)} targets scraped")
        logger.info("=" * 60)
        
        return results


# CLI entry point
def main():
    """Command-line interface for Visual Scraper"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Visual Web Scraper")
    parser.add_argument(
        "--config", 
        default="config/config.yaml",
        help="Path to configuration file"
    )
    parser.add_argument(
        "--targets",
        nargs="+",
        help="Specific targets to scrape (default: all enabled)"
    )
    parser.add_argument(
        "--no-screenshots",
        action="store_true",
        help="Disable screenshot saving"
    )
    parser.add_argument(
        "--no-save",
        action="store_true",
        help="Don't save results to file"
    )
    
    args = parser.parse_args()
    
    # Initialize and run scraper
    scraper = VisualScraper(config_path=args.config)
    scraper.run(
        targets=args.targets,
        save_screenshots=not args.no_screenshots,
        save_results=not args.no_save
    )


if __name__ == "__main__":
    main()
