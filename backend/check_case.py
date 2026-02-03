from pymongo import MongoClient

uri = "mongodb+srv://alokvinodsingh02_db_user:Alok123@test.hqxj2fm.mongodb.net/nyaaydheesai?retryWrites=true&w=majority"
client = MongoClient(uri)
db = client['nyaaydheesai']

print("=== Latest Document ===")
doc = list(db.documents.find().sort('uploaded_at', -1).limit(1))[0]
print(f"Case ID: {doc.get('case_id')}")
print(f"NER Entities Keys: {list(doc.get('ner_entities', {}).keys())}")

print("\n=== Checking Case ===")
case = db.cases.find_one({'case_id': doc.get('case_id')})
if case:
    print(f"Case Found: {case.get('case_id')}")
    print(f"Case Name: {case.get('case_name')}")
    print(f"Document Count: {case.get('document_count')}")
else:
    print("❌ Case NOT found in database!")

print("\n=== NER Entities in Document ===")
if doc.get('ner_entities'):
    for key, values in doc['ner_entities'].items():
        if values:
            print(f"{key}: {values}")
