import React from "react";
import { Card, CardContent } from "@/components/ui/card";
import { cn } from "@/lib/utils";

interface StatCardProps {
  title: string;
  value: string | number;
  icon: React.ElementType;
  trend?: {
    value: number;
    isPositive: boolean;
  };
  variant?: 'default' | 'accent' | 'warning' | 'success' | 'destructive';
  className?: string;
}

export const StatCard = ({ title, value, icon: Icon, trend, variant = 'default', className }: StatCardProps) => {
  const getVariantStyles = () => {
    switch (variant) {
      case 'accent': return 'bg-accent/40 text-accent-foreground border-accent/20';
      case 'warning': return 'bg-warning/40 text-warning-foreground border-warning/20';
      case 'success': return 'bg-success/40 text-success-foreground border-success/20';
      case 'destructive': return 'bg-destructive/10 text-destructive border-destructive/20';
      default: return 'bg-card/40 text-card-foreground border-border/50';
    }
  };

  const getIconVariantStyles = () => {
    switch (variant) {
      case 'accent': return 'bg-accent text-accent-foreground';
      case 'warning': return 'bg-warning text-warning-foreground';
      case 'success': return 'bg-success text-success-foreground';
      case 'destructive': return 'bg-destructive text-destructive-foreground';
      default: return 'bg-secondary text-foreground';
    }
  };

  return (
    <Card className={cn("transition-all hover:shadow-sm backdrop-blur-sm", getVariantStyles(), className)}>
      <CardContent className="p-2.5">
        <div className="flex items-start justify-between">
          <div className="flex flex-col gap-0.5">
            <span className="text-[10px] font-medium text-muted-foreground uppercase">{title}</span>
            <span className="text-xl font-semibold tracking-tight text-foreground">{value}</span>
            {trend && (
              <span className={cn(
                "text-[10px] font-medium",
                trend.isPositive ? "text-success" : "text-destructive"
              )}>
                {trend.isPositive ? '↑' : '↓'} {Math.abs(trend.value)}% from last week
              </span>
            )}
          </div>
          <div className={cn("rounded-lg p-1.5", getIconVariantStyles())}>
            <Icon className="h-4 w-4" />
          </div>
        </div>
      </CardContent>
    </Card>
  );
};