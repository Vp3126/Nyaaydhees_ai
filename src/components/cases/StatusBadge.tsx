import { cn } from "@/lib/utils";
import { CaseStatus, CasePriority, DocumentStatus } from "@/types/case";

type StatusType = CaseStatus | CasePriority | DocumentStatus;

interface StatusBadgeProps {
  status: StatusType;
  type?: 'case' | 'priority' | 'document';
  size?: 'sm' | 'md';
}

const caseStatusConfig: Record<CaseStatus, { label: string; className: string }> = {
  pending: { label: 'Pending', className: 'bg-muted text-muted-foreground' },
  in_review: { label: 'In Review', className: 'bg-info/15 text-info' },
  processing: { label: 'Processing', className: 'bg-pending/15 text-pending' },
  completed: { label: 'Completed', className: 'bg-success/15 text-success' },
  urgent: { label: 'Urgent', className: 'bg-destructive/15 text-destructive animate-pulse' },
};

const priorityConfig: Record<CasePriority, { label: string; className: string }> = {
  low: { label: 'Low', className: 'bg-muted text-muted-foreground' },
  medium: { label: 'Medium', className: 'bg-warning/15 text-warning' },
  high: { label: 'High', className: 'bg-destructive/15 text-destructive' },
  critical: { label: 'Critical', className: 'bg-destructive text-destructive-foreground' },
};

const documentStatusConfig: Record<DocumentStatus, { label: string; className: string }> = {
  uploaded: { label: 'Uploaded', className: 'bg-muted text-muted-foreground' },
  processing: { label: 'Processing', className: 'bg-pending/15 text-pending' },
  ocr_complete: { label: 'OCR Complete', className: 'bg-info/15 text-info' },
  analyzed: { label: 'Analyzed', className: 'bg-success/15 text-success' },
  failed: { label: 'Failed', className: 'bg-destructive/15 text-destructive' },
};

export function StatusBadge({ status, type = 'case', size = 'md' }: StatusBadgeProps) {
  let config;
  
  switch (type) {
    case 'priority':
      config = priorityConfig[status as CasePriority];
      break;
    case 'document':
      config = documentStatusConfig[status as DocumentStatus];
      break;
    default:
      config = caseStatusConfig[status as CaseStatus];
  }

  if (!config) return null;

  return (
    <span
      className={cn(
        "inline-flex items-center rounded-full font-medium",
        size === 'sm' ? 'px-2 py-0.5 text-xs' : 'px-2.5 py-1 text-xs',
        config.className
      )}
    >
      {config.label}
    </span>
  );
}