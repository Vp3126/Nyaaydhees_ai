from config import Config
from models.user import User
from database import users_collection

def seed_super_admins():
    """Create super owner accounts if they don't exist"""
    for admin in Config.SUPER_OWNERS:
        existing = users_collection.find_one({"email": admin["email"].lower()})
        
        if not existing:
            user_data = {
                "name": admin["name"],
                "email": admin["email"],
                "password": admin["password"],
                "role": "admin"
            }
            User.create_user(user_data)
            print(f"[SUCCESS] Super admin created: {admin['email']}")
        else:
            print(f"[INFO] Super admin already exists: {admin['email']}")

if __name__ == "__main__":
    print("Seeding super admin accounts...")
    seed_super_admins()
    print("Seeding complete!")
