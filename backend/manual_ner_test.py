"""
Test script to manually trigger NER on an existing document
"""
import sys
sys.path.append('.')

from services.ner_service import get_ner_service
from models.document import Document
from bson import ObjectId

print("Getting latest document...")
doc = Document.collection.find_one({'case_id': 'ert1233'}, sort=[('uploaded_at', -1)])

if not doc:
    print("No document found!")
    sys.exit(1)

print(f"Found document: {doc['original_filename']}")
print(f"OCR Status: {doc.get('ocr_status')}")
print(f"NER Status: {doc.get('ner_status')}")

if not doc.get('ocr_result') or not doc['ocr_result'].get('text'):
    print("No OCR text available!")
    sys.exit(1)

print(f"\nOCR Text length: {len(doc['ocr_result']['text'])} characters")
print("\nRunning NER...")

try:
    ner_service = get_ner_service()
    print("NER Service initialized successfully")
    
    result = ner_service.extract_entities(
        doc['ocr_result']['text'],
        str(doc['_id']),
        doc['case_id'],
        str(doc['uploaded_by'])
    )
    
    print("\n✅ NER completed successfully!")
    print(f"Extracted {len(result)} entity types")
    
    # Check if data was saved
    updated_doc = Document.collection.find_one({'_id': doc['_id']})
    print(f"\nNER Status in DB: {updated_doc.get('ner_status')}")
    print(f"Has NER Entities: {bool(updated_doc.get('ner_entities'))}")
    
    if updated_doc.get('ner_entities'):
        for key, values in updated_doc['ner_entities'].items():
            if values:
                print(f"  {key}: {len(values)} items")
    
except Exception as e:
    print(f"\n❌ NER Failed: {e}")
    import traceback
    traceback.print_exc()
