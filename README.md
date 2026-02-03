# NyaayDheesAI - Judicial Case Analysis System

## 🎯 Project Overview

**NyaayDheesAI** is a comprehensive AI-powered judicial case analysis system designed for Indian courts. It provides automated document processing, legal entity extraction, rhetorical role classification, and case summarization capabilities.

---

## ✨ Key Features

### 1. **User Management System**
- **Role-based Access Control (RBAC)**
  - Super Owner (highest privileges)
  - Admin (user management, approvals)
  - Judge (case analysis, document upload)
- **User Registration & Approval Workflow**
  - Email-based registration
  - Admin/Super Owner approval required
  - Rejection with reason
  - Re-registration support for rejected users
- **Email Notifications**
  - Approval/Rejection notifications
  - Gmail SMTP integration

### 2. **Document Processing Pipeline**
- **OCR (Optical Character Recognition)**
  - Tesseract OCR engine (v5.5.0)
  - PDF to image conversion
  - Confidence scoring
  - Support for scanned documents
  
- **Rhetorical Role Classification**
  - Custom PyTorch model (`nyay_segmentation_model_merged.pth`)
  - Classifies sentences into:
    - FACTS (yellow badge)
    - ARGUMENT (orange badge)
    - ANALYSIS (blue badge)
    - STATUTE (green badge)
    - JUDGEMENT (pink badge)
  
- **Legal Document Summarization**
  - Extractive summarization using `legal_summ.py`
  - Section-based summary generation:
    - === FACTS ===
    - === ARGUMENT ===
    - === STATUTE ===
    - === JUDGEMENT ===
  
- **Named Entity Recognition (NER)**
  - Extracts 14 legal entity types:
    - Petitioners
    - Respondents
    - Judges
    - Lawyers
    - Provisions
    - Statutes & Acts
    - Precedents
    - Case Numbers
    - Dates
    - Courts
    - Witnesses
    - Locations (GPE)
    - Organizations
    - Other Persons
  - Rule-based extraction with spaCy (`en_core_web_sm`)

### 3. **Case Management**
- **Global Visibility**
  - All authenticated users can view all cases
  - No user-specific restrictions
- **Soft Deletion**
  - Cases/documents marked as `deleted: true`
  - Excluded from search results
  - Data preserved for recovery
- **Search & Autocomplete**
  - Case ID search
  - Document search
  - Real-time autocomplete
  - Filters deleted items automatically

### 4. **AI Analysis Dashboard**
- **Interactive UI**
  - Case ID search
  - Document summary display
  - Rhetorical role visualization (color-coded badges)
  - NER entity cards (categorized)
- **Frontend Aggregation**
  - Aggregates data from multiple documents
  - Deduplicates entities
  - Handles missing data gracefully

---

## 🛠️ Technology Stack

### **Backend**
- **Framework:** Flask 3.0.0
- **Database:** MongoDB (pymongo 4.6.0)
- **Authentication:** JWT (PyJWT 2.8.0) + bcrypt 4.1.2
- **OCR:** Tesseract + pytesseract, pdf2image, Pillow
- **AI/ML:**
  - PyTorch 2.9.1 (Rhetorical classification)
  - Transformers 4.57.3 (NLP models)
  - spaCy 3.8.11 + en_core_web_sm (NER)
  - scikit-learn 1.8.0 (ML utilities)
  - TensorFlow 2.x (Model dependencies)
- **Email:** SMTP (Gmail integration)
- **Environment:** python-dotenv 1.0.0

### **Frontend**
- **Framework:** React 18 + TypeScript
- **Build Tool:** Vite 5.4.19
- **UI Library:** Custom components with Tailwind CSS
- **Routing:** React Router
- **State Management:** React Hooks (useState, useEffect)
- **HTTP Client:** Fetch API

### **Development Tools**
- **Version Control:** Git
- **Package Managers:** npm (frontend), pip (backend)
- **Code Editor:** VS Code (recommended)

---

## 📁 Project Structure

