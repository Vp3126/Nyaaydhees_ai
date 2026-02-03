"""
Clean old test cases and documents from database
"""
from pymongo import MongoClient

uri = "mongodb+srv://alokvinodsingh02_db_user:Alok123@test.hqxj2fm.mongodb.net/nyaaydheesai?retryWrites=true&w=majority"
client = MongoClient(uri)
db = client['nyaaydheesai']

print("=== Cleaning Old Cases and Documents ===\n")

# Get all cases
cases = list(db.cases.find())
print(f"Found {len(cases)} cases")

for case in cases:
    case_id = case.get('case_id')
    
    # Check if case has any active (non-deleted) documents
    active_docs = list(db.documents.find({
        'case_id': case_id,
        'deleted': {'$ne': True}
    }))
    
    if len(active_docs) == 0:
        print(f"\n❌ Case '{case_id}' has no active documents - DELETING")
        
        # Delete all documents for this case (including deleted ones)
        doc_result = db.documents.delete_many({'case_id': case_id})
        print(f"   Deleted {doc_result.deleted_count} documents")
        
        # Delete the case
        case_result = db.cases.delete_one({'case_id': case_id})
        print(f"   Deleted case")
    else:
        print(f"\n✅ Case '{case_id}' has {len(active_docs)} active documents - KEEPING")

print("\n=== Cleanup Complete ===")

# Show final stats
total_cases = db.cases.count_documents({})
total_docs = db.documents.count_documents({})
active_docs = db.documents.count_documents({'deleted': {'$ne': True}})

print(f"\nRemaining:")
print(f"  Cases: {total_cases}")
print(f"  Total Documents: {total_docs}")
print(f"  Active Documents: {active_docs}")
