"""
Document Model for MongoDB
Handles document storage and OCR results
"""

from bson import ObjectId
from datetime import datetime
from database import db


class Document:
    collection = db['documents']
    
    @classmethod
    def create(cls, data):
        """Create a new document record"""
        document = {
            'filename': data['filename'],
            'original_filename': data.get('original_filename', data['filename']),
            'file_path': data['file_path'],
            'file_type': data.get('file_type', 'unknown'),
            'uploaded_by': ObjectId(data['uploaded_by']),
            'uploaded_at': datetime.utcnow(),
            'case_id': data.get('case_id'),  # Link to case
            'session_id': data.get('session_id'),  # Upload session (date-based)
            'ocr_status': data.get('ocr_status', 'pending'),
            'ocr_text': None,
            'ocr_confidence': None,
            'ocr_metadata': None,
            'processed_at': None,
            'file_size': data.get('file_size', 0),
            'ner_entities': None,  # NER extracted entities
            'ner_status': 'pending',  # pending, completed, failed
            'ner_processed_at': None,
            'summary': None,  # Generated summary text
            'summary_status': 'pending',  # pending, completed, failed
            'rhetorical_roles': None,  # List of (sentence, role) tuples
            'rhetorical_status': 'pending',  # pending, completed, failed
            'deleted': False  # Soft delete flag
        }
        
        result = cls.collection.insert_one(document)
        document['_id'] = result.inserted_id
        return document
    
    @classmethod
    def find_by_id(cls, document_id):
        """Find document by ID"""
        return cls.collection.find_one({'_id': ObjectId(document_id)})
    
    @classmethod
    def find_by_user(cls, user_id):
        """Find all documents uploaded by a user (excluding deleted)"""
        documents = list(cls.collection.find({
            'uploaded_by': ObjectId(user_id),
            'deleted': {'$ne': True}
        }).sort('uploaded_at', -1))
        # Convert ObjectId to string for JSON serialization
        for doc in documents:
            doc['_id'] = str(doc['_id'])
            doc['uploaded_by'] = str(doc['uploaded_by'])
        return documents
    
    @classmethod
    def update_ocr_results(cls, document_id, ocr_result):
        """Update document with OCR results"""
        update_data = {
            'ocr_status': 'completed',
            'ocr_result': ocr_result,  # Store entire result object
            'processed_at': datetime.utcnow()
        }
        
        cls.collection.update_one(
            {'_id': ObjectId(document_id)},
            {'$set': update_data}
        )
    
    @classmethod
    def update_ocr_status(cls, document_id, status, error=None):
        """Update OCR processing status"""
        update_data = {'ocr_status': status}
        if error:
            update_data['ocr_metadata'] = {'error': error}
        
        cls.collection.update_one(
            {'_id': ObjectId(document_id)},
            {'$set': update_data}
        )
    
    @classmethod
    def update_ner_results(cls, document_id, ner_entities):
        """Update document with NER results"""
        update_data = {
            'ner_entities': ner_entities,
            'ner_status': 'completed',
            'ner_processed_at': datetime.utcnow()
        }
        
        cls.collection.update_one(
            {'_id': ObjectId(document_id)},
            {'$set': update_data}
        )
    
    @classmethod
    def find_by_case_id(cls, case_id):
        """Find all non-deleted documents for a case"""
        documents = list(cls.collection.find({
            'case_id': case_id,
            'deleted': {'$ne': True}  # Exclude deleted documents
        }).sort('uploaded_at', -1))
        
        # Convert ObjectId to string
        for doc in documents:
            doc['_id'] = str(doc['_id'])
            doc['uploaded_by'] = str(doc['uploaded_by'])
        
        return documents
    
    @classmethod
    def delete(cls, document_id):
        """Delete a document"""
        return cls.collection.update_one(
            {'_id': ObjectId(document_id)},
            {'$set': {'deleted': True}}
        )
    
    @classmethod
    def find_all(cls, page=1, limit=20, case_id=None, sort_by='uploaded_at'):
        """
        Find all non-deleted documents (GLOBAL VISIBILITY)
        All authenticated users see the same documents
        
        Args:
            page: Page number (default: 1)
            limit: Documents per page (default: 20)
            case_id: Optional filter by case ID
            sort_by: Sort field (default: 'uploaded_at')
        
        Returns:
            dict with documents, total, page, pages
        """
        # Build query - NO user-based filtering
        query = {'deleted': {'$ne': True}}
        
        # Optional case filter
        if case_id:
            query['case_id'] = case_id
        
        # Get total count
        total = cls.collection.count_documents(query)
        
        # Get paginated documents
        documents = list(cls.collection.find(query)
            .sort(sort_by, -1)
            .skip((page - 1) * limit)
            .limit(limit))
        
        # Convert ObjectIds to strings
        for doc in documents:
            doc['_id'] = str(doc['_id'])
            doc['uploaded_by'] = str(doc['uploaded_by'])
        
        return {
            'documents': documents,
            'total': total,
            'page': page,
            'pages': (total + limit - 1) // limit if total > 0 else 0
        }