```
case-harmony/
├── backend/
│   ├── app.py                          # Main Flask application
│   ├── database.py                     # MongoDB connection
│   ├── .env                            # Environment variables (Gmail SMTP)
│   ├── requirements.txt                # Python dependencies
│   ├── models/
│   │   ├── user.py                     # User model & authentication
│   │   ├── case.py                     # Case model
│   │   ├── document.py                 # Document model (with summary, rhetorical_roles)
│   │   └── audit_log.py                # Audit logging
│   ├── services/
│   │   ├── ocr_service.py              # Tesseract OCR wrapper
│   │   ├── ner_service.py              # Legal NER extraction
│   │   ├── rhetorical_service.py       # Rhetorical role classifier
│   │   ├── summary_service.py          # Summary generation wrapper
│   │   ├── email_service.py            # Email notifications
│   │   └── summary/
│   │       ├── legal_summ.py           # Legal summarization model
│   │       └── nyay_segmentation_model_merged.pth  # PyTorch model
│   └── uploads/                        # Uploaded PDF storage
│
├── src/
│   ├── App.tsx                         # Main React app
│   ├── pages/
│   │   ├── Login.tsx                   # Login page
│   │   ├── Dashboard.tsx               # Dashboard
│   │   ├── Upload.tsx                  # Document upload
│   │   ├── Analysis.tsx                # AI Analysis page (Summary, Rhetorical, NER)
│   │   ├── Cases.tsx                   # Case list
│   │   ├── Approvals.tsx               # User approval management
│   │   └── UserManagement.tsx          # User management (admin)
│   ├── components/
│   │   └── layout/
│   │       └── AppSidebar.tsx          # Sidebar navigation
│   └── index.css                       # Global styles
│
├── package.json                        # Frontend dependencies
├── vite.config.ts                      # Vite configuration
├── tsconfig.json                       # TypeScript configuration
└── README.md                           # This file
```

---

## 🚀 Installation & Setup

### **Prerequisites**
- Python 3.13+
- Node.js 18+
- MongoDB (local or Atlas)
- Tesseract OCR installed
- Poppler (for PDF processing)

### **Backend Setup**

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Download spaCy model:**
   ```bash
   python -m spacy download en_core_web_sm
   ```

4. **Configure environment variables:**
   Create `.env` file:
   ```env
   SMTP_SERVER=smtp.gmail.com
   SMTP_PORT=587
   SMTP_USERNAME=your-email@gmail.com
   SMTP_PASSWORD=your-app-password
   SMTP_FROM_EMAIL=your-email@gmail.com
   ```

5. **Update OCR paths in `services/ocr_service.py`:**
   ```python
   poppler_path = r'C:\path\to\poppler\bin'
   ```

6. **Run backend server:**
   ```bash
   python app.py
   ```
   Server runs on: `http://127.0.0.1:5000`

### **Frontend Setup**

1. **Navigate to project root:**
   ```bash
   cd case-harmony
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Run development server:**
   ```bash
   npm run dev
   ```
   Frontend runs on: `http://localhost:8080`

---

## 📊 Database Schema

### **Users Collection**
```javascript
{
  _id: ObjectId,
  username: String,
  email: String,
  password: String (bcrypt hashed),
  role: String (judge | admin | super_owner),
  status: String (pending | approved | rejected | active),
  rejection_reason: String (optional),
  deleted: Boolean,
  created_at: Date,
  last_login: Date
}
```

### **Cases Collection**
```javascript
{
  _id: ObjectId,
  case_id: String (unique),
  case_name: String,
  court: String,
  petitioner: String,
  respondent: String,
  filing_date: String,
  status: String,
  created_by: ObjectId (user),
  deleted: Boolean,
  created_at: Date,
  updated_at: Date
}
```

