"""
Tesseract OCR v5 Wrapper
"""

from typing import Dict, List, Any
from base_ocr import BaseOCR, OCRResult
import numpy as np


class TesseractWrapper(BaseOCR):
    """Tesseract v5 wrapper for judicial documents"""
    
    def _initialize_model(self):
        """Initialize Tesseract"""
        try:
            import sys
            import os
            
            # Fix Tesseract PATH for Windows
            if sys.platform == 'win32':
                tesseract_path = r"C:\Program Files\Tesseract-OCR"
                if os.path.exists(tesseract_path):
                    if tesseract_path not in os.environ.get('PATH', ''):
                        os.environ['PATH'] = tesseract_path + os.pathsep + os.environ.get('PATH', '')
                    
                    # Also set pytesseract path directly
                    import pytesseract
                    pytesseract.pytesseract.tesseract_cmd = os.path.join(tesseract_path, 'tesseract.exe')
            else:
                import pytesseract
            
            from PIL import Image
            
            # Test if Tesseract is working
            version = pytesseract.get_tesseract_version()
            self.model = pytesseract
            self.Image = Image
            print(f"[OK] Tesseract initialized successfully (v{version})")
        except ImportError:
            print("[ERROR] pytesseract not installed. Install with: pip install pytesseract")
            self.model = None
        except Exception as e:
            print(f"[ERROR] Error initializing Tesseract: {e}")
            print("  Make sure Tesseract is installed on your system")
            self.model = None
    
    def extract_text(self, image_path: str) -> OCRResult:
        """
        Extract text using Tesseract
        
        Args:
            image_path: Path to image file
            
        Returns:
            OCRResult object
        """
        if self.model is None:
            return OCRResult(
                text="",
                confidence=0.0,
                bounding_boxes=[],
                processing_time=0.0,
                metadata={"error": "Model not initialized"},
                model_name="Tesseract",
                model_version="5.0"
            )
        
        try:
            # Load image
            image = self.Image.open(image_path)
            
            # Extract text with detailed data
            # Determine language code
            lang_map = {
                'en': 'eng',
                'hi': 'hin+eng',
                'mr': 'mar+eng'
            }
            # Default to English if not specified
            app_lang = self.config.get('lang', 'en') if self.config else 'en'
            tess_lang = lang_map.get(app_lang, 'eng')

            # PSM 3 = Fully automatic page segmentation (default)
            # PSM 6 = Assume a single uniform block of text
            config = f'--psm 3 -l {tess_lang}'  # Good for legal documents with mixed layouts
            
            # Get detailed OCR data
            data = self.model.image_to_data(
                image, 
                config=config,
                output_type=self.model.Output.DICT
            )
            
            # Get full text
            full_text = self.model.image_to_string(image, config=config)
            
            # Parse bounding boxes and confidences
            bounding_boxes = []
            confidences = []
            
            n_boxes = len(data['text'])
            for i in range(n_boxes):
                if int(data['conf'][i]) > 0:  # Filter out low confidence
                    text = data['text'][i].strip()
                    if text:  # Skip empty strings
                        conf = float(data['conf'][i]) / 100.0  # Convert to 0-1 scale
                        confidences.append(conf)
                        
                        bounding_boxes.append({
                            'bbox': [
                                data['left'][i],
                                data['top'][i],
                                data['left'][i] + data['width'][i],
                                data['top'][i] + data['height'][i]
                            ],
                            'text': text,
                            'confidence': conf
                        })
            
            # Calculate average confidence
            avg_confidence = np.mean(confidences) if confidences else 0.0
            
            return OCRResult(
                text=full_text.strip(),
                confidence=float(avg_confidence),
                bounding_boxes=bounding_boxes,
                processing_time=0.0,  # Will be set by base class
                metadata={
                    'word_count': len([w for w in data['text'] if w.strip()]),
                    'psm_mode': '3'
                },
                model_name="Tesseract",
                model_version="5.0"
            )
            
        except Exception as e:
            return OCRResult(
                text="",
                confidence=0.0,
                bounding_boxes=[],
                processing_time=0.0,
                metadata={"error": str(e)},
                model_name="Tesseract",
                model_version="5.0"
            )
    
    def get_model_info(self) -> Dict[str, str]:
        """Get Tesseract model information"""
        return {
            'name': 'Tesseract',
            'version': '5.0',
            'description': 'Google Tesseract OCR Engine',
            'language': 'English',
            'psm_mode': 'Auto page segmentation'
        }
