import spacy

print("Testing Legal NER Model...")
print("=" * 50)

try:
    # Load the model
    print("Loading en_legal_ner_trf model...")
    nlp = spacy.load("en_legal_ner_trf")
    print("[OK] Model loaded successfully!")
    
    # Test text
    test_text = """
    Section 319 Cr.P.C. contemplates a situation where the evidence adduced by 
    the prosecution for Respondent No.3-G. Sambiah on 20th June 1984 at Delhi High Court.
    Hon'ble Justice ABC presided over the case. Advocate XYZ appeared for the petitioner.
    """
    
    print("\nTest text:")
    print(test_text)
    
    # Process text
    print("\nExtracting entities...")
    doc = nlp(test_text)
    
    # Print entities
    print("\nExtracted Entities:")
    print("-" * 50)
    for ent in doc.ents:
        print(f"{ent.text:30} | {ent.label_}")
    
    print("\n[OK] NER model working correctly!")
    print("=" * 50)
    
except Exception as e:
    print(f"\n[ERROR] Model test failed: {e}")
    import traceback
    traceback.print_exc()