### **Documents Collection**
```javascript
{
  _id: ObjectId,
  case_id: String,
  filename: String,
  original_filename: String,
  file_path: String,
  file_type: String,
  file_size: Number,
  uploaded_by: ObjectId (user),
  
  // OCR Results
  ocr_status: String (pending | completed | failed),
  ocr_result: {
    text: String,
    confidence: Number,
    metadata: Object
  },
  
  // Rhetorical Classification
  rhetorical_status: String (pending | completed | failed),
  rhetorical_roles: [[sentence, role], ...],
  
  // Summary
  summary_status: String (pending | completed | failed),
  summary: String,
  
  // NER Results
  ner_status: String (pending | completed | failed),
  ner_entities: {
    petitioners: [String],
    respondents: [String],
    judges: [String],
    lawyers: [String],
    provisions: [String],
    statutes: [String],
    precedents: [String],
    case_numbers: [String],
    dates: [String],
    courts: [String],
    witnesses: [String],
    gpe: [String],
    org: [String],
    other_person: [String]
  },
  
  deleted: Boolean,
  uploaded_at: Date,
  processed_at: Date
}
```

---

## 🔑 API Endpoints

### **Authentication**
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `GET /api/auth/verify` - Verify JWT token

### **User Management**
- `GET /api/admin/pending-users` - Get pending approvals
- `POST /api/admin/approve-user/:user_id` - Approve user
- `POST /api/admin/reject-user/:user_id` - Reject user
- `GET /api/stats/users` - Get user statistics

### **Cases**
- `GET /api/cases` - Get all cases (global visibility)
- `GET /api/cases/:case_id` - Get case with analysis data
- `GET /api/cases/search?q=query` - Search cases (autocomplete)

### **Documents**
- `POST /api/documents/upload` - Upload PDF document
- `GET /api/documents?page=1&limit=50` - Get all documents (paginated)
- `GET /api/documents/:document_id` - Get document details
- `GET /api/documents/search?q=query` - Search documents
- `DELETE /api/documents/:document_id` - Soft delete document
- `GET /api/documents/:document_id/download` - Download PDF

---

## 🎨 UI Features

### **Color-Coded Rhetorical Roles**
- **FACTS:** Yellow badge (`bg-yellow-100`)
- **ARGUMENT:** Orange badge (`bg-orange-100`)
- **ANALYSIS:** Blue badge (`bg-blue-100`)
- **STATUTE:** Green badge (`bg-green-100`)
- **JUDGEMENT:** Pink badge (`bg-pink-100`)

### **Responsive Design**
- Mobile-friendly sidebar
- Grid layouts for entity cards
- Smooth animations and transitions

---

## ⚠️ Known Issues & Limitations

### **1. CRITICAL: Flask Auto-Reload Crash on Windows (Primary Issue)**

#### **Problem Description:**
When running `python app.py` in debug mode on Windows, the Flask development server crashes repeatedly during AI model loading with the following error:

```
OSError: [WinError 10038] An operation was attempted on something that is not a socket
Exception in thread Thread-2 (serve_forever)
```

#### **Root Cause:**
- **TensorFlow/PyTorch Model Loading:** When heavy ML models (rhetorical classifier, summary generator) are loaded, they trigger file system changes
- **Werkzeug File Watcher:** Flask's auto-reload feature (watchdog) detects these changes and attempts to restart the server
- **Windows Socket Issue:** During restart, the socket handling fails on Windows, causing the crash
- **Incomplete Processing:** Documents uploaded during this time get OCR completed but rhetorical/summary/NER processing fails

#### **Impact:**
- ❌ New document uploads don't complete full AI pipeline
- ❌ Only OCR completes, rhetorical roles and summary remain empty
- ❌ Server becomes unstable and restarts every 30-60 seconds
- ✅ Existing processed data (like case bgr432) remains accessible

#### **Workarounds:**

**Option 1: Production Mode (Recommended)**
```bash
# Disable debug mode and auto-reload
python -c "from app import app; app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)"
```
- ✅ Stable server
- ✅ Models load successfully
- ❌ No auto-reload on code changes
- ❌ Less verbose logging

**Option 2: Disable Heavy Services**
Comment out rhetorical/summary services in `app.py` (lines 478-560):
```python
# Simplified pipeline: OCR → NER only
# Skip rhetorical classification and summary generation
```
- ✅ Fast processing
- ✅ Stable server
- ❌ No rhetorical roles
- ❌ No summary

**Option 3: Use Linux/Mac**
- ✅ No socket issues
- ✅ Auto-reload works fine
- ❌ Requires different OS

#### **Permanent Solution (Future):**
- Implement background task queue (Celery + Redis)
- Separate worker processes for AI models
- API-based model serving (FastAPI microservice)

