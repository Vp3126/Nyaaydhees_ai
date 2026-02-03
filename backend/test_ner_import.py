import sys
import os
sys.path.append(os.getcwd())

print("Testing NER Service Import...")

try:
    from services.ner_service import get_ner_service
    print("[OK] NER Service imported successfully")
    
    print("\nInitializing NER service...")
    service = get_ner_service()
    print("[OK] NER Service initialized")
    
    print("\nTesting extraction...")
    test_text = "Section 302 IPC. The accused was arrested in Delhi High Court."
    result = service.extract_entities(test_text, "test_doc", "test_case", "test_user")
    
    print("\n[OK] Extraction successful!")
    print(f"Extracted entities: {len(result)} types")
    for key, values in result.items():
        if values:
            print(f"  {key}: {values}")
    
except Exception as e:
    print(f"\n[ERROR] {e}")
    import traceback
    traceback.print_exc()
