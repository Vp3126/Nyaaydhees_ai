"""
Base OCR wrapper abstract class
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import time


@dataclass
class OCRResult:
    """Standard OCR result format"""
    text: str
    confidence: float
    bounding_boxes: List[Dict[str, Any]]
    processing_time: float
    metadata: Dict[str, Any]
    model_name: str
    model_version: str


class BaseOCR(ABC):
    """
    Abstract base class for all OCR wrappers.
    Ensures independent implementation for each OCR system.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize OCR engine
        
        Args:
            config: Optional configuration dictionary
        """
        self.config = config or {}
        self.model = None
        self._initialize_model()
    
    @abstractmethod
    def _initialize_model(self):
        """Initialize the OCR model - must be implemented by subclass"""
        pass
    
    @abstractmethod
    def extract_text(self, image_path: str) -> OCRResult:
        """
        Extract text from image
        
        Args:
            image_path: Path to image file
            
        Returns:
            OCRResult object with extracted text and metadata
        """
        pass
    
    @abstractmethod
    def get_model_info(self) -> Dict[str, str]:
        """
        Get model information
        
        Returns:
            Dictionary with model name, version, and configuration
        """
        pass
    
    def process_image(self, image_path: str) -> OCRResult:
        """
        Process image and measure time
        
        Args:
            image_path: Path to image file
            
        Returns:
            OCRResult with timing information
        """
        start_time = time.time()
        result = self.extract_text(image_path)
        result.processing_time = time.time() - start_time
        return result
    
    def __str__(self) -> str:
        info = self.get_model_info()
        return f"{info['name']} v{info['version']}"