---

### **2. Model Loading Time**

#### **Problem:**
- **First Upload:** 2-3 minutes (models loading from disk)
- **Subsequent Uploads:** 30-60 seconds
- **No Progress Indicator:** User doesn't know processing is happening

#### **Why:**
- PyTorch model (`nyay_segmentation_model_merged.pth`): ~500MB
- TensorFlow dependencies: Heavy initialization
- spaCy model (`en_core_web_sm`): 12MB but slow first load

#### **Solution:**
- Add loading spinner on frontend
- Implement WebSocket for real-time progress updates
- Pre-load models on server startup (warm-up)

---

### **3. NER Model Unavailability**

#### **Problem:**
```
ERROR: Invalid wheel filename (invalid version): 'en_legal_ner_trf-any-py3-none-any'
[ERROR] Error loading Legal NER model: [E050] Can't find model 'en_legal_ner_trf'
Falling back to rule-based extraction only
```

#### **Impact:**
- ✅ Rule-based NER still works
- ❌ Lower accuracy for complex entities
- ❌ May miss some legal terms

#### **Workaround:**
Currently using rule-based extraction with regex patterns:
- Courts: Pattern matching "SUPREME COURT", "HIGH COURT"
- Dates: Date format detection
- Statutes: "Act, 1985" pattern matching
- Locations: spaCy's GPE entity recognition

#### **Future Fix:**
- Train custom legal NER model
- Use transformer-based model (BERT for legal domain)
- Integrate with LegalBERT or InLegalBERT

---

### **4. Frontend Aggregation Workaround**

#### **Problem:**
Backend API route `/api/cases/:case_id` was not properly aggregating `summaries` and `rhetorical_roles` from documents due to ObjectId serialization issues.

#### **Solution Implemented:**
Moved aggregation logic to frontend (`Analysis.tsx` lines 85-115):
```typescript
// Frontend aggregates from documents array
const allSummaries = [];
const allRhetoricalRoles = [];
data.documents.forEach(doc => {
  if (doc.summary) allSummaries.push({...});
  if (doc.rhetorical_roles) allRhetoricalRoles.push(...);
});
```

#### **Why This Works:**
- ✅ No ObjectId serialization issues
- ✅ More flexible data handling
- ✅ Can handle missing fields gracefully
- ❌ Slightly more frontend processing

---

### **5. Server Restart During Upload**

#### **Symptoms:**
- Upload button clicked
- File uploaded successfully
- OCR starts
- Server restarts mid-processing
- Rhetorical/Summary/NER never complete

#### **Check Terminal Logs:**
```
Step 1: Running OCR... ✅
Step 2: Rhetorical Role Classification...
  Split into 17 sentences
Initializing Rhetorical Role Service on cpu...
* Detected change in 'tensorflow/...' reloading ❌
SERVER RESTART ❌
```

#### **Solution:**
Use production mode (see Workaround Option 1 above)

---

### **6. Processing Appears Stuck**

#### **Problem:**
No logs appear in terminal after upload, frontend shows "Completed" but no analysis data.

#### **Possible Causes:**
1. **Silent Failure:** Exception caught but not logged
2. **Background Processing:** Processing happening but no output
3. **Wrong Terminal:** Checking old terminal instead of active one

#### **Debug Steps:**
1. Check browser console (F12) for errors
2. Verify backend terminal is the active one (check process ID)
3. Look for DEBUG messages (if added)
4. Check MongoDB directly:
   ```python
   from database import db
   doc = db.documents.find_one({'case_id': 'YOUR_CASE_ID'})
   print(doc.get('summary'))
   print(doc.get('rhetorical_roles'))
   ```

---

## 🔮 Future Enhancements

### **1. PDF Highlighting Feature (Priority #1)**

#### **Overview:**
Automatically highlight rhetorical roles in the original PDF document with color-coded annotations, allowing users to download the annotated version.

#### **User Story:**
> "As a judge, I want to see the rhetorical roles (FACTS, ARGUMENT, STATUTE, JUDGEMENT) highlighted directly in the PDF document, so I can quickly identify different sections without reading the entire document."

