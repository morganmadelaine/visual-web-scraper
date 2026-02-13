"""
Browser Automation Controller
"""

import time
import pyautogui
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from typing import Dict, Optional, Tuple
from loguru import logger
from PIL import Image
import io


class AutomationController:
    """
    Handles browser automation and interaction:
    - Browser setup and control
    - Mouse and keyboard automation
    - Screenshot capture
    - Element interaction
    """
    
    def __init__(self, config: Dict):
        """
        Initialize Automation Controller
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.browser_config = config.get("browser", {})
        self.automation_config = config.get("automation", {})
        self.driver = None
        
        # PyAutoGUI settings
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = self.automation_config.get("click_delay", 0.5)
        
        logger.info("AutomationController initialized")
    
    def setup_browser(self) -> webdriver.Chrome:
        """
        Initialize and configure Selenium WebDriver
        
        Returns:
            Configured Chrome WebDriver instance
        """
        try:
            # Chrome options
            options = Options()
            
            if self.browser_config.get("headless", False):
                options.add_argument("--headless")
            
            # Window size
            width, height = self.browser_config.get("window_size", [1920, 1080])
            options.add_argument(f"--window-size={width},{height}")
            
            # User agent
            user_agent = self.browser_config.get("user_agent")
            if user_agent:
                options.add_argument(f"user-agent={user_agent}")
            
            # Additional options for stability
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--no-sandbox")
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option("useAutomationExtension", False)
            
            # Initialize driver
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)
            
            # Set implicit wait
            self.driver.implicitly_wait(10)
            
            logger.info("Chrome WebDriver initialized successfully")
            return self.driver
            
        except Exception as e:
            logger.error(f"Failed to initialize browser: {e}")
            raise
    
    def navigate_to(self, url: str) -> bool:
        """
        Navigate to URL and wait for page load
        
        Args:
            url: Target URL
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not self.driver:
                self.setup_browser()
            
            logger.info(f"Navigating to: {url}")
            self.driver.get(url)
            
            # Wait for page load
            wait_time = self.automation_config.get("wait_after_load", 2)
            time.sleep(wait_time)
            
            logger.info(f"Successfully loaded: {url}")
            return True
            
        except Exception as e:
            logger.error(f"Navigation failed: {e}")
            return False
    
    def take_screenshot(
        self, 
        filename: Optional[str] = None,
        region: Optional[Tuple[int, int, int, int]] = None
    ) -> Image.Image:
        """
        Capture screenshot of current page or region
        
        Args:
            filename: Path to save screenshot (optional)
            region: Tuple (x, y, width, height) for region capture
            
        Returns:
            PIL Image of screenshot
        """
        try:
            if region:
                # Capture specific region using PyAutoGUI
                x, y, width, height = region
                screenshot = pyautogui.screenshot(region=(x, y, width, height))
            else:
                # Full page screenshot using Selenium
                screenshot_bytes = self.driver.get_screenshot_as_png()
                screenshot = Image.open(io.BytesIO(screenshot_bytes))
            
            # Save if filename provided
            if filename:
                screenshot.save(filename)
                logger.info(f"Screenshot saved to: {filename}")
            
            return screenshot
            
        except Exception as e:
            logger.error(f"Screenshot capture failed: {e}")
            raise
    
    def find_element(
        self, 
        by: By, 
        value: str, 
        timeout: int = 10
    ) -> Optional[webdriver.remote.webelement.WebElement]:
        """
        Find element with explicit wait
        
        Args:
            by: Selenium By locator type
            value: Locator value
            timeout: Wait timeout in seconds
            
        Returns:
            WebElement if found, None otherwise
        """
        try:
            wait = WebDriverWait(self.driver, timeout)
            element = wait.until(EC.presence_of_element_located((by, value)))
            logger.debug(f"Element found: {value}")
            return element
            
        except Exception as e:
            logger.warning(f"Element not found: {value} ({e})")
            return None
    
    def click_element(
        self, 
        by: By, 
        value: str,
        retry: int = 3
    ) -> bool:
        """
        Click element with retry logic
        
        Args:
            by: Selenium By locator type
            value: Locator value
            retry: Number of retry attempts
            
        Returns:
            True if successful, False otherwise
        """
        for attempt in range(retry):
            try:
                element = self.find_element(by, value)
                if element:
                    element.click()
                    logger.info(f"Clicked element: {value}")
                    return True
                    
            except Exception as e:
                logger.warning(f"Click attempt {attempt + 1} failed: {e}")
                time.sleep(self.automation_config.get("retry_delay", 1))
        
        logger.error(f"Failed to click element after {retry} attempts")
        return False
    
    def scroll_to_element(
        self, 
        by: By, 
        value: str
    ) -> bool:
        """
        Scroll element into view
        
        Args:
            by: Selenium By locator type
            value: Locator value
            
        Returns:
            True if successful, False otherwise
        """
        try:
            element = self.find_element(by, value)
            if element:
                self.driver.execute_script("arguments[0].scrollIntoView();", element)
                time.sleep(0.5)
                logger.debug(f"Scrolled to element: {value}")
                return True
            return False
            
        except Exception as e:
            logger.error(f"Scroll failed: {e}")
            return False
    
    def scroll_page(
        self, 
        direction: str = "down", 
        amount: int = 500
    ) -> None:
        """
        Scroll page by specified amount
        
        Args:
            direction: 'up' or 'down'
            amount: Scroll distance in pixels
        """
        try:
            scroll_amount = amount if direction == "down" else -amount
            self.driver.execute_script(f"window.scrollBy(0, {scroll_amount});")
            time.sleep(0.3)
            
        except Exception as e:
            logger.error(f"Page scroll failed: {e}")
    
    def mouse_move(self, x: int, y: int, duration: float = 0.5) -> None:
        """
        Move mouse to coordinates
        
        Args:
            x: X coordinate
            y: Y coordinate
            duration: Movement duration in seconds
        """
        pyautogui.moveTo(x, y, duration=duration)
        logger.debug(f"Mouse moved to ({x}, {y})")
    
    def mouse_click(self, x: int, y: int) -> None:
        """
        Click at coordinates
        
        Args:
            x: X coordinate
            y: Y coordinate
        """
        pyautogui.click(x, y)
        logger.debug(f"Mouse clicked at ({x}, {y})")
    
    def type_text(self, text: str, interval: float = 0.1) -> None:
        """
        Type text with keyboard
        
        Args:
            text: Text to type
            interval: Delay between keystrokes
        """
        pyautogui.write(text, interval=interval)
        logger.debug(f"Typed text: {text}")
    
    def press_key(self, key: str) -> None:
        """
        Press keyboard key
        
        Args:
            key: Key name (e.g., 'enter', 'tab')
        """
        pyautogui.press(key)
        logger.debug(f"Pressed key: {key}")
    
    def get_element_text(
        self, 
        by: By, 
        value: str
    ) -> Optional[str]:
        """
        Extract text from element
        
        Args:
            by: Selenium By locator type
            value: Locator value
            
        Returns:
            Element text or None
        """
        try:
            element = self.find_element(by, value)
            if element:
                text = element.text.strip()
                logger.debug(f"Extracted text: {text}")
                return text
            return None
            
        except Exception as e:
            logger.error(f"Text extraction failed: {e}")
            return None
    
    def wait_for_element(
        self, 
        by: By, 
        value: str, 
        timeout: int = 10
    ) -> bool:
        """
        Wait for element to be visible
        
        Args:
            by: Selenium By locator type
            value: Locator value
            timeout: Wait timeout in seconds
            
        Returns:
            True if element appears, False otherwise
        """
        try:
            wait = WebDriverWait(self.driver, timeout)
            wait.until(EC.visibility_of_element_located((by, value)))
            logger.debug(f"Element visible: {value}")
            return True
            
        except Exception as e:
            logger.warning(f"Element did not appear: {value}")
            return False
    
    def close_browser(self) -> None:
        """Close browser and cleanup"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("Browser closed")
            except Exception as e:
                logger.error(f"Error closing browser: {e}")
