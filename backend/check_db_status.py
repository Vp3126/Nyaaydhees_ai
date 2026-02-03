from pymongo import MongoClient

# Connect to MongoDB Atlas
uri = "mongodb+srv://alokvinodsingh02_db_user:Alok123@test.hqxj2fm.mongodb.net/nyaaydheesai?retryWrites=true&w=majority"
client = MongoClient(uri)
db = client['nyaaydheesai']

print("=== Checking Recent Documents ===")
docs = list(db.documents.find().sort('uploaded_at', -1).limit(5))
print(f"Found {len(docs)} recent documents\n")

for doc in docs:
    print(f"Document: {doc.get('original_filename')}")
    print(f"  Case ID: {doc.get('case_id')}")
    print(f"  OCR Status: {doc.get('ocr_status')}")
    print(f"  NER Status: {doc.get('ner_status')}")
    print(f"  Has NER Entities: {bool(doc.get('ner_entities'))}")
    if doc.get('ner_entities'):
        ner = doc['ner_entities']
        total = sum(len(v) if isinstance(v, list) else 0 for v in ner.values())
        print(f"  Total Entities Extracted: {total}")
    print()

print("\n=== Checking Cases ===")
cases = list(db.cases.find().sort('updated_at', -1).limit(5))
print(f"Found {len(cases)} cases\n")

for case in cases:
    print(f"Case ID: {case.get('case_id')}")
    print(f"  Case Name: {case.get('case_name')}")
    print(f"  Document Count: {case.get('document_count', 0)}")
    print(f"  Petitioner: {case.get('petitioner')}")
    print(f"  Respondent: {case.get('respondent')}")
    print()
