"""
Audit Log Model for MongoDB
Tracks all document access and actions for compliance
"""

from bson import ObjectId
from datetime import datetime
from database import db


class AuditLog:
    collection = db['audit_logs']
    
    @classmethod
    def log_event(cls, event_type, user_id, user_role, document_id=None, 
                   case_id=None, details=None):
        """
        Log an audit event
        
        Args:
            event_type: Type of event (document_view, document_download, etc.)
            user_id: ID of user performing action
            user_role: Role of user at time of action
            document_id: ID of document (if applicable)
            case_id: ID of case (if applicable)
            details: Additional details (dict)
        
        Returns:
            Inserted log entry ID
        """
        log_entry = {
            'event_type': event_type,
            'user_id': ObjectId(user_id) if user_id else None,
            'user_role': user_role,
            'document_id': ObjectId(document_id) if document_id else None,
            'case_id': case_id,
            'details': details or {},
            'timestamp': datetime.utcnow(),
            'success': True
        }
        
        result = cls.collection.insert_one(log_entry)
        return result.inserted_id
    
    @classmethod
    def log_error(cls, event_type, user_id, user_role, error_message, 
                  document_id=None, case_id=None):
        """Log a failed event"""
        log_entry = {
            'event_type': event_type,
            'user_id': ObjectId(user_id) if user_id else None,
            'user_role': user_role,
            'document_id': ObjectId(document_id) if document_id else None,
            'case_id': case_id,
            'error_message': error_message,
            'timestamp': datetime.utcnow(),
            'success': False
        }
        
        result = cls.collection.insert_one(log_entry)
        return result.inserted_id
    
    @classmethod
    def get_user_activity(cls, user_id, limit=50):
        """Get recent activity for a user"""
        logs = list(cls.collection.find({
            'user_id': ObjectId(user_id)
        }).sort('timestamp', -1).limit(limit))
        
        # Convert ObjectIds
        for log in logs:
            log['_id'] = str(log['_id'])
            log['user_id'] = str(log['user_id'])
            if log.get('document_id'):
                log['document_id'] = str(log['document_id'])
        
        return logs
    
    @classmethod
    def get_document_access_log(cls, document_id, limit=50):
        """Get access log for a specific document"""
        logs = list(cls.collection.find({
            'document_id': ObjectId(document_id)
        }).sort('timestamp', -1).limit(limit))
        
        # Convert ObjectIds
        for log in logs:
            log['_id'] = str(log['_id'])
            log['user_id'] = str(log['user_id'])
            log['document_id'] = str(log['document_id'])
        
        return logs
    
    @classmethod
    def get_case_access_log(cls, case_id, limit=100):
        """Get access log for all documents in a case"""
        logs = list(cls.collection.find({
            'case_id': case_id
        }).sort('timestamp', -1).limit(limit))
        
        # Convert ObjectIds
        for log in logs:
            log['_id'] = str(log['_id'])
            log['user_id'] = str(log['user_id'])
            if log.get('document_id'):
                log['document_id'] = str(log['document_id'])
        
        return logs
