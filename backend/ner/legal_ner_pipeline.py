"""
Legal Named Entity Recognition Pipeline for Indian Judicial Documents
Extracts 14 entity types using hybrid approach (transformers + rule-based)
"""

from typing import Dict, List, Tuple
import re
from entity_patterns import (
    get_all_patterns,
    INDIAN_STATES,
    INDIAN_CITIES,
    is_bailable_section,
    BAILABLE_IPC_SECTIONS,
    NON_BAILABLE_IPC_SECTIONS
)


class LegalNERPipeline:
    """Legal NER pipeline for extracting 14 entity types from Indian judicial documents"""
    
    # 14 Entity Types
    ENTITY_TYPES = [
        'COURT', 'PETITIONER', 'RESPONDENT', 'JUDGE', 'LAWYER',
        'DATE', 'ORG', 'GPE', 'STATUTE', 'PROVISION',
        'PRECEDENT', 'CASE_NUMBER', 'WITNESS', 'OTHER_PERSON'
    ]
    
    def __init__(self):
        """Initialize Legal NER models and patterns"""
        self.ner_model = None
        self.patterns = get_all_patterns()
        
        try:
            import spacy
            
            # Load en_legal_ner_trf model from OpenNyAI using spaCy
            # This model is specifically trained for Indian legal documents
            print("Loading en_legal_ner_trf model...")
            try:
                # Try to load the model
                self.ner_model = spacy.load("en_legal_ner_trf")
                print("[OK] Legal NER model (en_legal_ner_trf) loaded successfully via spaCy")
            except OSError:
                # Model not installed, try to download and install
                print("Model not found. Downloading en_legal_ner_trf...")
                import subprocess
                subprocess.run([
                    "pip", "install",
                    "https://huggingface.co/opennyaiorg/en_legal_ner_trf/resolve/main/en_legal_ner_trf-any-py3-none-any.whl"
                ], check=False)
                self.ner_model = spacy.load("en_legal_ner_trf")
                print("[OK] Legal NER model (en_legal_ner_trf) downloaded and loaded successfully")
            
        except ImportError:
            print("[ERROR] spaCy not installed. Install with: pip install spacy")
        except Exception as e:
            print(f"[ERROR] Error loading Legal NER model: {e}")
            print("  Falling back to rule-based extraction only")


    
    def extract_entities(self, text: str) -> Dict[str, List]:
        """
        Extract all 14 entity types from text
        
        Args:
            text: Normalized OCR text
            
        Returns:
            Dict with entity types and extracted values
        """
        entities = {entity_type: [] for entity_type in self.ENTITY_TYPES}
        
        # Transformer-based NER (if available)
        if self.ner_model:
            try:
                # Process in chunks due to token limit
                transformer_entities = self._extract_with_transformer(text)
                
                # Merge transformer results
                for entity_type, entity_list in transformer_entities.items():
                    entities[entity_type].extend(entity_list)
                    
            except Exception as e:
                print(f"NER model error: {e}")
        
        # Rule-based extraction (always runs)
        # Tier 1: Critical Entities
        entities['CASE_NUMBER'].extend(self._extract_case_numbers(text))
        entities['COURT'].extend(self._extract_courts(text))
        entities['DATE'].extend(self._extract_dates(text))
        entities['JUDGE'].extend(self._extract_judges(text))
        entities['PROVISION'].extend(self._extract_provisions(text))
        
        # Tier 2: Important Entities
        petitioner, respondent = self._extract_parties(text)
        entities['PETITIONER'].extend(petitioner)
        entities['RESPONDENT'].extend(respondent)
        entities['LAWYER'].extend(self._extract_lawyers(text))
        entities['STATUTE'].extend(self._extract_statutes(text))
        entities['PRECEDENT'].extend(self._extract_precedents(text))
        
        # Tier 3: Contextual Entities
        entities['GPE'].extend(self._extract_gpe(text))
        entities['WITNESS'].extend(self._extract_witnesses(text))
        
        # Deduplicate entities
        for entity_type in entities:
            entities[entity_type] = self._deduplicate_entities(entities[entity_type])
        
        return entities
    
    # ========================================================================
    # TIER 1: CRITICAL ENTITIES
    # ========================================================================
    
    def _extract_case_numbers(self, text: str) -> List[Dict]:
        """Extract case numbers using regex patterns"""
        case_numbers = []
        
        for pattern in self.patterns['CASE_NUMBER']:
            matches = pattern.finditer(text)
            for match in matches:
                case_numbers.append({
                    'text': match.group(0).strip(),
                    'confidence': 1.0,
                    'start': match.start(),
                    'end': match.end(),
                    'type': 'CASE_NUMBER'
                })
        
        return case_numbers
    
    def _extract_courts(self, text: str) -> List[Dict]:
        """Extract court names"""
        courts = []
        
        for pattern in self.patterns['COURT']:
            matches = pattern.finditer(text)
            for match in matches:
                courts.append({
                    'text': match.group(0).strip(),
                    'confidence': 1.0,
                    'start': match.start(),
                    'end': match.end(),
                    'type': 'COURT'
                })
        
        return courts
    
    def _extract_dates(self, text: str) -> List[Dict]:
        """Extract dates in various formats"""
        dates = []
        
        for pattern in self.patterns['DATE']:
            matches = pattern.finditer(text)
            for match in matches:
                dates.append({
                    'text': match.group(0).strip(),
                    'confidence': 1.0,
                    'start': match.start(),
                    'end': match.end(),
                    'type': 'DATE'
                })
        
        return dates
    
    def _extract_judges(self, text: str) -> List[Dict]:
        """Extract judge names"""
        judges = []
        
        for pattern in self.patterns['JUDGE']:
            matches = pattern.finditer(text)
            for match in matches:
                # Extract judge name (usually in group 1)
                judge_name = match.group(1) if match.groups() else match.group(0)
                judges.append({
                    'text': judge_name.strip(),
                    'confidence': 0.95,
                    'start': match.start(),
                    'end': match.end(),
                    'type': 'JUDGE'
                })
        
        return judges
    
    def _extract_provisions(self, text: str) -> List[Dict]:
        """Extract legal provisions (IPC, CrPC, CPC, Constitution, etc.)"""
        provisions = []
        
        # IPC Sections
        for pattern in self.patterns['PROVISION_IPC']:
            matches = pattern.finditer(text)
            for match in matches:
                section_num = match.group(1) if match.groups() else 'Unknown'
                provisions.append({
                    'text': match.group(0).strip(),
                    'section': section_num,
                    'statute_type': 'IPC',
                    'is_bailable': is_bailable_section(section_num),
                    'confidence': 1.0,
                    'start': match.start(),
                    'end': match.end(),
                    'type': 'PROVISION'
                })
        
        # CrPC Sections
        for pattern in self.patterns['PROVISION_CRPC']:
            matches = pattern.finditer(text)
            for match in matches:
                section_num = match.group(1) if match.groups() else 'Unknown'
                provisions.append({
                    'text': match.group(0).strip(),
                    'section': section_num,
                    'statute_type': 'CrPC',
                    'confidence': 1.0,
                    'start': match.start(),
                    'end': match.end(),
                    'type': 'PROVISION'
                })
        
        # CPC Sections
        for pattern in self.patterns['PROVISION_CPC']:
            matches = pattern.finditer(text)
            for match in matches:
                provisions.append({
                    'text': match.group(0).strip(),
                    'statute_type': 'CPC',
                    'confidence': 1.0,
                    'start': match.start(),
                    'end': match.end(),
                    'type': 'PROVISION'
                })
        
        # Constitutional Articles
        for pattern in self.patterns['PROVISION_CONSTITUTION']:
            matches = pattern.finditer(text)
            for match in matches:
                article_num = match.group(1) if match.groups() else 'Unknown'
                provisions.append({
                    'text': match.group(0).strip(),
                    'article': article_num,
                    'statute_type': 'Constitution',
                    'confidence': 1.0,
                    'start': match.start(),
                    'end': match.end(),
                    'type': 'PROVISION'
                })
        
        # Evidence Act Sections
        for pattern in self.patterns['PROVISION_EVIDENCE']:
            matches = pattern.finditer(text)
            for match in matches:
                section_num = match.group(1) if match.groups() else 'Unknown'
                provisions.append({
                    'text': match.group(0).strip(),
                    'section': section_num,
                    'statute_type': 'Evidence Act',
                    'confidence': 1.0,
                    'start': match.start(),
                    'end': match.end(),
                    'type': 'PROVISION'
                })
        
        return provisions
    
    # ========================================================================
    # TIER 2: IMPORTANT ENTITIES
    # ========================================================================
    
    def _extract_parties(self, text: str) -> Tuple[List[Dict], List[Dict]]:
        """Extract petitioner and respondent names"""
        petitioners = []
        respondents = []
        
        for pattern in self.patterns['PARTY']:
            matches = pattern.finditer(text)
            for match in matches:
                if len(match.groups()) >= 2:
                    petitioner_name = match.group(1).strip()
                    respondent_name = match.group(2).strip()
                    
                    petitioners.append({
                        'text': petitioner_name,
                        'confidence': 0.9,
                        'start': match.start(1),
                        'end': match.end(1),
                        'type': 'PETITIONER'
                    })
                    
                    respondents.append({
                        'text': respondent_name,
                        'confidence': 0.9,
                        'start': match.start(2),
                        'end': match.end(2),
                        'type': 'RESPONDENT'
                    })
        
        return petitioners, respondents
    
    def _extract_lawyers(self, text: str) -> List[Dict]:
        """Extract lawyer/advocate names"""
        lawyers = []
        
        for pattern in self.patterns['LAWYER']:
            matches = pattern.finditer(text)
            for match in matches:
                lawyer_name = match.group(1) if match.groups() else match.group(0)
                lawyers.append({
                    'text': lawyer_name.strip(),
                    'confidence': 0.85,
                    'start': match.start(),
                    'end': match.end(),
                    'type': 'LAWYER'
                })
        
        return lawyers
    
    def _extract_statutes(self, text: str) -> List[Dict]:
        """Extract statute/act names"""
        statutes = []
        
        for pattern in self.patterns['STATUTE']:
            matches = pattern.finditer(text)
            for match in matches:
                statutes.append({
                    'text': match.group(0).strip(),
                    'confidence': 0.95,
                    'start': match.start(),
                    'end': match.end(),
                    'type': 'STATUTE'
                })
        
        return statutes
    
    def _extract_precedents(self, text: str) -> List[Dict]:
        """Extract case citations and precedents"""
        precedents = []
        
        for pattern in self.patterns['PRECEDENT']:
            matches = pattern.finditer(text)
            for match in matches:
                precedents.append({
                    'text': match.group(0).strip(),
                    'confidence': 0.9,
                    'start': match.start(),
                    'end': match.end(),
                    'type': 'PRECEDENT'
                })
        
        return precedents
    
    # ========================================================================
    # TIER 3: CONTEXTUAL ENTITIES
    # ========================================================================
    
    def _extract_gpe(self, text: str) -> List[Dict]:
        """Extract geo-political entities (states, cities)"""
        gpe = []
        
        # Match Indian states
        for state in INDIAN_STATES:
            pattern = re.compile(r'\b' + re.escape(state) + r'\b', re.IGNORECASE)
            matches = pattern.finditer(text)
            for match in matches:
                gpe.append({
                    'text': match.group(0),
                    'gpe_type': 'STATE',
                    'confidence': 1.0,
                    'start': match.start(),
                    'end': match.end(),
                    'type': 'GPE'
                })
        
        # Match Indian cities
        for city in INDIAN_CITIES:
            pattern = re.compile(r'\b' + re.escape(city) + r'\b', re.IGNORECASE)
            matches = pattern.finditer(text)
            for match in matches:
                gpe.append({
                    'text': match.group(0),
                    'gpe_type': 'CITY',
                    'confidence': 0.95,
                    'start': match.start(),
                    'end': match.end(),
                    'type': 'GPE'
                })
        
        return gpe
    
    def _extract_witnesses(self, text: str) -> List[Dict]:
        """Extract witness names"""
        witnesses = []
        
        for pattern in self.patterns['WITNESS']:
            matches = pattern.finditer(text)
            for match in matches:
                witness_name = match.group(2) if len(match.groups()) >= 2 else match.group(1)
                witness_num = match.group(1) if len(match.groups()) >= 2 else None
                
                witnesses.append({
                    'text': witness_name.strip() if witness_name else match.group(0),
                    'witness_number': witness_num,
                    'confidence': 0.9,
                    'start': match.start(),
                    'end': match.end(),
                    'type': 'WITNESS'
                })
        
        return witnesses
    
    # ========================================================================
    # SPACY MODEL-BASED EXTRACTION
    # ========================================================================
    
    def _extract_with_transformer(self, text: str) -> Dict[str, List]:
        """Extract entities using spaCy en_legal_ner_trf model"""
        entities = {entity_type: [] for entity_type in self.ENTITY_TYPES}
        
        if not self.ner_model:
            return entities
        
        try:
            # Process text with spaCy model
            doc = self.ner_model(text[:1000000])  # spaCy can handle long texts
            
            # Extract entities from spaCy doc
            for ent in doc.ents:
                entity_type = ent.label_.upper()
                entity_text = ent.text
                
                # Map spaCy entity types to our schema
                mapped_type = self._map_entity_type(entity_type)
                
                if mapped_type in entities:
                    entities[mapped_type].append({
                        'text': entity_text,
                        'confidence': 0.9,  # spaCy doesn't provide confidence scores by default
                        'start': ent.start_char,
                        'end': ent.end_char,
                        'type': mapped_type
                    })
        except Exception as e:
            print(f"Error processing with spaCy model: {e}")
        
        return entities

    
    def _map_entity_type(self, ner_type: str) -> str:
        """Map InLegalNER entity types to our 14 types"""
        mapping = {
            'JUDGE': 'JUDGE',
            'LAWYER': 'LAWYER',
            'PETITIONER': 'PETITIONER',
            'RESPONDENT': 'RESPONDENT',
            'COURT': 'COURT',
            'ORG': 'ORG',
            'GPE': 'GPE',
            'PERSON': 'OTHER_PERSON',
            'DATE': 'DATE',
            'STATUTE': 'STATUTE',
            'PROVISION': 'PROVISION',
            'PRECEDENT': 'PRECEDENT',
            'WITNESS': 'WITNESS',
        }
        
        return mapping.get(ner_type, 'OTHER_PERSON')
    
    # ========================================================================
    # UTILITY FUNCTIONS
    # ========================================================================
    
    def _deduplicate_entities(self, entity_list: List[Dict]) -> List[Dict]:
        """Remove duplicate entities based on text and position"""
        seen = set()
        unique_entities = []
        
        for entity in entity_list:
            # Create unique key from text and approximate position
            key = (entity['text'].lower(), entity.get('start', 0) // 10)
            
            if key not in seen:
                seen.add(key)
                unique_entities.append(entity)
        
        return unique_entities
    
    def get_entity_summary(self, entities: Dict[str, List]) -> Dict:
        """Get summary statistics of extracted entities"""
        summary = {}
        
        for entity_type, entity_list in entities.items():
            summary[entity_type] = {
                'count': len(entity_list),
                'unique_count': len(set(e['text'].lower() for e in entity_list)),
                'avg_confidence': sum(e.get('confidence', 0) for e in entity_list) / len(entity_list) if entity_list else 0
            }
        
        return summary
