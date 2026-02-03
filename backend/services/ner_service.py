"""
NER Service using Legal NER Pipeline
Extracts legal entities from OCR text
"""

import sys
import os

# Add ner module to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'ner'))

from legal_ner_pipeline import LegalNERPipeline
from models.document import Document
from models.case import Case


class NERService:
    """Service for extracting legal entities from documents"""
    
    def __init__(self):
        """Initialize Legal NER Pipeline"""
        print("Initializing NER Service...")
        self.ner = LegalNERPipeline()
        print("NER Service ready!")
    
    def extract_entities(self, text, document_id, case_id, user_id):
        """
        Extract legal entities from OCR text
        
        Args:
            text: OCR extracted text
            document_id: MongoDB document ID
            case_id: Case ID to link entities
            user_id: User who uploaded document
        """
        try:
            print(f"Extracting entities from document: {document_id}")
            
            # Run NER
            entities = self.ner.extract_entities(text)
            
            # Prepare simplified entity data for storage (All 14 entity types)
            ner_data = {
                'case_numbers': [e['text'] for e in entities.get('CASE_NUMBER', [])],
                'petitioners': [e['text'] for e in entities.get('PETITIONER', [])],
                'respondents': [e['text'] for e in entities.get('RESPONDENT', [])],
                'judges': [e['text'] for e in entities.get('JUDGE', [])],
                'lawyers': [e['text'] for e in entities.get('LAWYER', [])],
                'dates': [e['text'] for e in entities.get('DATE', [])],
                'courts': [e['text'] for e in entities.get('COURT', [])],
                'provisions': [e['text'] for e in entities.get('PROVISION', [])],
                'statutes': [e['text'] for e in entities.get('STATUTE', [])],
                'precedents': [e['text'] for e in entities.get('PRECEDENT', [])],
                'witnesses': [e['text'] for e in entities.get('WITNESS', [])],
                'gpe': [e['text'] for e in entities.get('GPE', [])],
                'org': [e['text'] for e in entities.get('ORG', [])],
                'other_person': [e['text'] for e in entities.get('OTHER_PERSON', [])]
            }
            
            # Update document with NER results
            Document.update_ner_results(document_id, ner_data)
            
            # Update/Create case with NER entities
            case_data = {
                'case_id': case_id,
                'case_name': self._generate_case_name(ner_data),
                'petitioner': ner_data['petitioners'][0] if ner_data['petitioners'] else '',
                'respondent': ner_data['respondents'][0] if ner_data['respondents'] else '',
                'filing_date': ner_data['dates'][0] if ner_data['dates'] else None,
                'sections': ner_data['provisions'][:10],  # Limit to first 10
                'judges': ner_data['judges'][:5],
                'lawyers': ner_data['lawyers'][:10],
                'court': ner_data['courts'][0] if ner_data['courts'] else '',
                'created_by': user_id
            }
            
            Case.create_or_update(case_data)
            Case.increment_document_count(case_id)
            
            print(f"[OK] NER completed: {len(ner_data['petitioners'])} petitioners, {len(ner_data['respondents'])} respondents, {len(ner_data['provisions'])} provisions")
            
            return ner_data
            
        except Exception as e:
            print(f"[ERROR] NER failed: {str(e)}")
            import traceback
            traceback.print_exc()
            raise
    
    def _generate_case_name(self, ner_data):
        """Generate case name from NER data"""
        petitioner = ner_data['petitioners'][0] if ner_data['petitioners'] else 'Unknown'
        respondent = ner_data['respondents'][0] if ner_data['respondents'] else 'Unknown'
        return f"{petitioner} vs {respondent}"


# Global NER service instance
ner_service = None

def get_ner_service():
    """Get or create NER service instance"""
    global ner_service
    if ner_service is None:
        ner_service = NERService()
    return ner_service
