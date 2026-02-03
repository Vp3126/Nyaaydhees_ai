from pymongo import MongoClient

uri = "mongodb+srv://alokvinodsingh02_db_user:Alok123@test.hqxj2fm.mongodb.net/nyaaydheesai?retryWrites=true&w=majority"
client = MongoClient(uri)
db = client['nyaaydheesai']

print("=== All Documents ===")
docs = list(db.documents.find().sort('uploaded_at', -1).limit(5))

for doc in docs:
    print(f"\nDocument: {doc.get('original_filename')}")
    print(f"  _id: {doc.get('_id')}")
    print(f"  Case ID: {doc.get('case_id')}")
    print(f"  OCR Status: {doc.get('ocr_status')}")
    print(f"  NER Status: {doc.get('ner_status')}")
    print(f"  Has OCR Text: {bool(doc.get('ocr_result', {}).get('text'))}")
    print(f"  Has NER Entities: {bool(doc.get('ner_entities'))}")
