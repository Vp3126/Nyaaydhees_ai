"""
Case Model for MongoDB
Handles case storage and case-document linking
"""

from bson import ObjectId
from datetime import datetime
from database import db


class Case:
    collection = db['cases']
    
    @classmethod
    def create(cls, data):
        """Create a new case record"""
        case = {
            'case_id': data['case_id'],  # Unique case identifier
            'case_name': data.get('case_name', ''),
            'petitioner': data.get('petitioner', ''),
            'respondent': data.get('respondent', ''),
            'filing_date': data.get('filing_date'),
            'sections': data.get('sections', []),
            'judges': data.get('judges', []),
            'lawyers': data.get('lawyers', []),
            'court': data.get('court', ''),
            'created_by': ObjectId(data['created_by']) if isinstance(data['created_by'], str) else data['created_by'],
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow(),
            'document_count': 0,
            'status': data.get('status', 'active'),
            'deleted': False  # Ensure case is not deleted
        }
        
        result = cls.collection.insert_one(case)
        case['_id'] = result.inserted_id
        return case
    
    @classmethod
    def find_by_case_id(cls, case_id):
        """Find case by unique case_id"""
        return cls.collection.find_one({'case_id': case_id})
    
    @classmethod
    def search_cases(cls, query, limit=10):
        """Search cases by case_id or case_name (for autocomplete, excludes deleted cases)"""
        regex_pattern = {'$regex': query, '$options': 'i'}
        cases = list(cls.collection.find({
            '$or': [
                {'case_id': regex_pattern},
                {'case_name': regex_pattern},
                {'petitioner': regex_pattern},
                {'respondent': regex_pattern}
            ],
            'deleted': {'$ne': True}  # Exclude deleted cases
        }).limit(limit))
        
        # Convert ObjectId to string
        for case in cases:
            case['_id'] = str(case['_id'])
            case['created_by'] = str(case['created_by'])
        
        return cases
    
    @classmethod
    def create_or_update(cls, case_data):
        """Create new case or update existing with NER data"""
        existing_case = cls.find_by_case_id(case_data['case_id'])
        
        if existing_case:
            # Update existing case with new NER data
            update_data = {
                'updated_at': datetime.utcnow()
            }
            
            # Update fields if provided and not empty
            if case_data.get('case_name'):
                update_data['case_name'] = case_data['case_name']
            if case_data.get('petitioner'):
                update_data['petitioner'] = case_data['petitioner']
            if case_data.get('respondent'):
                update_data['respondent'] = case_data['respondent']
            if case_data.get('filing_date'):
                update_data['filing_date'] = case_data['filing_date']
            if case_data.get('sections'):
                update_data['sections'] = list(set(existing_case.get('sections', []) + case_data['sections']))
            if case_data.get('judges'):
                update_data['judges'] = list(set(existing_case.get('judges', []) + case_data['judges']))
            if case_data.get('lawyers'):
                update_data['lawyers'] = list(set(existing_case.get('lawyers', []) + case_data['lawyers']))
            if case_data.get('court'):
                update_data['court'] = case_data['court']
            
            cls.collection.update_one(
                {'case_id': case_data['case_id']},
                {'$set': update_data}
            )
            
            return cls.find_by_case_id(case_data['case_id'])
        else:
            # Create new case
            return cls.create(case_data)
    
    @classmethod
    def increment_document_count(cls, case_id):
        """Increment document count for a case"""
        cls.collection.update_one(
            {'case_id': case_id},
            {'$inc': {'document_count': 1}}
        )
    
    @classmethod
    def get_all_cases(cls, user_id=None):
        """
        Get all non-deleted cases (GLOBAL VISIBILITY)
        All authenticated users see all cases
        """
        # Global visibility - no user filter by default
        query = {'deleted': {'$ne': True}}
        
        # Optional user filter (not used for global visibility)
        if user_id:
            query['created_by'] = ObjectId(user_id)
        
        cases = list(cls.collection.find(query).sort('updated_at', -1))
        
        # Convert ObjectId to string
        for case in cases:
            case['_id'] = str(case['_id'])
            case['created_by'] = str(case['created_by'])
        
        return cases
