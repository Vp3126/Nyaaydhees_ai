from database import users_collection
from models.user import User

# Update both super owner accounts to ensure they have super_owner role
emails = ["vp312600@gmail.com", "alokvinodsingh02@gmail.com"]

for email in emails:
    result = users_collection.update_one(
        {"email": email.lower()},
        {"$set": {"role": "super_owner", "status": "approved"}}
    )
    if result.modified_count > 0:
        print(f"[SUCCESS] Updated {email} to super_owner role")
    else:
        user = users_collection.find_one({"email": email.lower()})
        if user:
            print(f"[INFO] {email} already has role: {user.get('role')}")
        else:
            print(f"[ERROR] User {email} not found")

print("\nDone! Please logout and login again to see the changes.")
