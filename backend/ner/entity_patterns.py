"""
Entity Patterns for Legal NER
Centralized repository of regex patterns and gazetteers for all 14 entity types
"""

import re
from typing import Dict, List, Pattern

# ============================================================================
# TIER 1: CRITICAL ENTITIES (High Priority)
# ============================================================================

# CASE_NUMBER Patterns
CASE_NUMBER_PATTERNS = [
    # Writ Petition: W.P. (C) No. 1234/2023, WP 1234 of 2023
    r'(?:W\.?\s*P\.?|Writ\s+Petition)\s*(?:\([^)]+\))?\s*(?:No\.?)?\s*(\d+)\s*(?:of|/)\s*(\d{4})',
    
    # Criminal Appeal: Crl. Appeal No. 567/2022, Criminal Appeal 567 of 2022
    r'(?:Crl\.?\s*Appeal|Criminal\s+Appeal)\s*(?:No\.?)?\s*(\d+)\s*(?:of|/)\s*(\d{4})',
    
    # Civil Appeal: Civil Appeal No. 890/2021
    r'Civil\s+Appeal\s*(?:No\.?)?\s*(\d+)\s*(?:of|/)\s*(\d{4})',
    
    # Special Leave Petition: SLP (Crl.) No. 123/2023, S.L.P. 123 of 2023
    r'(?:S\.?\s*L\.?\s*P\.?|Special\s+Leave\s+Petition)\s*(?:\([^)]+\))?\s*(?:No\.?)?\s*(\d+)\s*(?:of|/)\s*(\d{4})',
    
    # Bail Application: Bail Appln. No. 456/2023
    r'Bail\s+(?:Application|Appln\.?)\s*(?:No\.?)?\s*(\d+)\s*(?:of|/)\s*(\d{4})',
    
    # Misc. Petition: Misc. Pet. No. 789/2022
    r'(?:Misc\.?|Miscellaneous)\s+(?:Pet\.?|Petition)\s*(?:No\.?)?\s*(\d+)\s*(?:of|/)\s*(\d{4})',
    
    # Execution Petition: Ex. P. No. 111/2023
    r'(?:Ex\.?\s*P\.?|Execution\s+Petition)\s*(?:No\.?)?\s*(\d+)\s*(?:of|/)\s*(\d{4})',
]

# COURT Patterns
COURT_PATTERNS = [
    # Supreme Court
    r'(?:IN\s+THE\s+)?SUPREME\s+COURT\s+OF\s+INDIA',
    
    # High Courts
    r'(?:IN\s+THE\s+)?HIGH\s+COURT\s+OF\s+([A-Z][A-Z\s]+?)(?:\s+AT\s+([A-Z][A-Z\s]+))?',
    r'(?:IN\s+THE\s+)?([A-Z][A-Z\s]+?)\s+HIGH\s+COURT',
    
    # District Courts
    r'(?:IN\s+THE\s+)?(?:DISTRICT|SESSIONS?)\s+COURT\s+(?:OF\s+)?([A-Z][A-Z\s]+)',
    
    # Special Courts
    r'(?:IN\s+THE\s+)?(?:SPECIAL|FAST\s+TRACK)\s+COURT\s+(?:FOR\s+)?([A-Z][A-Z\s]+)',
]

# DATE Patterns
DATE_PATTERNS = [
    # DD/MM/YYYY or DD-MM-YYYY
    r'\b(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})\b',
    
    # DD Month YYYY: 23 December 2023, 23rd December 2023
    r'\b(\d{1,2})(?:st|nd|rd|th)?\s+(January|February|March|April|May|June|July|August|September|October|November|December)[,\s]+(\d{4})\b',
    
    # Month DD, YYYY: December 23, 2023
    r'\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})\b',
    
    # YYYY-MM-DD (ISO format)
    r'\b(\d{4})-(\d{2})-(\d{2})\b',
]

# JUDGE Patterns
JUDGE_PATTERNS = [
    # Hon'ble Mr./Ms. Justice [Name] (capture only name)
    r"Hon['’]ble\s+(?:Mr\.?|Ms\.?|Mrs\.?)\s+Justice\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})",
    
    # Justice [Name] (capture only name, max 3 words)
    r'Justice\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})(?=\s|$|,)',
    
    # Coram: [Name], J.
    r'Coram:\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2}),?\s*J\.?',
    
    # Before: [Name], J.
    r'Before:\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2}),?\s*J\.?',
    
    # Chief Justice [Name]
    r'Chief\s+Justice\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})',
]

