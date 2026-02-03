import sys
import os

# Add backend to path
sys.path.append(os.getcwd())

print("Testing NER Service...")

try:
    from services.ner_service import get_ner_service
    
    print("Getting NER service instance...")
    service = get_ner_service()
    
    print("Running dummy extraction...")
    text = "Section 302 IPC. The accused John Doe was arrested in Delhi."
    entities = service.extract_entities(text, "dummy_doc_id", "dummy_case_id", "dummy_user_id")
    
    print("\nExtraction Result:")
    print(entities)
    print("\n[OK] NER Service works!")
    
except Exception as e:
    print(f"\n[ERROR] NER Service Failed: {e}")
    import traceback
    traceback.print_exc()
