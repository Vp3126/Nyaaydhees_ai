"""
Migration script to add 'deleted' field to existing documents
"""
from pymongo import MongoClient

uri = "mongodb+srv://alokvinodsingh02_db_user:Alok123@test.hqxj2fm.mongodb.net/nyaaydheesai?retryWrites=true&w=majority"
client = MongoClient(uri)
db = client['nyaaydheesai']

print("=== Adding 'deleted' field to existing documents ===")

# Update all documents that don't have 'deleted' field
result = db.documents.update_many(
    {'deleted': {'$exists': False}},  # Find documents without 'deleted' field
    {'$set': {'deleted': False}}       # Set deleted to False
)

print(f"✅ Updated {result.modified_count} documents")

# Verify
total_docs = db.documents.count_documents({})
deleted_docs = db.documents.count_documents({'deleted': True})
active_docs = db.documents.count_documents({'deleted': False})

print(f"\nTotal documents: {total_docs}")
print(f"Active documents: {active_docs}")
print(f"Deleted documents: {deleted_docs}")
