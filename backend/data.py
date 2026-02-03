
dashboard_stats = {
    "totalCases": 1247,
    "pendingReview": 84,
    "processingDocuments": 12,
    "completedToday": 23,
    "avgProcessingTime": "4.2 min",
    "urgentCases": 7
}

cases = [
    {
        "id": "1",
        "caseNumber": "CIV-2024-001234",
        "title": "State vs. Mehta Industries Pvt. Ltd.",
        "description": "Environmental violation case regarding industrial waste disposal in protected watershed area.",
        "status": "in_review",
        "priority": "high",
        "filingDate": "2024-11-15",
        "lastUpdated": "2024-12-20",
        "assignedJudge": "Hon. Justice R. Sharma",
        "courtType": "High Court",
        "parties": {
            "petitioner": "State Environment Board",
            "respondent": "Mehta Industries Pvt. Ltd."
        },
        "documentsCount": 24,
        "aiAnalysisComplete": True
    },
    {
        "id": "2",
        "caseNumber": "CRM-2024-005678",
        "title": "Union of India vs. Rajesh Kumar",
        "description": "Financial fraud case involving misappropriation of public funds.",
        "status": "urgent",
        "priority": "critical",
        "filingDate": "2024-10-08",
        "lastUpdated": "2024-12-22",
        "assignedJudge": "Hon. Justice M. Patel",
        "courtType": "Supreme Court",
        "parties": {
            "petitioner": "Union of India",
            "respondent": "Rajesh Kumar"
        },
        "documentsCount": 156,
        "aiAnalysisComplete": False
    },
    {
        "id": "3",
        "caseNumber": "CIV-2024-002345",
        "title": "Sharma vs. ABC Corporation",
        "description": "Contract dispute regarding non-fulfillment of construction agreement.",
        "status": "processing",
        "priority": "medium",
        "filingDate": "2024-09-22",
        "lastUpdated": "2024-12-18",
        "assignedJudge": "Hon. Justice S. Reddy",
        "courtType": "District Court",
        "parties": {
            "petitioner": "Vikram Sharma",
            "respondent": "ABC Corporation Ltd."
        },
        "documentsCount": 18,
        "aiAnalysisComplete": False
    },
    {
        "id": "4",
        "caseNumber": "FAM-2024-003456",
        "title": "Gupta vs. Gupta",
        "description": "Matrimonial dispute with custody and property settlement claims.",
        "status": "pending",
        "priority": "medium",
        "filingDate": "2024-08-14",
        "lastUpdated": "2024-12-10",
        "assignedJudge": "Hon. Justice A. Verma",
        "courtType": "Family Court",
        "parties": {
            "petitioner": "Priya Gupta",
            "respondent": "Amit Gupta"
        },
        "documentsCount": 8,
        "aiAnalysisComplete": True
    },
    {
        "id": "5",
        "caseNumber": "CRM-2024-007890",
        "title": "State vs. Unknown",
        "description": "Cybercrime investigation involving data theft and ransomware attack.",
        "status": "completed",
        "priority": "high",
        "filingDate": "2024-07-30",
        "lastUpdated": "2024-12-15",
        "assignedJudge": "Hon. Justice K. Singh",
        "courtType": "High Court",
        "parties": {
            "petitioner": "State Cyber Cell",
            "respondent": "Unknown Accused"
        },
        "documentsCount": 42,
        "aiAnalysisComplete": True
    }
]

documents = [
    {
        "id": "doc-1",
        "caseId": "1",
        "filename": "Petition_Document.pdf",
        "fileType": "application/pdf",
        "fileSize": 2456789,
        "uploadedAt": "2024-12-18T10:30:00Z",
        "status": "analyzed",
        "processingProgress": 100
    },
    {
        "id": "doc-2",
        "caseId": "1",
        "filename": "Environmental_Report_2024.pdf",
        "fileType": "application/pdf",
        "fileSize": 5678901,
        "uploadedAt": "2024-12-18T11:45:00Z",
        "status": "analyzed",
        "processingProgress": 100
    },
    {
        "id": "doc-3",
        "caseId": "1",
        "filename": "Witness_Statements.docx",
        "fileType": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "fileSize": 1234567,
        "uploadedAt": "2024-12-19T09:15:00Z",
        "status": "processing",
        "processingProgress": 65
    },
    {
        "id": "doc-4",
        "caseId": "2",
        "filename": "Financial_Audit_Report.pdf",
        "fileType": "application/pdf",
        "fileSize": 8901234,
        "uploadedAt": "2024-12-20T14:00:00Z",
        "status": "ocr_complete",
        "processingProgress": 80
    }
]

