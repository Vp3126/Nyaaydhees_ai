from flask import Flask, request, jsonify
from flask_cors import CORS
from models.user import User
from models.document import Document
from models.case import Case
from middleware.auth import token_required, admin_required, judge_or_admin_required
from services.ocr_service import get_ocr_service
from services.summary_service import get_summary_service
from services.rhetorical_service import get_rhetorical_service
from bson import ObjectId
from werkzeug.utils import secure_filename
import json
import os
import threading
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Helper to serialize MongoDB ObjectId
class JSONEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, ObjectId):
            return str(o)
        return json.JSONEncoder.default(self, o)

app.json_encoder = JSONEncoder

# ============ AUTHENTICATION ROUTES ============

@app.route('/api/auth/signup', methods=['POST'])
def signup():
    """Register new user (Admin, Judge, or Clerk)"""
    try:
        data = request.json
        
        # Check if this is being called by an authenticated user
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        created_by_id = None
        created_by_role = None
        
        if token:
            payload = User.verify_token(token)
            if payload:
                created_by_id = payload.get('user_id')
                created_by_role = payload.get('role')
        
        # Validation
        required_fields = ['name', 'email', 'mobile', 'password', 'role']
        for field in required_fields:
            if not data.get(field):
                return jsonify({"error": f"{field} is required"}), 400
        
        # Check if email already exists
        existing_user = User.find_by_email(data['email'])
        if existing_user:
            # Allow re-registration if user was rejected OR deleted
            if existing_user.get('status') == 'rejected' or existing_user.get('deleted') == True:
                # Update existing rejected/deleted user with new data
                from bson import ObjectId
                from database import users_collection
                
                update_data = {
                    "name": data.get("name"),
                    "mobile": data.get("mobile"),
                    "password": User.hash_password(data.get("password")),
                    "role": data.get("role"),
                    "status": "pending",  # Reset to pending
                    "created_at": datetime.utcnow(),  # Update timestamp
                    "created_by": created_by_id,
                    "approved_at": None,
                    "approved_by": None,
                    "rejection_reason": None,  # Clear rejection reason
                    "rejected_at": None,
                    "rejected_by": None,
                    "is_active": True,
                    "deleted": False,  # Clear deleted flag
                    "deleted_at": None  # Clear deleted timestamp
                }
                
                # Add role-specific fields
                if data.get("role") in ["judge", "admin"]:
                    update_data.update({
                        "court_level": data.get("court_level"),
                        "court_name": data.get("court_name"),
                        "designation": data.get("designation"),
                        "judge_code": data.get("judge_code")
                    })
                elif data.get("role") == "clerk":
                    update_data.update({
                        "court_level": data.get("court_level"),
                        "court_name": data.get("court_name"),
                        "department": data.get("department"),
                        "employee_id": data.get("employee_id")
                    })
                
                users_collection.update_one(
                    {"_id": ObjectId(existing_user['_id'])},
                    {"$set": update_data}
                )
                
                user_id = str(existing_user['_id'])
                
                # Check if auto-approved
                is_auto_approved = created_by_role in ['admin', 'super_owner']
                
                if is_auto_approved:
                    # Auto-approve the re-registration
                    User.approve_user(user_id, created_by_id)
                    return jsonify({
                        "message": "Re-registration successful! Your account has been approved.",
                        "user_id": user_id,
                        "status": "approved"
                    }), 201
                else:
                    return jsonify({
                        "message": "Re-registration successful! Your account is pending approval.",
                        "user_id": user_id,
                        "status": "pending"
                    }), 201
            else:
                # User exists and is active (approved or pending)
                return jsonify({"error": "Email already registered"}), 400
        
        # Role validation
        if data['role'] not in ['admin', 'judge', 'clerk']:
            return jsonify({"error": "Invalid role. Must be 'admin', 'judge', or 'clerk'"}), 400
        
        # Role-specific validation
        if data['role'] in ['judge', 'admin']:
            required = ['court_level', 'court_name', 'designation']
            for field in required:
                if not data.get(field):
                    return jsonify({"error": f"{field} is required for {data['role']}s"}), 400
        
        elif data['role'] == 'clerk':
            clerk_fields = ['court_level', 'court_name', 'department']
            for field in clerk_fields:
                if not data.get(field):
                    return jsonify({"error": f"{field} is required for clerks"}), 400
        
        # Create user with creator info
        user_id = User.create_user(data, created_by_id, created_by_role)
        
        # Check if auto-approved
        is_auto_approved = created_by_role in ['admin', 'super_owner']
        
        if is_auto_approved:
            return jsonify({
                "message": "User created and approved successfully!",
                "user_id": user_id,
                "status": "approved"
            }), 201
        else:
            return jsonify({
                "message": "Registration successful! Your account is pending approval.",
                "user_id": user_id,
                "status": "pending"
            }), 201
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/auth/login', methods=['POST'])
def login():
    """Login user and return JWT token"""
    try:
        data = request.json
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return jsonify({"error": "Email and password are required"}), 400
        
        # Find user
        user = User.find_by_email(email)
        if not user:
            return jsonify({"error": "Invalid credentials"}), 401
        
        # Verify password
        if not User.verify_password(password, user['password']):
            return jsonify({"error": "Invalid credentials"}), 401
        
        # Check if user is approved
        if user['status'] != 'approved':
            return jsonify({"error": f"Account is {user['status']}. Please wait for approval."}), 403
        
        # Check if user is active
        if not user.get('is_active', True):
            return jsonify({"error": "Account has been deactivated. Please contact administrator."}), 403
        
        # Update last login
        User.update_last_login(str(user['_id']))
        
        # Generate token
        token = User.generate_token(user)
        
        # Remove password from response
        user.pop('password', None)
        user['_id'] = str(user['_id'])
        
        return jsonify({
            "message": "Login successful",
            "token": token,
            "user": user
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/auth/me', methods=['GET'])
@token_required
def get_current_user():
    """Get current logged-in user info"""
    try:
        user = User.find_by_id(request.user['user_id'])
        if not user:
            return jsonify({"error": "User not found"}), 404
        
        user.pop('password', None)
        user['_id'] = str(user['_id'])
        
        return jsonify(user), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============ ADMIN ROUTES ============

@app.route('/api/admin/pending-users', methods=['GET'])
@admin_required
def get_pending_users():
    """Get pending user registrations filtered by role"""
    try:
        user_role = request.user['role']
        user_id = request.user['user_id']
        
        users = User.get_pending_users(user_role, user_id)
        
        # Remove passwords and convert ObjectId
        for user in users:
            user.pop('password', None)
            user['_id'] = str(user['_id'])
        
        return jsonify(users), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/admin/approve-user/<user_id>', methods=['PUT'])
@admin_required
def approve_user(user_id):
    """Approve pending user and send email notification"""
    try:
        # Get user details before approval
        user = User.find_by_id(user_id)
        if not user:
            return jsonify({"error": "User not found"}), 404
        
        # Approve user
        success = User.approve_user(user_id, request.user['user_id'])
        
        if success:
            # Send approval email
            try:
                from services.email_service import get_email_service
                email_service = get_email_service()
                
                # Get approver name
                approver = User.find_by_id(request.user['user_id'])
                approver_name = approver.get('name', 'Administrator') if approver else 'Administrator'
                
                email_service.send_approval_email(user, approver_name)
            except Exception as email_error:
                print(f"Email sending failed: {email_error}")
                # Don't fail the approval if email fails
            
            return jsonify({"message": "User approved successfully"}), 200
        else:
            return jsonify({"error": "User not found or already processed"}), 404
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/admin/reject-user/<user_id>', methods=['PUT'])
@admin_required
def reject_user(user_id):
    """Reject pending user with reason and send email notification"""
    try:
        data = request.json
        reason = data.get('reason', 'No reason provided')
        
        if not reason or len(reason.strip()) == 0:
            return jsonify({"error": "Rejection reason is required"}), 400
        
        # Get user details before rejection
        user = User.find_by_id(user_id)
        if not user:
            return jsonify({"error": "User not found"}), 404
        
        # Reject user with reason
        success = User.reject_user(user_id, request.user['user_id'], reason)
        
        if success:
            # Send rejection email
            try:
                from services.email_service import get_email_service
                email_service = get_email_service()
                
                # Get rejector name
                rejector = User.find_by_id(request.user['user_id'])
                rejector_name = rejector.get('name', 'Administrator') if rejector else 'Administrator'
                
                email_service.send_rejection_email(user, rejector_name, reason)
            except Exception as email_error:
                print(f"Email sending failed: {email_error}")
                # Don't fail the rejection if email fails
            
            return jsonify({"message": "User rejected successfully"}), 200
        else:
            return jsonify({"error": "User not found"}), 404
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============ DATA ROUTES ============

@app.route('/api/stats/users', methods=['GET'])
@token_required
def get_user_stats():
    """Get user statistics based on role"""
    try:
        user_role = request.user['role']
        user_id = request.user['user_id']
        
        stats = User.get_user_stats(user_role, user_id)
        return jsonify(stats), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/stats', methods=['GET'])
@token_required
def get_stats():
    """Get dashboard stats from MongoDB"""
    # TODO: Calculate real stats from MongoDB
    return jsonify({
        "totalCases": 0,
        "pendingReview": 0,
        "processed": 0,
        "completed": 0,
        "avgProcessingTime": 0,
        "urgent": 0,
        "processingDocuments": 0,
        "completedToday": 0,
        "urgentCases": 0
    })


@app.route('/api/cases', methods=['GET'])
@token_required
def get_cases():
    """Get all cases from MongoDB"""
    # TODO: Fetch real cases from MongoDB
    return jsonify([])




@app.route('/api/upload', methods=['POST'])
@token_required
def upload_document():
    """Upload document endpoint"""
    # TODO: Implement real file upload
    return jsonify({"message": "Document uploaded successfully"}), 200


# ============ OCR DOCUMENT ROUTES ============

# Get absolute path to uploads folder
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'tiff', 'bmp'}

# Ensure upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/api/documents/upload', methods=['POST'])
@token_required
def upload_ocr_document():
    """Upload document for OCR processing"""
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
        
        file = request.files['file']
        case_id = request.form.get('case_id')
        
        # Validate case_id
        if not case_id:
            return jsonify({"error": "Case ID is required"}), 400
        
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        if not allowed_file(file.filename):
            return jsonify({"error": "Invalid file type. Allowed: PDF, PNG, JPG, JPEG, TIFF, BMP"}), 400
        
        # Secure filename
        filename = secure_filename(file.filename)
        
        # Create unique filename
        import uuid
        unique_filename = f"{uuid.uuid4()}_{filename}"
        filepath = os.path.join(UPLOAD_FOLDER, unique_filename)
        
        # Save file
        file.save(filepath)
        
        # Get file info
        file_size = os.path.getsize(filepath)
        file_type = filename.rsplit('.', 1)[1].lower()
        
        # Generate session ID based on date (YYYYMMDD format)
        from datetime import datetime
        session_id = datetime.utcnow().strftime('%Y%m%d')
        
        # Create document record with case_id and session_id
        doc = Document.create({
            'filename': unique_filename,
            'original_filename': filename,
            'file_path': filepath,
            'file_type': file_type,
            'uploaded_by': request.user['user_id'],
            'file_size': file_size,
            'case_id': case_id,
            'session_id': session_id,  # Date-based session ID
            'ocr_status': 'pending'
        })
        
        # Create/Update case IMMEDIATELY (before OCR)
        # This ensures case appears in Cases page right away
        Case.create_or_update({
            'case_id': case_id,
            'case_name': f"Case {case_id}",
            'created_by': request.user['user_id']
        })
        Case.increment_document_count(case_id)
        print(f"✅ Case {case_id} created/updated immediately")
        
        # Start OCR + NER processing in background
        # Capture variables before thread (request context not available in thread)
        user_id = request.user['user_id']
        case_id_captured = case_id
        doc_id = doc['_id']
        file_path_captured = filepath
        
        def process_document():
            try:
                print(f"\n=== Starting document processing for {doc_id} ===")
                
                # Run OCR
                print("Step 1: Running OCR...")
                ocr_service = get_ocr_service()
                ocr_result = ocr_service.process_document(file_path_captured, doc_id)
                print(f"OCR completed: {len(ocr_result.get('text', ''))} characters extracted")
                
                # Case already created above, no need to create again
                
                # NEW PIPELINE with Error Handling: Rhetorical → Summary → NER
                if ocr_result and ocr_result.get('text'):
                    ocr_text = ocr_result['text']
                    summary_text = None
                    labeled_sentences = []
                    
                    try:
                        # Step 2: Rhetorical Role Classification (OPTIONAL)
                        print("Step 2: Rhetorical Role Classification...")
                        
                        try:
                            import re
                            sentences = re.split(r'(?<=[.!?])\s+', ocr_text)
                            sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
                            print(f"  Split into {len(sentences)} sentences")
                            
                            rhetorical_service = get_rhetorical_service()
                            labeled_sentences = rhetorical_service.classify_sentences(sentences)
                            print(f"  ✅ Classified {len(labeled_sentences)} sentences")
                            
                            # Store rhetorical roles
                            from database import db
                            db['documents'].update_one(
                                {'_id': ObjectId(doc_id)},
                                {'$set': {
                                    'rhetorical_roles': labeled_sentences,
                                    'rhetorical_status': 'completed'
                                }}
                            )
                        except Exception as rhet_error:
                            print(f"  ⚠️ Rhetorical classification failed: {rhet_error}")
                            print("  Continuing without rhetorical roles...")
                        
                        # Step 3: Generate Summary (OPTIONAL)
                        print("Step 3: Generating Summary...")
                        
                        try:
                            if labeled_sentences:
                                summary_service = get_summary_service()
                                summary_text = summary_service.generate_summary(labeled_sentences)
                                print(f"  ✅ Summary generated: {len(summary_text)} characters")
                                
                                # Store summary
                                db['documents'].update_one(
                                    {'_id': ObjectId(doc_id)},
                                    {'$set': {
                                        'summary': summary_text,
                                        'summary_status': 'completed'
                                    }}
                                )
                            else:
                                print("  ⚠️ No labeled sentences, skipping summary")
                        except Exception as summ_error:
                            print(f"  ⚠️ Summary generation failed: {summ_error}")
                            print("  Continuing without summary...")
                        
                        # Step 4: Run NER (REQUIRED)
                        print("Step 4: Running NER...")
                        
                        try:
                            from services.ner_service import get_ner_service
                            ner_service = get_ner_service()
                            
                            # Use summary if available, otherwise use OCR text
                            ner_text = summary_text if summary_text else ocr_text
                            ner_source = "summary" if summary_text else "OCR text"
                            
                            print(f"  Extracting entities from {ner_source}...")
                            ner_service.extract_entities(
                                ner_text,
                                doc_id,
                                case_id_captured,
                                user_id
                            )
                            print(f"  ✅ NER completed on {ner_source}")
                        except Exception as ner_error:
                            print(f"  ❌ NER failed: {ner_error}")
                            import traceback
                            traceback.print_exc()
                        
                        print("\n✅ Document processing complete!")
                        print(f"   - OCR: {len(ocr_text)} chars")
                        if labeled_sentences:
                            print(f"   - Rhetorical: {len(labeled_sentences)} sentences")
                        if summary_text:
                            print(f"   - Summary: {len(summary_text)} chars")
                        print(f"   - NER: Extracted from {ner_source if 'ner_source' in locals() else 'N/A'}")
                        
                    except Exception as pipeline_error:
                        print(f"\n!!! PIPELINE ERROR !!!")
                        print(f"Error: {pipeline_error}")
                        import traceback
                        traceback.print_exc()
                        print("OCR text is still saved, continuing...")
                else:
                    print("No OCR text to process")
                    
                print("=== Document processing complete ===\n")
                    
            except Exception as e:
                print(f"\n!!! DOCUMENT PROCESSING FAILED !!!")
                print(f"Error: {e}")
                import traceback
                traceback.print_exc()
        
        thread = threading.Thread(target=process_document)
        thread.daemon = True
        thread.start()
        
        return jsonify({
            "message": "Document uploaded successfully",
            "document_id": str(doc['_id']),
            "filename": filename,
            "case_id": case_id,
            "status": "processing"
        }), 201
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/documents', methods=['GET'])
@token_required
def get_documents():
    """
    Get all documents (GLOBAL VISIBILITY)
    All authenticated users see the same documents
    No role-based filtering applied
    """
    try:
        # Get query parameters
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 20))
        case_id = request.args.get('case_id')  # Optional filter
        sort_by = request.args.get('sort', 'uploaded_at')
        
        # Get ALL documents (no user filtering)
        result = Document.find_all(
            page=page,
            limit=limit,
            case_id=case_id,
            sort_by=sort_by
        )
        
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/documents/search', methods=['GET'])
@token_required
def search_cases_autocomplete():
    """
    Search documents by case_id for autocomplete
    Returns grouped results by case_id (excluding deleted)
    """
    try:
        query = request.args.get('q', '')
        
        if len(query) < 2:
            return jsonify([]), 200
        
        from database import db
        
        # Search for non-deleted documents matching case_id
        docs = list(db['documents'].find({
            'case_id': {'$regex': query, '$options': 'i'},
            'deleted': {'$ne': True}
        }).limit(50))
        
        # Group by case_id
        grouped = {}
        for doc in docs:
            case_id = doc.get('case_id', 'unknown')
            if case_id not in grouped:
                grouped[case_id] = {
                    'case_id': case_id,
                    'session_id': doc.get('session_id', 'unknown'),
                    'files': [],
                    'file_count': 0
                }
            
            grouped[case_id]['files'].append({
                'filename': doc.get('original_filename', 'Unknown'),
                'document_id': str(doc['_id'])
            })
            grouped[case_id]['file_count'] += 1
        
        # Convert to list
        results = list(grouped.values())
        
        return jsonify(results), 200
        
    except Exception as e:
        print(f"Search error: {e}")
        return jsonify([]), 200


