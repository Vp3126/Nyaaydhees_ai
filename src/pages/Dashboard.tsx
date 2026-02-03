import React from 'react';
import { MainLayout } from "@/components/layout/MainLayout";
import { StatCard } from "@/components/dashboard/StatCard";
import { Hero3D } from "@/components/dashboard/Hero3D";
import { CaseCard } from "@/components/cases/CaseCard";
import { FolderOpen, Clock, FileText, CheckCircle, ArrowRight, AlertTriangle, Activity, UserPlus, Scale } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";

import { useNavigate } from "react-router-dom";

const Dashboard = () => {
  const navigate = useNavigate();
  const [stats, setStats] = React.useState({
    totalCases: 0,
    pendingReview: 0,
    processed: 0,
    completed: 0,
    avgProcessingTime: 0,
    urgent: 0,
    processingDocuments: 0,
    completedToday: 0,
    urgentCases: 0
  });
  const [recentCases, setRecentCases] = React.useState([]);
  const [userStats, setUserStats] = React.useState<any>(null);

  React.useEffect(() => {
    const token = localStorage.getItem('token');
    const user = JSON.parse(localStorage.getItem('user') || '{}');
    const headers: HeadersInit = {};
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    // Fetch user stats
    fetch('/api/stats/users', { headers })
      .then(res => res.json())
      .then(data => setUserStats(data))
      .catch(err => console.error("Failed to fetch user stats:", err));

    fetch('/api/stats', { headers })
      .then(res => res.json())
      .then(data => setStats(data))
      .catch(err => console.error("Failed to fetch stats:", err));

    fetch('/api/cases', { headers })
      .then(res => res.json())
      .then(data => {
        // Ensure data is an array
        if (Array.isArray(data)) {
          setRecentCases(data);
        } else {
          console.error("Cases data is not an array:", data);
          setRecentCases([]);
        }
      })
      .catch(err => {
        console.error("Failed to fetch cases:", err);
        setRecentCases([]);
      });
  }, []);

  return (
    <MainLayout>
      <div className="flex flex-col min-h-[calc(100vh-8rem)]">
        {/* User Stats - Role Based */}
        {userStats && (
          <div className="mb-4">
            <div className="flex items-center gap-2 mb-2">
              <div className="h-5 w-0.5 bg-primary rounded-full"></div>
              <h2 className="text-base font-semibold text-foreground">User Management</h2>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-2">
              {userStats.total_admins !== undefined && (
                <Card className="border-border/50 hover:shadow-sm transition-shadow">
                  <CardContent className="p-3">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-[10px] text-muted-foreground font-medium uppercase">Total Admins</p>
                        <p className="text-xl font-bold mt-0.5">{userStats.total_admins}</p>
                      </div>
                      <div className="rounded-full bg-blue-500/10 p-1.5">
                        <UserPlus className="h-4 w-4 text-blue-500" />
                      </div>
                    </div>
                  </CardContent>
                </Card>
              )}
              {userStats.total_judges !== undefined && (
                <Card className="border-border/50 hover:shadow-sm transition-shadow">
                  <CardContent className="p-3">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-[10px] text-muted-foreground font-medium uppercase">Total Judges</p>
                        <p className="text-xl font-bold mt-0.5">{userStats.total_judges}</p>
                      </div>
                      <div className="rounded-full bg-purple-500/10 p-1.5">
                        <Scale className="h-4 w-4 text-purple-500" />
                      </div>
                    </div>
                  </CardContent>
                </Card>
              )}
              {userStats.total_clerks !== undefined && (
                <Card className="border-border/50 hover:shadow-sm transition-shadow">
                  <CardContent className="p-3">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-[10px] text-muted-foreground font-medium uppercase">Total Clerks</p>
                        <p className="text-xl font-bold mt-0.5">{userStats.total_clerks}</p>
                      </div>
                      <div className="rounded-full bg-green-500/10 p-1.5">
                        <FileText className="h-4 w-4 text-green-500" />
                      </div>
                    </div>
                  </CardContent>
                </Card>
              )}
              {userStats.pending_approvals !== undefined && (
                <Card className="border-warning/50 bg-warning/5 hover:shadow-sm transition-shadow">
                  <CardContent className="p-3">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-[10px] text-muted-foreground font-medium uppercase">Pending Approvals</p>
                        <p className="text-xl font-bold mt-0.5 text-warning">{userStats.pending_approvals}</p>
                      </div>
                      <div className="rounded-full bg-warning/20 p-1.5">
                        <Clock className="h-4 w-4 text-warning" />
                      </div>
                    </div>
                  </CardContent>
                </Card>
              )}
            </div>
          </div>
        )}

        {/* Top KPI Stats Grid */}
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4 mb-8">
          <StatCard title="Total Cases" value={stats.totalCases} icon={FolderOpen} />
          <StatCard title="Pending" value={stats.pendingReview} icon={Clock} />
          <StatCard title="Processing" value={stats.processingDocuments} icon={FileText} variant="warning" />
          <StatCard title="Completed" value={stats.completedToday} icon={CheckCircle} variant="success" />
          <StatCard title="Avg Time" value={stats.avgProcessingTime} icon={Activity} />
          <StatCard title="Urgent" value={stats.urgentCases} icon={AlertTriangle} variant="destructive" />
        </div>

        {/* Hero Section */}
        <div className="grid lg:grid-cols-2 gap-12 items-start py-8">

          {/* Left Column: Typography */}
          <div className="space-y-8 animate-slide-up">
            <div className="space-y-4">
              <span className="text-primary font-medium tracking-widest uppercase text-sm">Judicial Case Analysis</span>
              <h1 className="font-serif text-[5rem] leading-[0.9] font-bold text-foreground">
                CASE<br />
                <span className="text-primary">HARMONY</span>
              </h1>
              <p className="text-muted-foreground text-lg max-w-md border-l-2 border-primary/30 pl-4">
                Advanced AI-powered analysis for the modern judicial workflow.
                Streamlining case management with precision and clarity.
              </p>
            </div>

            <div className="flex items-center gap-4">
              <Button
                size="lg"
                className="rounded-full px-8 bg-primary text-primary-foreground hover:bg-primary/90"
                onClick={() => navigate('/upload')}
              >
                Start Analysis <ArrowRight className="ml-2 h-4 w-4" />
              </Button>
            </div>
          </div>

          {/* Right Column: Hero Image with Floating Overlays */}
          <div className="relative h-[400px] hidden lg:block animate-fade-in perspective-1000">
            {/* Main Hero Image - 3D Scene */}
            <div className="absolute inset-0 z-10">
              <React.Suspense fallback={<div className="w-full h-full flex items-center justify-center text-muted-foreground animate-pulse">Loading 3D Assets...</div>}>
                <Hero3D />
              </React.Suspense>
            </div>

            {/* Floating Stat Cards (Overlays) - Kept on top of 3D canvas */}

            {/* Background Glow */}
            <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[500px] h-[500px] bg-primary/20 rounded-full blur-[100px] -z-10" />
          </div>
        </div>
      </div>
    </MainLayout>
  );
};

export default Dashboard;