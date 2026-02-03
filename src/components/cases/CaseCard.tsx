import { Case } from "@/types/case";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { FileText, Calendar, User, ArrowRight, Brain } from "lucide-react";
import { cn } from "@/lib/utils";
import { useNavigate } from "react-router-dom";

interface CaseCardProps {
  caseData: Case;
}

const statusConfig = {
  pending: { label: 'Pending', className: 'bg-muted text-muted-foreground' },
  in_review: { label: 'In Review', className: 'bg-info/10 text-info border-info/20' },
  processing: { label: 'Processing', className: 'bg-pending/10 text-pending border-pending/20' },
  completed: { label: 'Completed', className: 'bg-success/10 text-success border-success/20' },
  urgent: { label: 'Urgent', className: 'bg-destructive/10 text-destructive border-destructive/20' },
};

const priorityConfig = {
  low: { label: 'Low', className: 'bg-muted text-muted-foreground' },
  medium: { label: 'Medium', className: 'bg-warning/10 text-warning border-warning/20' },
  high: { label: 'High', className: 'bg-destructive/10 text-destructive border-destructive/20' },
  critical: { label: 'Critical', className: 'bg-destructive text-destructive-foreground' },
};

export function CaseCard({ caseData }: CaseCardProps) {
  const navigate = useNavigate();
  const status = statusConfig[caseData.status];
  const priority = priorityConfig[caseData.priority];

  return (
    <Card className="group transition-all hover:shadow-lg hover:border-accent/30 animate-fade-in">
      <CardHeader className="pb-3">
        <div className="flex items-start justify-between gap-4">
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 mb-1">
              <span className="text-sm font-medium text-accent">{caseData.caseNumber}</span>
              <Badge variant="outline" className={cn("text-xs", status.className)}>
                {status.label}
              </Badge>
              <Badge variant="outline" className={cn("text-xs", priority.className)}>
                {priority.label}
              </Badge>
            </div>
            <h3 className="font-serif text-lg font-semibold text-foreground line-clamp-1">
              {caseData.title}
            </h3>
          </div>
          {caseData.aiAnalysisComplete && (
            <div className="flex items-center gap-1 rounded-full bg-success/10 px-2 py-1">
              <Brain className="h-3.5 w-3.5 text-success" />
              <span className="text-xs font-medium text-success">AI Ready</span>
            </div>
          )}
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        <p className="text-sm text-muted-foreground line-clamp-2">{caseData.description}</p>
        
        <div className="flex flex-wrap gap-4 text-sm text-muted-foreground">
          <div className="flex items-center gap-1.5">
            <User className="h-4 w-4" />
            <span className="line-clamp-1">{caseData.assignedJudge || 'Unassigned'}</span>
          </div>
          <div className="flex items-center gap-1.5">
            <Calendar className="h-4 w-4" />
            <span>{new Date(caseData.filingDate).toLocaleDateString()}</span>
          </div>
          <div className="flex items-center gap-1.5">
            <FileText className="h-4 w-4" />
            <span>{caseData.documentsCount} documents</span>
          </div>
        </div>

        <div className="rounded-lg bg-secondary/50 p-3">
          <div className="text-xs text-muted-foreground mb-1">Parties</div>
          <div className="text-sm">
            <span className="font-medium">{caseData.parties.petitioner}</span>
            <span className="text-muted-foreground mx-2">vs.</span>
            <span className="font-medium">{caseData.parties.respondent}</span>
          </div>
        </div>

        <div className="flex items-center justify-between pt-2">
          <span className="text-xs text-muted-foreground">
            Updated {new Date(caseData.lastUpdated).toLocaleDateString()}
          </span>
          <Button 
            variant="ghost" 
            size="sm" 
            className="group-hover:bg-accent group-hover:text-accent-foreground"
            onClick={() => navigate(`/cases/${caseData.id}`)}
          >
            View Details
            <ArrowRight className="ml-1 h-4 w-4 transition-transform group-hover:translate-x-0.5" />
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}