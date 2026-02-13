"""
Computer Vision Engine for Visual Web Scraping
"""

import cv2
import numpy as np
import pytesseract
from PIL import Image, ImageEnhance
from typing import Dict, List, Tuple, Optional, Union
from loguru import logger
import easyocr


class VisionEngine:
    """
    Handles all computer vision operations:
    - OCR (Optical Character Recognition)
    - Template matching
    - Pixel color detection
    - Image preprocessing
    """
    
    def __init__(self, config: Dict):
        """
        Initialize Vision Engine with configuration
        
        Args:
            config: Configuration dictionary from YAML
        """
        self.config = config
        self.ocr_engine = config.get("ocr", {}).get("engine", "tesseract")
        self.ocr_langs = config.get("ocr", {}).get("languages", ["eng"])
        self.confidence_threshold = config.get("ocr", {}).get("confidence_threshold", 60)
        
        # Initialize EasyOCR if needed
        if self.ocr_engine == "easyocr":
            self.easyocr_reader = easyocr.Reader(self.ocr_langs)
            
        logger.info(f"VisionEngine initialized with {self.ocr_engine} OCR engine")
    
    def preprocess_image(
        self, 
        image: Union[np.ndarray, Image.Image],
        grayscale: bool = True,
        threshold: bool = True,
        denoise: bool = True
    ) -> np.ndarray:
        """
        Preprocess image for better OCR results
        
        Args:
            image: Input image (PIL Image or numpy array)
            grayscale: Convert to grayscale
            threshold: Apply binary threshold
            denoise: Apply denoising
            
        Returns:
            Preprocessed image as numpy array
        """
        # Convert PIL Image to numpy array if needed
        if isinstance(image, Image.Image):
            img = np.array(image)
        else:
            img = image.copy()
        
        # Convert to grayscale
        if grayscale and len(img.shape) == 3:
            img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Denoise
        if denoise:
            img = cv2.fastNlMeansDenoising(img, None, 10, 7, 21)
        
        # Binary threshold
        if threshold:
            _, img = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        return img
    
    def extract_text_tesseract(
        self, 
        image: Union[np.ndarray, Image.Image],
        lang: str = "eng"
    ) -> Dict[str, Union[str, float]]:
        """
        Extract text from image using Tesseract OCR
        
        Args:
            image: Input image
            lang: Language code (e.g., 'eng', 'fra')
            
        Returns:
            Dictionary with extracted text and confidence
        """
        try:
            # Preprocess
            processed_img = self.preprocess_image(image)
            
            # Get detailed data with confidence
            data = pytesseract.image_to_data(
                processed_img, 
                lang=lang, 
                output_type=pytesseract.Output.DICT
            )
            
            # Filter by confidence threshold
            text_parts = []
            confidences = []
            
            for i, conf in enumerate(data['conf']):
                if conf > self.confidence_threshold:
                    text = data['text'][i].strip()
                    if text:
                        text_parts.append(text)
                        confidences.append(conf)
            
            full_text = " ".join(text_parts)
            avg_confidence = np.mean(confidences) if confidences else 0
            
            logger.debug(f"Tesseract extracted: '{full_text}' (confidence: {avg_confidence:.2f})")
            
            return {
                "text": full_text,
                "confidence": avg_confidence,
                "engine": "tesseract"
            }
            
        except Exception as e:
            logger.error(f"Tesseract OCR failed: {e}")
            return {"text": "", "confidence": 0, "engine": "tesseract", "error": str(e)}
    
    def extract_text_easyocr(
        self, 
        image: Union[np.ndarray, Image.Image]
    ) -> Dict[str, Union[str, float]]:
        """
        Extract text from image using EasyOCR
        
        Args:
            image: Input image
            
        Returns:
            Dictionary with extracted text and confidence
        """
        try:
            # Convert to numpy array if needed
            if isinstance(image, Image.Image):
                img = np.array(image)
            else:
                img = image
            
            # Run EasyOCR
            results = self.easyocr_reader.readtext(img)
            
            # Extract text and confidences
            text_parts = []
            confidences = []
            
            for (bbox, text, conf) in results:
                if conf * 100 > self.confidence_threshold:
                    text_parts.append(text)
                    confidences.append(conf * 100)
            
            full_text = " ".join(text_parts)
            avg_confidence = np.mean(confidences) if confidences else 0
            
            logger.debug(f"EasyOCR extracted: '{full_text}' (confidence: {avg_confidence:.2f})")
            
            return {
                "text": full_text,
                "confidence": avg_confidence,
                "engine": "easyocr"
            }
            
        except Exception as e:
            logger.error(f"EasyOCR failed: {e}")
            return {"text": "", "confidence": 0, "engine": "easyocr", "error": str(e)}
    
    def extract_text(
        self, 
        image: Union[np.ndarray, Image.Image],
        lang: str = "eng"
    ) -> Dict[str, Union[str, float]]:
        """
        Extract text using configured OCR engine
        
        Args:
            image: Input image
            lang: Language code
            
        Returns:
            Extracted text with metadata
        """
        if self.ocr_engine == "easyocr":
            return self.extract_text_easyocr(image)
        else:
            return self.extract_text_tesseract(image, lang)
    
    def find_template(
        self,
        screenshot: np.ndarray,
        template: np.ndarray,
        threshold: float = 0.7
    ) -> Optional[Tuple[int, int, int, int]]:
        """
        Find template image within screenshot using template matching
        
        Args:
            screenshot: Full screenshot as numpy array
            template: Template image to find
            threshold: Matching threshold (0-1)
            
        Returns:
            Bounding box (x, y, width, height) or None if not found
        """
        try:
            # Convert to grayscale for matching
            gray_screenshot = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)
            gray_template = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
            
            # Template matching
            result = cv2.matchTemplate(
                gray_screenshot, 
                gray_template, 
                cv2.TM_CCOEFF_NORMED
            )
            
            # Find best match
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            
            if max_val >= threshold:
                h, w = gray_template.shape
                x, y = max_loc
                logger.info(f"Template found at ({x}, {y}) with confidence {max_val:.2f}")
                return (x, y, w, h)
            else:
                logger.warning(f"Template not found (best match: {max_val:.2f})")
                return None
                
        except Exception as e:
            logger.error(f"Template matching failed: {e}")
            return None
    
    def detect_pixel_color(
        self,
        image: np.ndarray,
        x: int,
        y: int,
        target_color: Tuple[int, int, int],
        tolerance: int = 10
    ) -> bool:
        """
        Check if pixel at (x, y) matches target color within tolerance
        
        Args:
            image: Image as numpy array
            x: X coordinate
            y: Y coordinate
            target_color: Target RGB color tuple
            tolerance: Color matching tolerance (0-255)
            
        Returns:
            True if color matches, False otherwise
        """
        try:
            pixel_color = image[y, x]
            
            # Calculate color distance
            distance = np.sqrt(np.sum((pixel_color - np.array(target_color)) ** 2))
            
            matches = distance <= tolerance
            
            if matches:
                logger.debug(f"Pixel at ({x}, {y}) matches target color")
            
            return matches
            
        except Exception as e:
            logger.error(f"Pixel detection failed: {e}")
            return False
    
    def extract_region(
        self,
        image: Union[np.ndarray, Image.Image],
        x: int,
        y: int,
        width: int,
        height: int
    ) -> np.ndarray:
        """
        Extract rectangular region from image
        
        Args:
            image: Input image
            x, y: Top-left coordinates
            width, height: Region dimensions
            
        Returns:
            Cropped image region
        """
        if isinstance(image, Image.Image):
            img = np.array(image)
        else:
            img = image
        
        return img[y:y+height, x:x+width]
    
    def enhance_image(
        self,
        image: Image.Image,
        contrast: float = 1.5,
        brightness: float = 1.2,
        sharpness: float = 1.3
    ) -> Image.Image:
        """
        Enhance image quality for better OCR
        
        Args:
            image: PIL Image
            contrast: Contrast enhancement factor
            brightness: Brightness enhancement factor
            sharpness: Sharpness enhancement factor
            
        Returns:
            Enhanced PIL Image
        """
        # Enhance contrast
        enhancer = ImageEnhance.Contrast(image)
        img = enhancer.enhance(contrast)
        
        # Enhance brightness
        enhancer = ImageEnhance.Brightness(img)
        img = enhancer.enhance(brightness)
        
        # Enhance sharpness
        enhancer = ImageEnhance.Sharpness(img)
        img = enhancer.enhance(sharpness)
        
        return img
