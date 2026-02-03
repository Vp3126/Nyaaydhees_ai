export type CaseStatus = 'pending' | 'in_review' | 'processing' | 'completed' | 'urgent';
export type CasePriority = 'low' | 'medium' | 'high' | 'critical';
export type DocumentStatus = 'uploaded' | 'processing' | 'ocr_complete' | 'analyzed' | 'failed';

export interface Case {
  id: string;
  caseNumber: string;
  title: string;
  description: string;
  status: CaseStatus;
  priority: CasePriority;
  filingDate: string;
  lastUpdated: string;
  assignedJudge?: string;
  courtType: string;
  parties: {
    petitioner: string;
    respondent: string;
  };
  documentsCount: number;
  aiAnalysisComplete: boolean;
}

export interface Document {
  id: string;
  caseId: string;
  filename: string;
  fileType: string;
  fileSize: number;
  uploadedAt: string;
  status: DocumentStatus;
  processingProgress: number;
  ocrText?: string;
  aiAnalysis?: AIAnalysisResult;
}

export interface AIAnalysisResult {
  id: string;
  documentId: string;
  caseId: string;
  processedAt: string;
  summary: string;
  entities: ExtractedEntity[];
  keyFindings: KeyFinding[];
  delayIndicators: DelayIndicator[];
  priorityScore: number;
  confidence: number;
  processingMetadata: ProcessingMetadata;
}

export interface ExtractedEntity {
  type: 'person' | 'organization' | 'date' | 'location' | 'statute' | 'case_citation';
  value: string;
  confidence: number;
  context: string;
  position: { start: number; end: number };
}

export interface KeyFinding {
  title: string;
  description: string;
  importance: 'high' | 'medium' | 'low';
  sourceReference: string;
  confidence: number;
}

export interface DelayIndicator {
  type: string;
  description: string;
  severity: 'critical' | 'major' | 'minor';
  suggestedAction: string;
  daysImpact: number;
}

export interface ProcessingMetadata {
  ocrEngine: string;
  ocrConfidence: number;
  nerModel: string;
  summarizationModel: string;
  processingTimeMs: number;
  pageCount: number;
}

export interface DashboardStats {
  totalCases: number;
  pendingReview: number;
  processingDocuments: number;
  completedToday: number;
  avgProcessingTime: string;
  urgentCases: number;
}