@app.route('/api/documents/<document_id>', methods=['GET'])
@token_required
def get_document(document_id):
    """
    Get specific document with OCR results (GLOBAL VISIBILITY)
    All authenticated users can view any document
    """
    try:
        from models.audit_log import AuditLog
        
        doc = Document.find_by_id(document_id)
        
        if not doc:
            return jsonify({"error": "Document not found"}), 404
        
        # REMOVED: Ownership check (global visibility)
        # All authenticated users can view any document
        
        # Log document view event
        AuditLog.log_event(
            event_type='document_view',
            user_id=request.user['user_id'],
            user_role=request.user['role'],
            document_id=document_id,
            case_id=doc.get('case_id'),
            details={
                'filename': doc.get('filename'),
                'file_type': doc.get('file_type')
            }
        )
        
        # Convert ObjectId to string
        doc['_id'] = str(doc['_id'])
        doc['uploaded_by'] = str(doc['uploaded_by'])
        
        return jsonify(doc), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/documents/<document_id>', methods=['DELETE'])
@token_required
def delete_document(document_id):
    """
    Delete a document (Admin/Super Owner only)
    No ownership check - admins can delete any document
    """
    try:
        # Check if user is admin or super_owner
        if request.user['role'] not in ['admin', 'super_owner']:
            return jsonify({"error": "Only admins can delete documents"}), 403
        
        print(f"🗑️ Delete request for document: {document_id}")
        print(f"👤 User: {request.user.get('user_id')} (Role: {request.user['role']})")
        
        doc = Document.find_by_id(document_id)
        
        if not doc:
            print(f"❌ Document not found: {document_id}")
            return jsonify({"error": "Document not found"}), 404
        
        print(f"📄 Document found: {doc.get('filename')}")
        
        # REMOVED: Ownership check (admins can delete any document)
        
        # Soft delete - mark as deleted instead of removing
        from bson import ObjectId
        result = Document.collection.update_one(
            {'_id': ObjectId(document_id)},
            {'$set': {'deleted': True, 'deleted_at': datetime.utcnow()}}
        )
        
        print(f"✅ Delete successful, modified count: {result.modified_count}")
        return jsonify({"message": "Document deleted successfully"}), 200
    except Exception as e:
        print(f"❌ Delete error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route('/api/documents/<document_id>/download', methods=['GET'])
@token_required
def download_document(document_id):
    """
    Download document file (GLOBAL VISIBILITY)
    All authenticated users can download any document
    """
    try:
        from models.audit_log import AuditLog
        from flask import send_file
        
        doc = Document.find_by_id(document_id)
        
        if not doc:
            return jsonify({"error": "Document not found"}), 404
        
        # Check if file exists
        file_path = doc.get('file_path')
        if not file_path or not os.path.exists(file_path):
            return jsonify({"error": "File not found on server"}), 404
        
        # Log download event
        AuditLog.log_event(
            event_type='document_download',
            user_id=request.user['user_id'],
            user_role=request.user['role'],
            document_id=document_id,
            case_id=doc.get('case_id'),
            details={
                'filename': doc.get('filename'),
                'file_size': doc.get('file_size'),
                'file_type': doc.get('file_type')
            }
        )
        
        # Send file for download
        return send_file(
            file_path,
            as_attachment=True,
            download_name=doc.get('original_filename', doc.get('filename'))
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============ CASE ROUTES ============

@app.route('/api/cases/search', methods=['GET'])
@token_required
def search_cases():
    """Search cases for autocomplete"""
    try:
        query = request.args.get('q', '')
        if not query or len(query) < 2:
            return jsonify([]), 200
        
        cases = Case.search_cases(query, limit=10)
        return jsonify(cases), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/documents/search', methods=['GET'])
@token_required
def search_documents():
    """Search documents by case ID for autocomplete with session grouping"""
    try:
        query = request.args.get('q', '')
        if not query or len(query) < 2:
            return jsonify([]), 200
        
        # Find documents matching case_id (case-insensitive)
        from bson import ObjectId
        documents = list(Document.collection.find({
            'case_id': {'$regex': query, '$options': 'i'},
            'deleted': {'$ne': True}
        }).sort('uploaded_at', -1).limit(50))
        
        # Group by case_id and session_id
        grouped = {}
        for doc in documents:
            case_id = doc['case_id']
            session_id = doc.get('session_id', 'unknown')
            
            if case_id not in grouped:
                grouped[case_id] = {}
            
            if session_id not in grouped[case_id]:
                grouped[case_id][session_id] = []
            
            grouped[case_id][session_id].append({
                'filename': doc['original_filename'],
                'uploaded_at': doc['uploaded_at'].strftime('%Y-%m-%d %H:%M') if doc.get('uploaded_at') else 'Unknown'
            })
        
        # Format for frontend
        results = []
        for case_id, sessions in grouped.items():
            for session_id, files in sessions.items():
                results.append({
                    'case_id': case_id,
                    'session_id': session_id,
                    'session_date': session_id if session_id != 'unknown' else 'Unknown',
                    'files': files,
                    'file_count': len(files)
                })
        
        return jsonify(results), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/cases/<case_id>', methods=['GET'])
@token_required
def get_case_details(case_id):
    """Get case details with linked documents"""
    try:
        case = Case.find_by_case_id(case_id)
        
        if not case:
            return jsonify({"error": "Case not found"}), 404
        
        # Get all documents for this case
        documents = Document.find_by_case_id(case_id)
        
        # Convert ObjectId to string
        case['_id'] = str(case['_id'])
        case['created_by'] = str(case['created_by'])
        case['documents'] = documents
        
        return jsonify(case), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/cases', methods=['GET'])
@token_required
def get_all_cases():
    """Get all cases"""
    try:
        cases = Case.get_all_cases()
        return jsonify(cases), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/documents/<document_id>', methods=['DELETE'])
@token_required
def delete_document_route(document_id):
    """Delete a document (soft delete) and delete case if no documents remain"""
    try:
        from bson import ObjectId
        from database import documents_collection, db
        
        # Get document to find case_id
        document = Document.find_by_id(document_id)
        if not document:
            return jsonify({"error": "Document not found"}), 404
        
        case_id = document.get('case_id')
        
        # Soft delete the document
        result = documents_collection.update_one(
            {"_id": ObjectId(document_id)},
            {"$set": {"deleted": True}}
        )
        
        if result.modified_count == 0:
            return jsonify({"error": "Failed to delete document"}), 500
        
        # Check if any non-deleted documents remain for this case
        if case_id:
            remaining_docs = documents_collection.count_documents({
                "case_id": case_id,
                "deleted": {"$ne": True}
            })
            
            # If no documents remain, delete the case too
            if remaining_docs == 0:
                db['cases'].update_one(
                    {"case_id": case_id},
                    {"$set": {"deleted": True}}
                )
                print(f"Case {case_id} auto-deleted (no documents remaining)")
        
        return jsonify({"message": "Document deleted successfully"}), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500



@app.route('/api/analysis', methods=['GET'])
@token_required
def get_analysis():
    """Get AI analysis results - cases with documents, OCR text, and NER entities"""
    try:
        # Get all cases
        cases = Case.get_all_cases()
        
        # For each case, get documents with OCR text and NER
        for case in cases:
            case_docs = Document.find_by_case_id(case['case_id'])
            case['documents'] = case_docs
            
            # Count completed OCR documents
            completed_count = sum(1 for doc in case_docs if doc.get('ocr_status') == 'completed')
            case['ocr_completed'] = completed_count
            
            # Aggregate NER entities from all documents (All 14 entity types)
            all_entities = {
                'petitioners': [],
                'respondents': [],
                'judges': [],
                'lawyers': [],
                'provisions': [],
                'statutes': [],
                'precedents': [],
                'dates': [],
                'courts': [],
                'case_numbers': [],
                'witnesses': [],
                'gpe': [],
                'org': [],
                'other_person': []
            }
            
            for doc in case_docs:
                if doc.get('ner_entities'):
                    ner = doc['ner_entities']
                    all_entities['petitioners'].extend(ner.get('petitioners', []))
                    all_entities['respondents'].extend(ner.get('respondents', []))
                    all_entities['judges'].extend(ner.get('judges', []))
                    all_entities['lawyers'].extend(ner.get('lawyers', []))
                    all_entities['provisions'].extend(ner.get('provisions', []))
                    all_entities['statutes'].extend(ner.get('statutes', []))
                    all_entities['precedents'].extend(ner.get('precedents', []))
                    all_entities['dates'].extend(ner.get('dates', []))
                    all_entities['courts'].extend(ner.get('courts', []))
                    all_entities['case_numbers'].extend(ner.get('case_numbers', []))
                    all_entities['witnesses'].extend(ner.get('witnesses', []))
                    all_entities['gpe'].extend(ner.get('gpe', []))
                    all_entities['org'].extend(ner.get('org', []))
                    all_entities['other_person'].extend(ner.get('other_person', []))
            
            # Deduplicate and limit
            for key in all_entities:
                all_entities[key] = list(set(all_entities[key]))[:20]  # Limit to 20 items
            
            case['ner_entities'] = all_entities
            case['has_ner'] = any(len(v) > 0 for v in all_entities.values())
        
        return jsonify(cases), 200
    except Exception as e:
        print(f"Analysis error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({" error": str(e)}), 500


# ============ CASE ROUTES ============

@app.route('/api/cases', methods=['GET'])
@token_required
def get_cases_list():
    """
    Get all cases (GLOBAL VISIBILITY)
    All authenticated users see all non-deleted cases
    """
    try:
        cases = Case.get_all_cases()
        return jsonify(cases), 200
    except Exception as e:
        print(f"Error fetching cases: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route('/api/cases/<case_id>', methods=['GET'])
@token_required
def get_case_analysis(case_id):
    """
    Get complete analysis for a specific case
    Returns: case info, documents, summary, rhetorical roles, NER entities
    """
    try:
        # Find case
        case = Case.find_by_case_id(case_id)
        if not case:
            return jsonify({"error": "Case not found"}), 404
        
        # Get all documents for this case
        case_docs = Document.find_by_case_id(case_id)
        case['documents'] = case_docs
        
        # Aggregate summaries from all documents
        all_summaries = []
        all_rhetorical_roles = []
        
        print(f"DEBUG: Found {len(case_docs)} documents for case {case_id}")
        
        for doc in case_docs:
            print(f"DEBUG: Processing doc {doc.get('_id')}")
            print(f"DEBUG: Has summary: {bool(doc.get('summary'))}")
            print(f"DEBUG: Has rhetorical_roles: {bool(doc.get('rhetorical_roles'))}")
            
            if doc.get('summary'):
                all_summaries.append({
                    'document_id': str(doc['_id']),
                    'filename': doc.get('original_filename', 'Unknown'),
                    'summary': doc['summary']
                })
            
            if doc.get('rhetorical_roles'):
                all_rhetorical_roles.extend(doc['rhetorical_roles'])
        
        print(f"DEBUG: Total summaries: {len(all_summaries)}")
        print(f"DEBUG: Total rhetorical roles: {len(all_rhetorical_roles)}")
        
        case['summaries'] = all_summaries
        case['rhetorical_roles'] = all_rhetorical_roles
        
        # Aggregate NER entities from all documents
        all_entities = {
            'petitioners': [],
            'respondents': [],
            'judges': [],
            'lawyers': [],
            'provisions': [],
            'statutes': [],
            'precedents': [],
            'dates': [],
            'courts': [],
            'case_numbers': [],
            'witnesses': [],
            'gpe': [],
            'org': [],
            'other_person': []
        }
        
        for doc in case_docs:
            if doc.get('ner_entities'):
                ner = doc['ner_entities']
                for key in all_entities.keys():
                    if ner.get(key):
                        all_entities[key].extend(ner[key])
        
        # Deduplicate
        for key in all_entities:
            all_entities[key] = list(set(all_entities[key]))
        
        case['aggregated_entities'] = all_entities
        case['has_ner'] = any(len(v) > 0 for v in all_entities.values())
        
        # Convert ObjectId to string for JSON serialization
        case['_id'] = str(case['_id'])
        if 'created_by' in case:
            case['created_by'] = str(case['created_by'])
        
        return jsonify(case), 200
        
    except Exception as e:
        print(f"Error fetching case analysis: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route('/api/cases/search', methods=['GET'])
@token_required
def search_cases_for_autocomplete():
    """
    Search cases by case_id for autocomplete (excluding deleted)
    """
    try:
        query = request.args.get('q', '')
        
        if len(query) < 2:
            return jsonify([]), 200
        
        from database import db
        
        # Search for non-deleted cases matching case_id
        cases = list(db['cases'].find({
            'case_id': {'$regex': query, '$options': 'i'},
            'deleted': {'$ne': True}
        }).limit(20))
        
        # Format results
        results = []
        for case in cases:
            results.append({
                'case_id': case.get('case_id'),
                'case_name': case.get('case_name', 'Unknown'),
                'document_count': case.get('document_count', 0)
            })
        
        return jsonify(results), 200
        
    except Exception as e:
        print(f"Case search error: {e}")
        return jsonify([]), 200


# TEMPORARY FIX ROUTE
@app.route('/fix-orphaned-cases', methods=['GET'])
def fix_orphaned_cases():
    """Fix all cases that have no documents - mark them as deleted"""
    try:
        from database import db
        
        # Get all cases
        all_cases = list(db.cases.find({}))
        
        # Find cases without any non-deleted documents
        orphaned_cases = []
        for case in all_cases:
            doc_count = db.documents.count_documents({
                'case_id': case['case_id'],
                'deleted': {'$ne': True}
            })
            if doc_count == 0:
                orphaned_cases.append(case['case_id'])
        
        # Mark orphaned cases as deleted
        if orphaned_cases:
            result = db.cases.update_many(
                {'case_id': {'$in': orphaned_cases}},
                {'$set': {'deleted': True}}
            )
            
            return jsonify({
                "message": f"Fixed {result.modified_count} orphaned cases",
                "orphaned_cases": orphaned_cases,
                "total_cases": len(all_cases)
            }), 200
        else:
            return jsonify({
                "message": "No orphaned cases found",
                "total_cases": len(all_cases)
            }), 200
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============ USER MANAGEMENT ROUTES ============

@app.route('/api/admin/users', methods=['GET'])
@admin_required
def get_all_users():
    """Get all users with filters (Admin/Super Owner only)"""
    try:
        # Get query parameters
        role = request.args.get('role')
        status = request.args.get('status')
        is_active = request.args.get('is_active')
        search = request.args.get('search')
        
        # Build filters
        filters = {}
        if role:
            filters['role'] = role
        if status:
            filters['status'] = status
        if is_active is not None:
            filters['is_active'] = is_active.lower() == 'true'
        if search:
            filters['search'] = search
        
        users = User.get_all_users(filters)
        
        return jsonify(users), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/admin/users/<user_id>', methods=['GET'])
@admin_required
def get_user_details(user_id):
    """Get detailed user information"""
    try:
        user = User.find_by_id(user_id)
        
        if not user:
            return jsonify({"error": "User not found"}), 404
        
        # Remove password
        user.pop('password', None)
        user['_id'] = str(user['_id'])
        
        # Convert ObjectIds to strings
        if user.get('created_by'):
            user['created_by'] = str(user['created_by'])
        if user.get('approved_by'):
            user['approved_by'] = str(user['approved_by'])
        if user.get('rejected_by'):
            user['rejected_by'] = str(user['rejected_by'])
        if user.get('deactivated_by'):
            user['deactivated_by'] = str(user['deactivated_by'])
        
        return jsonify(user), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/admin/users/<user_id>', methods=['PUT'])
@admin_required
def update_user_details(user_id):
    """Update user details"""
    try:
        data = request.json
        
        # Prevent updating sensitive fields
        data.pop('password', None)
        data.pop('_id', None)
        data.pop('status', None)  # Use approve/reject routes for status
        
        success = User.update_user(user_id, data)
        
        if success:
            return jsonify({"message": "User updated successfully"}), 200
        else:
            return jsonify({"error": "User not found"}), 404
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/admin/users/<user_id>/deactivate', methods=['PUT'])
@admin_required
def deactivate_user_account(user_id):
    """Deactivate user account"""
    try:
        # Prevent deactivating self
        if user_id == request.user['user_id']:
            return jsonify({"error": "Cannot deactivate your own account"}), 400
        
        success = User.deactivate_user(user_id, request.user['user_id'])
        
        if success:
            return jsonify({"message": "User deactivated successfully"}), 200
        else:
            return jsonify({"error": "User not found"}), 404
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/admin/users/<user_id>/activate', methods=['PUT'])
@admin_required
def activate_user_account(user_id):
    """Activate user account"""
    try:
        success = User.activate_user(user_id)
        
        if success:
            return jsonify({"message": "User activated successfully"}), 200
        else:
            return jsonify({"error": "User not found"}), 404
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/admin/users/<user_id>', methods=['DELETE'])
@admin_required
def delete_user_account(user_id):
    """Delete user account (soft delete)"""
    try:
        # Prevent deleting self
        if user_id == request.user['user_id']:
            return jsonify({"error": "Cannot delete your own account"}), 400
        
        # Prevent deleting super owners
        user = User.find_by_id(user_id)
        if user and user.get('role') == 'super_owner':
            return jsonify({"error": "Cannot delete super owner accounts"}), 403
        
        success = User.delete_user(user_id)
        
        if success:
            return jsonify({"message": "User deleted successfully"}), 200
        else:
            return jsonify({"error": "User not found"}), 404
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/admin/users/stats', methods=['GET'])
@admin_required
def get_user_management_stats():
    """Get user management statistics"""
    try:
        from database import users_collection
        
        stats = {
            "total_users": users_collection.count_documents({"deleted": {"$ne": True}}),
            "total_admins": users_collection.count_documents({"role": "admin", "deleted": {"$ne": True}}),
            "total_judges": users_collection.count_documents({"role": "judge", "deleted": {"$ne": True}}),
            "total_clerks": users_collection.count_documents({"role": "clerk", "deleted": {"$ne": True}}),
            "total_super_owners": users_collection.count_documents({"role": "super_owner", "deleted": {"$ne": True}}),
            "active_users": users_collection.count_documents({"is_active": True, "deleted": {"$ne": True}}),
            "inactive_users": users_collection.count_documents({"is_active": False, "deleted": {"$ne": True}}),
            "pending_approvals": users_collection.count_documents({"status": "pending", "deleted": {"$ne": True}}),
            "approved_users": users_collection.count_documents({"status": "approved", "deleted": {"$ne": True}}),
            "rejected_users": users_collection.count_documents({"status": "rejected", "deleted": {"$ne": True}})
        }
        
        return jsonify(stats), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500



if __name__ == '__main__':
    print("Starting NyaayDheesAI Backend Server...")
    print("MongoDB connected")
    print("Authentication enabled")
    app.run(debug=True, port=5000)