#### **Technical Implementation:**

**Backend (`highlight_pdf.py`):**
```python
from PyPDF2 import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.colors import Color
import io

def highlight_pdf(input_pdf_path, rhetorical_roles, output_pdf_path):
    """
    Highlights text in PDF based on rhetorical role classification
    
    Args:
        input_pdf_path: Path to original PDF
        rhetorical_roles: List of [sentence, role] pairs
        output_pdf_path: Path to save highlighted PDF
    
    Returns:
        output_pdf_path on success
    """
    
    # Color mapping
    role_colors = {
        'FACTS': Color(1, 1, 0, alpha=0.3),        # Yellow
        'ARGUMENT': Color(1, 0.5, 0, alpha=0.3),   # Orange
        'ANALYSIS': Color(0, 0.5, 1, alpha=0.3),   # Blue
        'STATUTE': Color(0, 1, 0, alpha=0.3),      # Green
        'JUDGEMENT': Color(1, 0, 1, alpha=0.3)     # Pink
    }
    
    # Read original PDF
    reader = PdfReader(input_pdf_path)
    writer = PdfWriter()
    
    for page_num, page in enumerate(reader.pages):
        # Extract text with coordinates
        text_instances = page.extract_text_with_coords()
        
        # Create overlay with highlights
        packet = io.BytesIO()
        can = canvas.Canvas(packet, pagesize=page.mediabox)
        
        # Match sentences to coordinates and draw highlights
        for sentence, role in rhetorical_roles:
            color = role_colors.get(role, Color(0.8, 0.8, 0.8, alpha=0.2))
            # Find sentence coordinates in page
            coords = find_text_coords(text_instances, sentence)
            if coords:
                can.setFillColor(color)
                can.rect(coords['x'], coords['y'], 
                        coords['width'], coords['height'], 
                        fill=1, stroke=0)
        
        can.save()
        
        # Merge overlay with original page
        packet.seek(0)
        overlay = PdfReader(packet)
        page.merge_page(overlay.pages[0])
        writer.add_page(page)
    
    # Save highlighted PDF
    with open(output_pdf_path, 'wb') as output_file:
        writer.write(output_file)
    
    return output_pdf_path
```

**Integration in `app.py`:**
```python
# After NER completion in process_document()
if rhetorical_roles:
    try:
        highlighted_pdf_path = f"uploads/highlighted_{document_id}.pdf"
        highlight_pdf(file_path, rhetorical_roles, highlighted_pdf_path)
        
        Document.update_one(
            {'_id': ObjectId(document_id)},
            {'$set': {
                'highlighted_pdf_path': highlighted_pdf_path,
                'highlighted_status': 'completed'
            }}
        )
        print(f"✅ PDF highlighting completed: {highlighted_pdf_path}")
    except Exception as e:
        print(f"❌ PDF highlighting failed: {e}")
```

**New API Endpoint:**
```python
@app.route('/api/documents/<document_id>/download_highlighted', methods=['GET'])
@token_required
def download_highlighted_pdf(document_id):
    """Download highlighted PDF with rhetorical role annotations"""
    try:
        doc = Document.find_by_id(document_id)
        if not doc or not doc.get('highlighted_pdf_path'):
            return jsonify({"error": "Highlighted PDF not found"}), 404
        
        return send_file(
            doc['highlighted_pdf_path'],
            as_attachment=True,
            download_name=f"highlighted_{doc['original_filename']}"
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500
```

**Frontend (`Analysis.tsx`):**
```typescript
// Add download button in Summary section
<div className="flex justify-between items-center mb-4">
  <h2 className="font-serif text-3xl font-bold">Document Summary</h2>
  <Button 
    onClick={() => downloadHighlightedPDF(caseNerData.documents[0]._id)}
    className="flex items-center gap-2"
  >
    <Download className="w-4 h-4" />
    Download Highlighted PDF
  </Button>
</div>

// Download function
const downloadHighlightedPDF = async (documentId: string) => {
  try {
    const token = localStorage.getItem('token');
    const response = await fetch(`/api/documents/${documentId}/download_highlighted`, {
      headers: { 'Authorization': `Bearer ${token}` }
    });
    
    if (!response.ok) {
      alert('Highlighted PDF not available');
      return;
    }
    
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `highlighted_${documentId}.pdf`;
    a.click();
    window.URL.revokeObjectURL(url);
  } catch (error) {
    console.error('Download failed:', error);
  }
};
```

