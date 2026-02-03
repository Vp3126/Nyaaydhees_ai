"""
Manually run NER on latest document
"""
import sys
sys.path.append('.')

from services.ner_service import get_ner_service
from models.document import Document
from bson import ObjectId

print("Getting latest document...")
doc = list(Document.collection.find().sort('uploaded_at', -1).limit(1))[0]

print(f"\nDocument: {doc['original_filename']}")
print(f"Case ID: {doc['case_id']}")
print(f"OCR Status: {doc.get('ocr_status')}")
print(f"NER Status: {doc.get('ner_status')}")
print(f"Has OCR Result: {bool(doc.get('ocr_result'))}")

if not doc.get('ocr_result') or not doc['ocr_result'].get('text'):
    print("\n❌ No OCR text available!")
    sys.exit(1)

text = doc['ocr_result']['text']
print(f"\n✅ OCR Text: {len(text)} characters")
print(f"First 200 chars: {text[:200]}...")

print("\n🔄 Running NER...")

try:
    ner_service = get_ner_service()
    print("✅ NER Service initialized")
    
    result = ner_service.extract_entities(
        text,
        str(doc['_id']),
        doc['case_id'],
        str(doc['uploaded_by'])
    )
    
    print("\n✅ NER completed successfully!")
    
    # Check updated document
    updated_doc = Document.collection.find_one({'_id': doc['_id']})
    print(f"\nNER Status: {updated_doc.get('ner_status')}")
    
    if updated_doc.get('ner_entities'):
        print("\n📊 Extracted Entities:")
        for key, values in updated_doc['ner_entities'].items():
            if values and len(values) > 0:
                print(f"  {key}: {len(values)} items")
                print(f"    Sample: {values[:3]}")
    else:
        print("❌ No NER entities saved!")
    
except Exception as e:
    print(f"\n❌ NER Failed: {e}")
    import traceback
    traceback.print_exc()
