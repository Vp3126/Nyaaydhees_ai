import bcrypt
import jwt
from datetime import datetime, timedelta
from config import Config
from database import users_collection
from bson import ObjectId

class User:
    @staticmethod
    def hash_password(password):
        """Hash password using bcrypt"""
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    @staticmethod
    def verify_password(password, hashed_password):
        """Verify password against hash"""
        return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))
    
    @staticmethod
    def create_user(data, created_by_id=None, created_by_role=None):
        """Create new user with auto-approval for admin/super_owner created users"""
        # Auto-approve if created by admin/super_owner, or if user is super_owner
        if created_by_role in ['admin', 'super_owner'] or data.get("role") == "super_owner":
            status = "approved"
            approved_at = datetime.utcnow()
            approved_by = created_by_id
        else:
            # Public signup - needs approval
            status = "pending"
            approved_at = None
            approved_by = None
        
        user_data = {
            "name": data.get("name"),
            "email": data.get("email").lower(),
            "mobile": data.get("mobile"),
            "password": User.hash_password(data.get("password")),
            "role": data.get("role"),  # super_owner, admin, judge, clerk
            "status": status,
            "created_at": datetime.utcnow(),
            "created_by": created_by_id,  # Track who created this user
            "approved_at": approved_at,
            "approved_by": approved_by,
            # New fields for user management
            "is_active": True,  # Active by default
            "rejection_reason": None,
            "rejected_at": None,
            "rejected_by": None,
            "deactivated_at": None,
            "deactivated_by": None,
            "last_login": None,
            "login_count": 0
        }
        
        # Role-specific fields
        if data.get("role") in ["judge", "admin"]:
            user_data.update({
                "court_level": data.get("court_level"),
                "court_name": data.get("court_name"),
                "designation": data.get("designation"),
                "judge_code": data.get("judge_code")
            })
        elif data.get("role") == "clerk":
            user_data.update({
                "court_level": data.get("court_level"),
                "court_name": data.get("court_name"),
                "department": data.get("department"),
                "employee_id": data.get("employee_id")
            })
        
        result = users_collection.insert_one(user_data)
        return str(result.inserted_id)
    
    @staticmethod
    def find_by_email(email):
        """Find user by email"""
        return users_collection.find_one({"email": email.lower()})
    
    @staticmethod
    def find_by_id(user_id):
        """Find user by ID"""
        return users_collection.find_one({"_id": ObjectId(user_id)})
    
    @staticmethod
    def generate_token(user):
        """Generate JWT token"""
        payload = {
            "user_id": str(user["_id"]),
            "email": user["email"],
            "role": user["role"],
            "exp": datetime.utcnow() + timedelta(hours=Config.JWT_EXPIRATION_HOURS)
        }
        return jwt.encode(payload, Config.JWT_SECRET_KEY, algorithm="HS256")
    
    @staticmethod
    def verify_token(token):
        """Verify JWT token"""
        try:
            payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=["HS256"])
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
    
    @staticmethod
    def approve_user(user_id, approved_by_id):
        """Approve pending user"""
        result = users_collection.update_one(
            {"_id": ObjectId(user_id)},
            {
                "$set": {
                    "status": "approved",
                    "approved_at": datetime.utcnow(),
                    "approved_by": approved_by_id
                }
            }
        )
        return result.modified_count > 0
    
    @staticmethod
    def reject_user(user_id, rejected_by_id, reason):
        """Reject pending user with reason"""
        result = users_collection.update_one(
            {"_id": ObjectId(user_id)},
            {
                "$set": {
                    "status": "rejected",
                    "rejection_reason": reason,
                    "rejected_at": datetime.utcnow(),
                    "rejected_by": rejected_by_id
                }
            }
        )
        return result.modified_count > 0
    
    @staticmethod
    def get_pending_users(user_role=None, user_id=None):
        """Get pending users filtered by role (excludes deleted users)"""
        query = {"status": "pending", "deleted": {"$ne": True}}
        
        # Admin can only see Judge/Clerk pending requests
        if user_role == 'admin':
            query["role"] = {"$in": ["judge", "clerk"]}
        # Super Owner can see all pending users (admin, judge, clerk)
        # No additional filter needed for super_owner
        
        return list(users_collection.find(query))
    
    @staticmethod
    def get_user_stats(user_role, user_id):
        """Get user statistics based on role (excludes deleted users)"""
        if user_role == 'super_owner':
            # Super owner sees all users
            return {
                "total_admins": users_collection.count_documents({"role": "admin", "status": "approved", "deleted": {"$ne": True}}),
                "total_judges": users_collection.count_documents({"role": "judge", "status": "approved", "deleted": {"$ne": True}}),
                "total_clerks": users_collection.count_documents({"role": "clerk", "status": "approved", "deleted": {"$ne": True}}),
                "pending_approvals": users_collection.count_documents({"status": "pending", "deleted": {"$ne": True}})
            }
        elif user_role == 'admin':
            # Admin sees only users they created/approved
            return {
                "total_judges": users_collection.count_documents({
                    "role": "judge",
                    "status": "approved",
                    "deleted": {"$ne": True},
                    "$or": [
                        {"created_by": user_id},
                        {"approved_by": user_id}
                    ]
                }),
                "total_clerks": users_collection.count_documents({
                    "role": "clerk", 
                    "status": "approved",
                    "deleted": {"$ne": True},
                    "$or": [
                        {"created_by": user_id},
                        {"approved_by": user_id}
                    ]
                }),
                "pending_approvals": users_collection.count_documents({
                    "status": "pending",
                    "role": {"$in": ["judge", "clerk"]},
                    "deleted": {"$ne": True}
                })
            }
        else:
            return {}
    
    @staticmethod
    def get_all_users(filters=None):
        """Get all users with optional filters (excludes deleted users)"""
        # Exclude deleted users by default
        query = {'deleted': {'$ne': True}}
        
        if filters:
            if filters.get('role'):
                query['role'] = filters['role']
            if filters.get('status'):
                query['status'] = filters['status']
            if filters.get('is_active') is not None:
                query['is_active'] = filters['is_active']
            if filters.get('search'):
                search_term = filters['search']
                query['$or'] = [
                    {'name': {'$regex': search_term, '$options': 'i'}},
                    {'email': {'$regex': search_term, '$options': 'i'}}
                ]
        
        users = list(users_collection.find(query).sort('created_at', -1))
        
        # Remove passwords and convert ObjectId
        for user in users:
            user.pop('password', None)
            user['_id'] = str(user['_id'])
            if user.get('created_by'):
                user['created_by'] = str(user['created_by'])
            if user.get('approved_by'):
                user['approved_by'] = str(user['approved_by'])
            if user.get('rejected_by'):
                user['rejected_by'] = str(user['rejected_by'])
            if user.get('deactivated_by'):
                user['deactivated_by'] = str(user['deactivated_by'])
        
        return users
    
    @staticmethod
    def deactivate_user(user_id, deactivated_by_id):
        """Deactivate user account"""
        result = users_collection.update_one(
            {"_id": ObjectId(user_id)},
            {
                "$set": {
                    "is_active": False,
                    "deactivated_at": datetime.utcnow(),
                    "deactivated_by": deactivated_by_id
                }
            }
        )
        return result.modified_count > 0
    
    @staticmethod
    def activate_user(user_id):
        """Activate user account"""
        result = users_collection.update_one(
            {"_id": ObjectId(user_id)},
            {
                "$set": {
                    "is_active": True,
                    "deactivated_at": None,
                    "deactivated_by": None
                }
            }
        )
        return result.modified_count > 0
    
    @staticmethod
    def update_user(user_id, update_data):
        """Update user details"""
        # Remove sensitive fields that shouldn't be updated this way
        update_data.pop('password', None)
        update_data.pop('_id', None)
        
        result = users_collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": update_data}
        )
        return result.modified_count > 0
    
    @staticmethod
    def delete_user(user_id):
        """Soft delete user (mark as deleted)"""
        result = users_collection.update_one(
            {"_id": ObjectId(user_id)},
            {
                "$set": {
                    "is_active": False,
                    "deleted": True,
                    "deleted_at": datetime.utcnow()
                }
            }
        )
        return result.modified_count > 0
    
    @staticmethod
    def update_last_login(user_id):
        """Update last login timestamp and increment login count"""
        result = users_collection.update_one(
            {"_id": ObjectId(user_id)},
            {
                "$set": {"last_login": datetime.utcnow()},
                "$inc": {"login_count": 1}
            }
        )
        return result.modified_count > 0