#### **UI Mockup:**
```
┌─────────────────────────────────────────────────────────┐
│ Document Summary                    [📥 Download PDF]   │
├─────────────────────────────────────────────────────────┤
│                                                         │
│ Narayan_Das_vs_State_Of_Chhattisgarh.PDF              │
│                                                         │
│ === FACTS ===                                          │
│ - Narayan Das vs State Of Chhattisgarh...             │
│ ...                                                     │
└─────────────────────────────────────────────────────────┘
```

#### **Benefits:**
- ✅ Visual identification of document sections
- ✅ Faster case review for judges
- ✅ Printable annotated documents
- ✅ Shareable analysis with colleagues
- ✅ Preserves original PDF structure

#### **Challenges:**
- ⚠️ Text coordinate extraction can be complex
- ⚠️ Scanned PDFs (image-based) won't have coordinates
- ⚠️ Multi-column layouts need special handling
- ⚠️ Large PDFs may take time to process

#### **Alternative Approach (Simpler):**
If coordinate extraction is too complex, generate a **new annotated PDF** with:
1. Original text from OCR
2. Color-coded backgrounds for each sentence
3. Proper formatting and page breaks
4. Using ReportLab to create from scratch

---

### **2. Advanced Search**
   - Full-text search across OCR content
   - Filter by date, court, status
   - Elasticsearch integration

### **3. Analytics Dashboard**
   - Case statistics
   - Processing metrics
   - User activity tracking

### **4. Batch Processing**
   - Upload multiple PDFs
   - Queue-based processing
   - Progress tracking

### **5. Export Features**
   - Export analysis to Word/PDF
   - Generate case reports
   - Timeline visualization

---

## 👥 User Roles & Permissions

| Feature | Judge | Admin | Super Owner |
|---------|-------|-------|-------------|
| View Cases | ✅ | ✅ | ✅ |
| Upload Documents | ✅ | ✅ | ✅ |
| Delete Documents | ❌ | ✅ | ✅ |
| View AI Analysis | ✅ | ✅ | ✅ |
| Approve Users | ❌ | ✅ | ✅ |
| Manage Users | ❌ | ❌ | ✅ |
| Auto-Approved | ❌ | ❌ | ✅ |

---

## 📝 Development Notes

### **Session Management**
- JWT tokens stored in `localStorage`
- Token expiry: 24 hours
- Auto-logout on token expiration

### **Soft Deletion**
- All deletions are soft (flag-based)
- Data preserved for recovery
- Excluded from search/display via `deleted: {'$ne': True}` filter

### **Error Handling**
- Try-catch blocks in AI pipeline
- Graceful degradation (if summary fails, NER runs on OCR text)
- Detailed logging for debugging

### **Frontend Aggregation**
- Backend aggregation had issues with ObjectId serialization
- Frontend now aggregates summaries/rhetorical roles from documents array
- More reliable and flexible

---

## 🐛 Troubleshooting

### **Backend won't start**
- Check MongoDB connection
- Verify Python dependencies installed
- Check port 5000 availability

### **OCR fails**
- Verify Tesseract installation: `tesseract --version`
- Check Poppler path in `ocr_service.py`
- Ensure PDF is not corrupted

### **Models not loading**
- Check PyTorch model file exists: `nyay_segmentation_model_merged.pth`
- Verify spaCy model: `python -m spacy validate`
- Check disk space (models are large)

### **Email not sending**
- Verify Gmail app password (not regular password)
- Check SMTP settings in `.env`
- Enable "Less secure app access" if needed

---

## 📄 License

This project is developed for educational and research purposes.

---

## 👨‍💻 Developer

**Vishal Patel**  
Super Owner - NyaayDheesAI

---

## 📞 Support

For issues or questions, please check the troubleshooting section or contact the development team.

---

**Last Updated:** December 27, 2025
