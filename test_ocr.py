"""
Test OCR processing to see actual error
"""
import sys
sys.path.insert(0, 'backend/ocr_model')

from tesseract_wrapper import TesseractWrapper

# Test Tesseract
print("Testing Tesseract...")
ocr = TesseractWrapper(config={'lang': 'en'})

# Test with a simple image
print("\nTesseract initialized successfully!")
print("Model info:", ocr.get_model_info())

# Test PDF conversion
print("\nTesting PDF conversion...")
try:
    from pdf2image import convert_from_path
    print("pdf2image imported successfully")
    
    # This will fail if poppler is not installed
    print("Checking poppler...")
    images = convert_from_path("test.pdf", first_page=1, last_page=1)
    print("Poppler is working!")
except Exception as e:
    print(f"Error: {e}")
    print("\nPoppler is NOT installed!")
    print("Download from: https://github.com/oschwartz10612/poppler-windows/releases/")
