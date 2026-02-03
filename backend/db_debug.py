from pymongo import MongoClient
import json
from bson import ObjectId

# Connect to MongoDB Atlas
uri = "mongodb+srv://alokvinodsingh02_db_user:Alok123@test.hqxj2fm.mongodb.net/nyaaydheesai?retryWrites=true&w=majority"
client = MongoClient(uri)
db = client['nyaaydheesai']

def serialize(obj):
    if isinstance(obj, ObjectId):
        return str(obj)
    return obj

print("Checking Case 1234...")
case = db.cases.find_one({'case_id': '1234'})
if case:
    print(f"\n[Case Found] ID: {case.get('case_id')}")
    print("NER Entities (in Case):")
    # Pretty print NER entities
    print(json.dumps(case.get('ner_entities', {}), default=str, indent=2))
else:
    print("\n[!] Case 1234 not found")

print("\nChecking Documents for Case 1234...")
docs = list(db.documents.find({'case_id': '1234'}))
print(f"Found {len(docs)} documents")

for doc in docs:
    print(f"\n[Document] ID: {doc.get('_id')}")
    print(f"Status: {doc.get('status')} | OCR: {doc.get('ocr_status')} | NER: {doc.get('ner_status')}")
    print("NER Entities (in Document):")
    ner = doc.get('ner_entities', {})
    if not ner:
        print("  (Empty)")
    else:
        # Print summary of keys and counts
        for k, v in ner.items():
            if isinstance(v, list):
                print(f"  {k}: {len(v)} items -> {v[:3]}...")
            else:
                print(f"  {k}: {v}")

print("\nDone.")
