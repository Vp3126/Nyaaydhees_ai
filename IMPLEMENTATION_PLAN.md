# IMPLEMENTATION PLAN: Summary + Rhetorical Role + NER Pipeline

## Current Status: ✅ Services Created

### Files Created:
1. ✅ `services/summary_service.py` - Summary generation wrapper
2. ✅ `services/rhetorical_service.py` - Rhetorical role classification
3. ✅ `services/summary/legal_summ.py` - DSDR summarization algorithm
4. ✅ `services/summary/rhetorical_classifier.py` - Model training code
5. ✅ `services/summary/nyay_segmentation_model_merged.pth` - Trained model (426MB)
6. ✅ `models/document.py` - Updated with summary/rhetorical fields

---

## NEXT STEPS:

### Step 1: Update Upload Pipeline (app.py)
**Location:** `app.py` line 456 (`process_document` function)

**Current Flow:**
```
OCR → NER on OCR text → Done
```

**New Flow:**
```
OCR → Rhetorical Classification → Summary → NER on Summary → Done
```

**Changes Needed:**
1. Import new services
2. After OCR completes, split text into sentences
3. Run rhetorical classification
4. Generate summary from classified sentences
5. Run NER on summary (not OCR text)
6. Store all results in document

### Step 2: Update AI Analysis API
**Location:** `app.py` - Analysis routes

**Add/Update:**
- Return summary in analysis response
- Return rhetorical roles
- Return NER entities from summary

### Step 3: Update Frontend (AI Analysis Page)
**Location:** `src/pages/Analysis.tsx`

**Display:**
- Summary section
- Rhetorical roles (color-coded)
- NER entities from summary
- Download button (future: highlighted PDF)

---

## ESTIMATED TIME:
- Step 1: 30 minutes
- Step 2: 15 minutes  
- Step 3: 45 minutes
**Total: ~1.5 hours**

---

## DEPENDENCIES TO INSTALL:
```bash
pip install spacy
python -m spacy download en_core_web_sm
```

---

## TESTING PLAN:
1. Upload a PDF
2. Check backend logs for processing steps
3. Go to AI Analysis page
4. Enter case number
5. Verify all data displays correctly

---

**Ready to proceed with implementation?**