ai_analysis = {
    "id": "analysis-1",
    "documentId": "doc-1",
    "caseId": "1",
    "processedAt": "2024-12-18T12:00:00Z",
    "summary": "The petition document outlines allegations of environmental violations by Mehta Industries Pvt. Ltd., specifically regarding the disposal of industrial waste in a protected watershed area. Key evidence includes satellite imagery from March 2024 showing contamination, water quality reports indicating dangerous levels of heavy metals, and testimonies from local residents. The petitioner seeks immediate cessation of industrial activities and restoration of the affected ecosystem.",
    "entities": [
        {"type": "organization", "value": "Mehta Industries Pvt. Ltd.", "confidence": 0.98, "context": "Respondent company accused of environmental violations", "position": {"start": 45, "end": 72}},
        {"type": "organization", "value": "State Environment Board", "confidence": 0.96, "context": "Petitioner regulatory body", "position": {"start": 120, "end": 145}},
        {"type": "location", "value": "Yamuna Watershed Area", "confidence": 0.94, "context": "Protected area where violations allegedly occurred", "position": {"start": 200, "end": 220}},
        {"type": "date", "value": "March 15, 2024", "confidence": 0.99, "context": "Date of satellite imagery evidence", "position": {"start": 350, "end": 365}},
        {"type": "statute", "value": "Environment Protection Act, 1986", "confidence": 0.97, "context": "Primary legislation cited for violations", "position": {"start": 500, "end": 535}},
        {"type": "person", "value": "Dr. Anita Krishnamurthy", "confidence": 0.92, "context": "Expert witness on environmental impact", "position": {"start": 780, "end": 805}}
    ],
    "keyFindings": [
        {
            "title": "Heavy Metal Contamination",
            "description": "Water samples show lead levels 15x above permissible limits under EPA standards.",
            "importance": "high",
            "sourceReference": "Page 12, Paragraph 3",
            "confidence": 0.94
        },
        {
            "title": "Illegal Discharge Point",
            "description": "Satellite imagery confirms unauthorized discharge pipe directly into watershed.",
            "importance": "high",
            "sourceReference": "Exhibit A-3",
            "confidence": 0.91
        },
        {
            "title": "Prior Warning Ignored",
            "description": "Evidence shows three previous warnings issued by regulatory body were not addressed.",
            "importance": "medium",
            "sourceReference": "Page 8, Section 4.2",
            "confidence": 0.88
        },
        {
            "title": "Health Impact Reports",
            "description": "Local health center reports 40% increase in waterborne diseases in affected villages.",
            "importance": "high",
            "sourceReference": "Annexure B",
            "confidence": 0.86
        }
    ],
    "delayIndicators": [
        {
            "type": "Missing Documentation",
            "description": "Environmental clearance certificate from 2022 not found in submitted documents.",
            "severity": "major",
            "suggestedAction": "Request respondent to submit clearance documentation within 7 days.",
            "daysImpact": 14
        },
        {
            "type": "Expert Testimony Pending",
            "description": "Independent environmental assessment report awaited from NEERI.",
            "severity": "minor",
            "suggestedAction": "Follow up with NEERI for expedited submission.",
            "daysImpact": 21
        }
    ],
    "priorityScore": 85,
    "confidence": 0.91,
    "processingMetadata": {
        "ocrEngine": "Tesseract 5.3.0",
        "ocrConfidence": 0.96,
        "nerModel": "Legal-BERT-v2",
        "summarizationModel": "T5-Legal-Large",
        "processingTimeMs": 45230,
        "pageCount": 48
    }
}
