import { MainLayout } from "@/components/layout/MainLayout";
import { CaseCard } from "@/components/cases/CaseCard";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Search, Filter, Plus } from "lucide-react";
import React from "react";

const Cases = () => {
  const [cases, setCases] = React.useState([]);
  const [sortBy, setSortBy] = React.useState('recent'); // recent, oldest, name

  React.useEffect(() => {
    const token = localStorage.getItem('token');
    const headers: HeadersInit = {};
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    fetch('/api/cases', { headers })
      .then(res => res.json())
      .then(data => {
        if (Array.isArray(data)) {
          setCases(data);
        } else {
          console.error("Cases data is not an array:", data);
          setCases([]);
        }
      })
      .catch(err => {
        console.error("Failed to fetch cases:", err);
        setCases([]);
      });
  }, []);

  // Sort cases based on selected option
  const sortedCases = React.useMemo(() => {
    const sorted = [...cases];
    switch (sortBy) {
      case 'recent':
        return sorted.sort((a, b) => new Date(b.updated_at || b.created_at).getTime() - new Date(a.updated_at || a.created_at).getTime());
      case 'oldest':
        return sorted.sort((a, b) => new Date(a.created_at).getTime() - new Date(b.created_at).getTime());
      case 'name':
        return sorted.sort((a, b) => (a.case_name || '').localeCompare(b.case_name || ''));
      default:
        return sorted;
    }
  }, [cases, sortBy]);

  // Transform backend data to frontend format
  const transformedCases = React.useMemo(() => {
    return sortedCases.map(c => ({
      id: c._id || c.case_id,
      caseNumber: c.case_id || 'N/A',
      title: c.case_name || `Case ${c.case_id}`,
      description: c.court || 'No description available',
      status: (c.status || 'pending') as any,
      priority: 'medium' as any,
      courtType: c.court || 'District Court',
      assignedJudge: c.judges?.[0] || 'Unassigned',
      filingDate: c.filing_date || c.created_at,
      lastUpdated: c.updated_at || c.created_at,
      documentsCount: c.document_count || 0,
      parties: {
        petitioner: c.petitioner || 'Unknown',
        respondent: c.respondent || 'Unknown'
      },
      aiAnalysisComplete: false
    }));
  }, [sortedCases]);

  return (
    <MainLayout>
      <div className="space-y-8 animate-fade-in">
        <div className="flex flex-col gap-4">
          <div className="space-y-2">
            <span className="text-primary font-medium tracking-widest uppercase text-sm">System Registry</span>
            <h1 className="font-serif text-5xl font-bold text-foreground">CASE REPOSITORY</h1>
            <p className="text-muted-foreground max-w-2xl text-lg">
              Manage and review all judicial cases in one centralized system.
            </p>
          </div>
        </div>

        <div className="flex flex-col gap-6">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between p-1">
            <div className="relative max-w-md flex-1">
              <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
              <Input
                placeholder="Search cases by name, ID or keyword..."
                className="pl-10 h-11 bg-card border-none shadow-sm focus-visible:ring-1 focus-visible:ring-primary"
              />
            </div>
            <div className="flex gap-3">
              {/* Sort Options */}
              <div className="flex gap-2">
                <Button
                  variant={sortBy === 'recent' ? 'default' : 'outline'}
                  className="h-11"
                  onClick={() => setSortBy('recent')}
                >
                  Recent
                </Button>
                <Button
                  variant={sortBy === 'oldest' ? 'default' : 'outline'}
                  className="h-11"
                  onClick={() => setSortBy('oldest')}
                >
                  Oldest
                </Button>
                <Button
                  variant={sortBy === 'name' ? 'default' : 'outline'}
                  className="h-11"
                  onClick={() => setSortBy('name')}
                >
                  Name
                </Button>
              </div>
              <Button
                className="h-11 px-6 rounded-full"
                onClick={() => alert('Add Case feature coming soon! This will allow you to create new cases in the system.')}
              >
                <Plus className="mr-2 h-4 w-4" />New Case
              </Button>
            </div>
          </div>

          <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-3">
            {transformedCases.map((caseData) => (
              <CaseCard key={caseData.id} caseData={caseData} />
            ))}
          </div>
        </div>
      </div>
    </MainLayout>
  );
};

export default Cases;