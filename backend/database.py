from pymongo import MongoClient
from config import Config

client = MongoClient(Config.MONGO_URI)
db = client[Config.DB_NAME]

# Collections
users_collection = db['users']
cases_collection = db['cases']
documents_collection = db['documents']

# Create indexes
users_collection.create_index("email", unique=True)
users_collection.create_index("role")
users_collection.create_index("status")
