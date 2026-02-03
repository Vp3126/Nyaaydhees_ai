"""
OCR Service using Tesseract
Handles document text extraction
"""

import sys
import os

# Add ocr_model to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'ocr_model'))

from tesseract_wrapper import TesseractWrapper
from models.document import Document


class OCRService:
    """Service for processing documents with Tesseract OCR"""
    
    def __init__(self):
        """Initialize Tesseract OCR"""
        print("Initializing OCR Service...")
        self.ocr = TesseractWrapper(config={'lang': 'en'})
        print("OCR Service ready!")
    
    def process_document(self, file_path, document_id):
        """
        Process document with Tesseract OCR
        
        Args:
            file_path: Path to document file
            document_id: MongoDB document ID
        """
        try:
            print(f"Processing document: {file_path}")
            
            # Update status to processing
            Document.update_ocr_status(document_id, 'processing')
            
            # Check if PDF - convert to image first
            if file_path.lower().endswith('.pdf'):
                print("PDF detected - converting to image...")
                from pdf2image import convert_from_path
                import tempfile
                
                # Poppler path for Windows
                poppler_path = r"C:\Users\vp312\Downloads\Release-25.12.0-0\poppler-25.12.0\Library\bin"
                
                # Convert PDF to images (first page only for now)
                images = convert_from_path(
                    file_path, 
                    first_page=1, 
                    last_page=1,
                    poppler_path=poppler_path
                )
                
                if not images:
                    raise Exception("Failed to convert PDF to image")
                
                # Save first page as temporary image
                temp_dir = tempfile.gettempdir()
                temp_image_path = os.path.join(temp_dir, f"temp_ocr_{document_id}.png")
                images[0].save(temp_image_path, 'PNG')
                
                print(f"PDF converted to image: {temp_image_path}")
                
                # Run OCR on converted image
                result = self.ocr.process_image(temp_image_path)
                
                # Clean up temp file
                try:
                    os.remove(temp_image_path)
                except:
                    pass
            else:
                # Direct image processing
                result = self.ocr.process_image(file_path)
            
            # Prepare result data
            ocr_result = {
                'text': result.text,
                'confidence': result.confidence,
                'metadata': {
                    'word_count': result.metadata.get('word_count', 0),
                    'processing_time': result.processing_time,
                    'model_name': result.model_name,
                    'model_version': result.model_version
                }
            }
            
            # Update document with results
            Document.update_ocr_results(document_id, ocr_result)
            
            print(f"[OK] OCR completed: {len(result.text)} characters, {result.confidence:.2%} confidence")
            
            return ocr_result
            
        except Exception as e:
            print(f"[ERROR] OCR failed: {str(e)}")
            import traceback
            traceback.print_exc()
            Document.update_ocr_status(document_id, 'failed', str(e))
            raise


# Global OCR service instance
ocr_service = None

def get_ocr_service():
    """Get or create OCR service instance"""
    global ocr_service
    if ocr_service is None:
        ocr_service = OCRService()
    return ocr_service
