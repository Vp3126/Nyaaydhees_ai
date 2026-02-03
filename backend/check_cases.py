"""
Check Cases collection
"""
from pymongo import MongoClient

uri = "mongodb+srv://alokvinodsingh02_db_user:Alok123@test.hqxj2fm.mongodb.net/nyaaydheesai?retryWrites=true&w=majority"
client = MongoClient(uri)
db = client['nyaaydheesai']

print("=== Cases Collection ===")
cases = list(db.cases.find())
print(f"Total cases: {len(cases)}")

for case in cases:
    case_id = case.get('case_id')
    print(f"\nCase ID: {case_id}")
    print(f"  Case Name: {case.get('case_name')}")
    print(f"  Document Count: {case.get('document_count', 0)}")
    
    # Check documents for this case
    docs = list(db.documents.find({'case_id': case_id}))
    active_docs = [d for d in docs if not d.get('deleted', False)]
    
    print(f"  Total Documents: {len(docs)}")
    print(f"  Active Documents: {len(active_docs)}")
    print(f"  Deleted Documents: {len(docs) - len(active_docs)}")