# PROVISION Patterns
PROVISION_PATTERNS = {
    'IPC': [
        # Section 302 IPC, Section 302 of IPC, Section 302 of the IPC
        r'Section\s+(\d+[A-Z]?)\s+(?:of\s+)?(?:the\s+)?I\.?P\.?C\.?',
        r'Sec\.?\s+(\d+[A-Z]?)\s+I\.?P\.?C\.?',
    ],
    'CrPC': [
        # Section 438 CrPC, Section 438 of the CrPC
        r'Section\s+(\d+[A-Z]?)\s+(?:of\s+)?(?:the\s+)?Cr\.?P\.?C\.?',
        r'Sec\.?\s+(\d+[A-Z]?)\s+Cr\.?P\.?C\.?',
    ],
    'CPC': [
        # Order XXI Rule 1 CPC, Section 9 CPC
        r'(?:Order|Section)\s+([IVX]+|\d+)\s+(?:Rule\s+)?(\d+)?\s+(?:of\s+)?(?:the\s+)?C\.?P\.?C\.?',
    ],
    'Constitution': [
        # Article 21 of the Constitution, Article 21
        r'Article\s+(\d+[A-Z]?)\s+(?:of\s+)?(?:the\s+)?Constitution',
        r'Art\.?\s+(\d+[A-Z]?)\s+(?:of\s+)?(?:the\s+)?Constitution',
    ],
    'Evidence_Act': [
        # Section 65B of Evidence Act
        r'Section\s+(\d+[A-Z]?)\s+(?:of\s+)?(?:the\s+)?Evidence\s+Act',
    ],
}

# ============================================================================
# TIER 2: IMPORTANT ENTITIES (Medium Priority)
# ============================================================================

# PETITIONER/RESPONDENT Patterns
PARTY_PATTERNS = [
    # Petitioner: [Name] ... v. Respondent: [Name]
    r'Petitioner:\s*([A-Z][A-Za-z\s\.,&]+?)\s+v\.?\s+Respondent:\s*([A-Z][A-Za-z\s\.,&]+?)(?=\n|$)',
    
    # ABC Ltd. v. XYZ Corp. (capture up to newline or punctuation)
    r'([A-Z][A-Za-z\s\.,&]{3,50}?)\s+(?:v\.?|vs\.?)\s+([A-Z][A-Za-z\s\.,&]{3,50}?)(?=\n|$|\s{2,})',
]

# LAWYER Patterns
LAWYER_PATTERNS = [
    # Mr./Ms. [Name], Advocate/Senior Advocate
    r'(?:Mr\.?|Ms\.?|Mrs\.?)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2}),?\s+(?:Senior\s+)?(?:Advocate|Adv\.?|Counsel|Additional\s+Solicitor\s+General)',
    
    # For Petitioner: [Name]
    r'For\s+(?:Petitioner|Appellant|Plaintiff|Respondent|Defendant):\s+(?:Mr\.?|Ms\.?|Mrs\.?)?\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})',
    
    # Learned counsel [Name]
    r'Learned\s+(?:counsel|advocate)\s+(?:Mr\.?|Ms\.?|Mrs\.?)?\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})',
]

# STATUTE Patterns
STATUTE_PATTERNS = [
    # Indian Penal Code, 1860
    r'Indian\s+Penal\s+Code,?\s*(?:1860)?',
    
    # Code of Criminal Procedure, 1973
    r'Code\s+of\s+Criminal\s+Procedure,?\s*(?:1973)?',
    
    # Code of Civil Procedure, 1908
    r'Code\s+of\s+Civil\s+Procedure,?\s*(?:1908)?',
    
    # Constitution of India
    r'Constitution\s+of\s+India',
    
    # [Act Name] Act, [Year]
    r'([A-Z][A-Za-z\s]+?)\s+Act,?\s*(\d{4})',
]

# PRECEDENT Patterns
PRECEDENT_PATTERNS = [
    # Case Name v. Case Name (Year)
    r'([A-Z][A-Za-z\s]+?)\s+v\.?\s+([A-Z][A-Za-z\s]+?)\s*\((\d{4})\)',
    
    # AIR 1973 SC 1461, SCC 2020 SC 123
    r'(?:AIR|SCC|SCR)\s+(\d{4})\s+([A-Z]+)\s+(\d+)',
    
    # (2020) 5 SCC 123
    r'\((\d{4})\)\s+(\d+)\s+(SCC|SCR|AIR)\s+(\d+)',
]

# ============================================================================
# TIER 3: CONTEXTUAL ENTITIES (Lower Priority)
# ============================================================================

# WITNESS Patterns
WITNESS_PATTERNS = [
    # PW-1: [Name], DW-2: [Name]
    r'(?:PW|DW)[-\s]*(\d+):?\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
    
    # Witness [Name]
    r'Witness\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
]

# GPE (Geo-Political Entity) Patterns
GPE_PATTERNS = [
    # State names will be matched via gazetteer
    # City names will be matched via gazetteer
]

# ============================================================================
# GAZETTEERS
# ============================================================================

# Indian States
INDIAN_STATES = [
    'Andhra Pradesh', 'Arunachal Pradesh', 'Assam', 'Bihar', 'Chhattisgarh',
    'Goa', 'Gujarat', 'Haryana', 'Himachal Pradesh', 'Jharkhand', 'Karnataka',
    'Kerala', 'Madhya Pradesh', 'Maharashtra', 'Manipur', 'Meghalaya', 'Mizoram',
    'Nagaland', 'Odisha', 'Punjab', 'Rajasthan', 'Sikkim', 'Tamil Nadu',
    'Telangana', 'Tripura', 'Uttar Pradesh', 'Uttarakhand', 'West Bengal',
    'Delhi', 'Jammu and Kashmir', 'Ladakh', 'Puducherry', 'Chandigarh'
]

# Major Indian Cities
INDIAN_CITIES = [
    'Mumbai', 'Delhi', 'Bangalore', 'Hyderabad', 'Ahmedabad', 'Chennai',
    'Kolkata', 'Surat', 'Pune', 'Jaipur', 'Lucknow', 'Kanpur', 'Nagpur',
    'Indore', 'Thane', 'Bhopal', 'Visakhapatnam', 'Pimpri-Chinchwad', 'Patna',
    'Vadodara', 'Ghaziabad', 'Ludhiana', 'Agra', 'Nashik', 'Faridabad',
    'Meerut', 'Rajkot', 'Kalyan-Dombivali', 'Vasai-Virar', 'Varanasi'
]

# Bailable IPC Sections (non-exhaustive list)
BAILABLE_IPC_SECTIONS = [
    '323', '324', '341', '342', '352', '354', '379', '403', '406', '417',
    '420', '426', '447', '448', '451', '504', '506', '509'
]

# Non-Bailable IPC Sections (serious crimes)
NON_BAILABLE_IPC_SECTIONS = [
    '302', '304', '307', '376', '392', '395', '396', '397', '398', '399',
    '400', '401', '402', '411', '412', '413', '414', '415', '416', '418'
]

# Common Legal Acts
COMMON_ACTS = [
    'Indian Penal Code',
    'Code of Criminal Procedure',
    'Code of Civil Procedure',
    'Indian Evidence Act',
    'Prevention of Corruption Act',
    'Negotiable Instruments Act',
    'Motor Vehicles Act',
    'Dowry Prohibition Act',
    'Protection of Women from Domestic Violence Act',
    'Right to Information Act',
    'Companies Act',
    'Income Tax Act',
]

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def compile_patterns(pattern_list: List[str]) -> List[Pattern]:
    """Compile regex patterns with IGNORECASE flag"""
    return [re.compile(p, re.IGNORECASE) for p in pattern_list]

def get_all_patterns() -> Dict:
    """Get all compiled patterns"""
    return {
        'CASE_NUMBER': compile_patterns(CASE_NUMBER_PATTERNS),
        'COURT': compile_patterns(COURT_PATTERNS),
        'DATE': compile_patterns(DATE_PATTERNS),
        'JUDGE': compile_patterns(JUDGE_PATTERNS),
        'PROVISION_IPC': compile_patterns(PROVISION_PATTERNS['IPC']),
        'PROVISION_CRPC': compile_patterns(PROVISION_PATTERNS['CrPC']),
        'PROVISION_CPC': compile_patterns(PROVISION_PATTERNS['CPC']),
        'PROVISION_CONSTITUTION': compile_patterns(PROVISION_PATTERNS['Constitution']),
        'PROVISION_EVIDENCE': compile_patterns(PROVISION_PATTERNS['Evidence_Act']),
        'PARTY': compile_patterns(PARTY_PATTERNS),
        'LAWYER': compile_patterns(LAWYER_PATTERNS),
        'STATUTE': compile_patterns(STATUTE_PATTERNS),
        'PRECEDENT': compile_patterns(PRECEDENT_PATTERNS),
        'WITNESS': compile_patterns(WITNESS_PATTERNS),
    }

def is_bailable_section(section_number: str) -> bool:
    """Check if an IPC section is bailable"""
    # Remove any letters (like 302A -> 302)
    section_num = ''.join(filter(str.isdigit, section_number))
    return section_num in BAILABLE_IPC_SECTIONS
