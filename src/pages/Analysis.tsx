import React from 'react';
import { MainLayout } from "@/components/layout/MainLayout";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Brain, Search } from "lucide-react";

const Analysis = () => {
  const [caseId, setCaseId] = React.useState('');
  const [caseSuggestions, setCaseSuggestions] = React.useState([]);
  const [showSuggestions, setShowSuggestions] = React.useState(false);
  const [caseNerData, setCaseNerData] = React.useState(null);
  const [showNerResults, setShowNerResults] = React.useState(false);

  // Search documents for autocomplete (grouped by session)
  const searchCases = async (query) => {
    if (query.length < 2) {
      setCaseSuggestions([]);
      return;
    }

    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`/api/documents/search?q=${query}`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const data = await response.json();
      setCaseSuggestions(data);
    } catch (error) {
      console.error('Failed to search documents:', error);
    }
  };

  // Handle case ID input change
  const handleCaseIdChange = (value) => {
    setCaseId(value);
    setShowSuggestions(true);
    searchCases(value);
  };

  // Fetch NER data for a case
  const fetchCaseNerData = async (caseIdToFetch) => {
    try {
      console.log('🔍 Fetching NER data for case:', caseIdToFetch);
      const token = localStorage.getItem('token');
      const response = await fetch(`/api/cases/${caseIdToFetch}`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const data = await response.json();
      console.log('📦 Received case data:', data);

      // Get aggregated NER entities from all documents
      const allEntities = {
        petitioners: [],
        respondents: [],
        provisions: [],
        statutes: [],
        judges: [],
        lawyers: [],
        witnesses: [],
        other_person: [],
        dates: [],
        courts: [],
        gpe: [],
        org: [],
        precedents: [],
        case_numbers: []
      };

      if (data.documents && Array.isArray(data.documents)) {
        console.log(`📄 Found ${data.documents.length} documents`);
        data.documents.forEach(doc => {
          if (doc.ner_entities) {
            Object.keys(allEntities).forEach(key => {
              if (doc.ner_entities[key]) {
                allEntities[key].push(...doc.ner_entities[key]);
              }
            });
          }
        });
      }

      // Deduplicate
      Object.keys(allEntities).forEach(key => {
        allEntities[key] = [...new Set(allEntities[key])];
      });

      console.log('✅ Aggregated entities:', allEntities);

      // Aggregate summaries and rhetorical roles from documents
      const allSummaries = [];
      const allRhetoricalRoles = [];

      if (data.documents && Array.isArray(data.documents)) {
        data.documents.forEach(doc => {
          if (doc.summary) {
            allSummaries.push({
              document_id: doc._id,
              filename: doc.original_filename || 'Unknown',
              summary: doc.summary
            });
          }
          if (doc.rhetorical_roles && Array.isArray(doc.rhetorical_roles)) {
            allRhetoricalRoles.push(...doc.rhetorical_roles);
          }
        });
      }

      console.log(`✅ Summaries: ${allSummaries.length}, Rhetorical: ${allRhetoricalRoles.length}`);

      setCaseNerData({
        ...data,
        aggregated_entities: allEntities,
        summaries: allSummaries,
        rhetorical_roles: allRhetoricalRoles
      });
      setShowNerResults(true);
    } catch (error) {
      console.error('❌ Failed to fetch case NER data:', error);
    }
  };

  // Select case from suggestions
  const selectCase = (caseItem) => {
    setCaseId(caseItem.case_id);
    setShowSuggestions(false);
    fetchCaseNerData(caseItem.case_id);
  };

  return (
    <MainLayout>
      <div className="space-y-8 animate-fade-in">
        {/* Header */}
        <div className="space-y-2">
          <span className="text-primary font-medium tracking-widest uppercase text-sm">INSIGHTS</span>
          <h1 className="font-serif text-5xl font-bold text-foreground">AI ANALYSIS</h1>
          <p className="text-muted-foreground max-w-2xl text-lg">
            Review case details, extracted entities, and OCR results from uploaded documents.
          </p>
        </div>

        {/* Search Section */}
        <Card className="border-2 border-border/50">
          <CardContent className="p-8 space-y-6">
            <div className="relative">
              <Label className="text-base font-semibold mb-3 block">Enter Case ID</Label>
              <div className="relative">
                <Input
                  type="text"
                  placeholder="e.g., CRL-M.C. 1234/2024"
                  value={caseId}
                  onChange={(e) => handleCaseIdChange(e.target.value)}
                  onFocus={() => setShowSuggestions(true)}
                  className="h-12 text-base pr-10"
                />
                <Search className="absolute right-3 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground" />
              </div>

              {/* Autocomplete Suggestions */}
              {showSuggestions && caseSuggestions.length > 0 && (
                <div className="absolute z-10 mt-2 w-full">
                  <Card className="max-h-96 overflow-y-auto">
                    <CardContent className="p-2">
                      {caseSuggestions.map((item, idx) => {
                        // Format session date (YYYYMMDD -> DD MMM YYYY)
                        const formatSessionDate = (sessionId) => {
                          if (!sessionId || sessionId === 'unknown') return 'Unknown';
                          const year = sessionId.substring(0, 4);
                          const month = sessionId.substring(4, 6);
                          const day = sessionId.substring(6, 8);
                          const monthNames = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
                          return `${day} ${monthNames[parseInt(month) - 1]}`;
                        };

                        return (
                          <div
                            key={idx}
                            onClick={() => selectCase(item)}
                            className="p-3 hover:bg-accent rounded-md cursor-pointer transition-colors border-b last:border-b-0"
                          >
                            <div className="flex items-start justify-between gap-2">
                              <div className="flex-1 min-w-0">
                                <div className="font-semibold text-primary truncate">{item.case_id}</div>
                                <div className="text-xs text-muted-foreground mt-1">
                                  {item.file_count} file(s)
                                </div>
                              </div>
                              <Badge variant="outline" className="text-xs shrink-0">
                                {formatSessionDate(item.session_id)}
                              </Badge>
                            </div>
                            <div className="mt-2 space-y-1">
                              {item.files.slice(0, 2).map((file, fileIdx) => (
                                <div key={fileIdx} className="text-xs text-muted-foreground truncate">
                                  {file.filename}
                                </div>
                              ))}
                              {item.files.length > 2 && (
                                <div className="text-xs text-muted-foreground italic">
                                  +{item.files.length - 2} more
                                </div>
                              )}
                            </div>
                          </div>
                        );
                      })}
                    </CardContent>
                  </Card>
                </div>
              )}
            </div>

            {/* Show Analysis Button */}
            {caseId && (
              <Button
                onClick={() => fetchCaseNerData(caseId)}
                className="w-full h-12 text-base"
              >
                <Brain className="h-5 w-5 mr-2" />
                Show AI Analysis
              </Button>
            )}
          </CardContent>
        </Card>

        {/* Results Section */}
        {showNerResults && caseNerData && (
          <div className="space-y-8">
            {/* Summary Section */}
            {caseNerData.summaries && caseNerData.summaries.length > 0 && (
              <div className="space-y-4">
                <div className="space-y-2">
                  <h2 className="font-serif text-3xl font-bold">Document Summary</h2>
                  <p className="text-muted-foreground">AI-generated extractive summary from Case: {caseNerData.case_id}</p>
                </div>

                {caseNerData.summaries.map((summaryItem, idx) => (
                  <Card key={idx} className="border-2">
                    <CardContent className="pt-6">
                      <div className="flex items-center justify-between mb-4">
                        <h3 className="font-semibold text-lg">{summaryItem.filename}</h3>
                        <Badge variant="secondary">Summary</Badge>
                      </div>
                      <div className="prose prose-sm max-w-none">
                        <pre className="whitespace-pre-wrap font-sans text-sm leading-relaxed bg-muted/30 p-4 rounded-lg">
                          {summaryItem.summary}
                        </pre>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            )}

            {/* Rhetorical Roles Section */}
            {caseNerData.rhetorical_roles && caseNerData.rhetorical_roles.length > 0 && (
              <div className="space-y-4">
                <div className="space-y-2">
                  <h2 className="font-serif text-3xl font-bold">Rhetorical Role Classification</h2>
                  <p className="text-muted-foreground">Sentences classified by legal function</p>
                </div>

                <Card>
                  <CardContent className="pt-6">
                    <div className="space-y-3">
                      {caseNerData.rhetorical_roles.slice(0, 50).map((item, idx) => {
                        const [sentence, role] = item;
                        const roleColors = {
                          'FACTS': 'bg-yellow-100 text-yellow-800 border-yellow-300',
                          'ARGUMENT': 'bg-orange-100 text-orange-800 border-orange-300',
                          'ANALYSIS': 'bg-blue-100 text-blue-800 border-blue-300',
                          'STATUTE': 'bg-green-100 text-green-800 border-green-300',
                          'JUDGEMENT': 'bg-pink-100 text-pink-800 border-pink-300',
                        };
                        const colorClass = roleColors[role] || 'bg-gray-100 text-gray-800';

                        return (
                          <div key={idx} className="flex gap-3 items-start">
                            <Badge className={`${colorClass} shrink-0 mt-1`}>{role}</Badge>
                            <p className="text-sm flex-1">{sentence}</p>
                          </div>
                        );
                      })}
                      {caseNerData.rhetorical_roles.length > 50 && (
                        <p className="text-sm text-muted-foreground italic text-center pt-2">
                          Showing first 50 of {caseNerData.rhetorical_roles.length} classified sentences
                        </p>
                      )}
                    </div>
                  </CardContent>
                </Card>
              </div>
            )}

            {/* NER Results Section */}
            <div className="space-y-4">
              <div className="space-y-2">
                <h2 className="font-serif text-3xl font-bold">Extracted Entities (NER)</h2>
                <p className="text-muted-foreground">Extracted entities from Case: {caseNerData.case_id}</p>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {/* Provisions */}
                {caseNerData.aggregated_entities?.provisions?.length > 0 && (
                  <Card>
                    <CardContent className="pt-6">
                      <h3 className="font-semibold mb-3">Legal Provisions</h3>
                      <div className="flex flex-wrap gap-2">
                        {caseNerData.aggregated_entities.provisions.map((item, idx) => (
                          <Badge key={idx} variant="outline">{item}</Badge>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}

                {/* Statutes */}
                {caseNerData.aggregated_entities?.statutes?.length > 0 && (
                  <Card>
                    <CardContent className="pt-6">
                      <h3 className="font-semibold mb-3">Statutes & Acts</h3>
                      <div className="flex flex-wrap gap-2">
                        {caseNerData.aggregated_entities.statutes.map((item, idx) => (
                          <Badge key={idx} variant="outline">{item}</Badge>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}

                {/* Judges */}
                {caseNerData.aggregated_entities?.judges?.length > 0 && (
                  <Card>
                    <CardContent className="pt-6">
                      <h3 className="font-semibold mb-3">Judges</h3>
                      <div className="flex flex-wrap gap-2">
                        {caseNerData.aggregated_entities.judges.map((item, idx) => (
                          <Badge key={idx} variant="secondary">{item}</Badge>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}

                {/* Lawyers */}
                {caseNerData.aggregated_entities?.lawyers?.length > 0 && (
                  <Card>
                    <CardContent className="pt-6">
                      <h3 className="font-semibold mb-3">Lawyers</h3>
                      <div className="flex flex-wrap gap-2">
                        {caseNerData.aggregated_entities.lawyers.map((item, idx) => (
                          <Badge key={idx} variant="secondary">{item}</Badge>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}

                {/* Courts */}
                {caseNerData.aggregated_entities?.courts?.length > 0 && (
                  <Card>
                    <CardContent className="pt-6">
                      <h3 className="font-semibold mb-3">Courts</h3>
                      <div className="flex flex-wrap gap-2">
                        {caseNerData.aggregated_entities.courts.map((item, idx) => (
                          <Badge key={idx} variant="outline">{item}</Badge>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}

                {/* Dates */}
                {caseNerData.aggregated_entities?.dates?.length > 0 && (
                  <Card>
                    <CardContent className="pt-6">
                      <h3 className="font-semibold mb-3">Important Dates</h3>
                      <div className="flex flex-wrap gap-2">
                        {caseNerData.aggregated_entities.dates.map((item, idx) => (
                          <Badge key={idx} variant="outline">{item}</Badge>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}

                {/* Petitioners */}
                {caseNerData.aggregated_entities?.petitioners?.length > 0 && (
                  <Card>
                    <CardContent className="pt-6">
                      <h3 className="font-semibold mb-3">Petitioners</h3>
                      <div className="flex flex-wrap gap-2">
                        {caseNerData.aggregated_entities.petitioners.map((item, idx) => (
                          <Badge key={idx} variant="secondary">{item}</Badge>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}

                {/* Respondents */}
                {caseNerData.aggregated_entities?.respondents?.length > 0 && (
                  <Card>
                    <CardContent className="pt-6">
                      <h3 className="font-semibold mb-3">Respondents</h3>
                      <div className="flex flex-wrap gap-2">
                        {caseNerData.aggregated_entities.respondents.map((item, idx) => (
                          <Badge key={idx} variant="secondary">{item}</Badge>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}

                {/* Witnesses */}
                {caseNerData.aggregated_entities?.witnesses?.length > 0 && (
                  <Card>
                    <CardContent className="pt-6">
                      <h3 className="font-semibold mb-3">Witnesses</h3>
                      <div className="flex flex-wrap gap-2">
                        {caseNerData.aggregated_entities.witnesses.map((item, idx) => (
                          <Badge key={idx} variant="secondary">{item}</Badge>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}

                {/* Other Persons */}
                {caseNerData.aggregated_entities?.other_person?.length > 0 && (
                  <Card>
                    <CardContent className="pt-6">
                      <h3 className="font-semibold mb-3">Other Persons</h3>
                      <div className="flex flex-wrap gap-2">
                        {caseNerData.aggregated_entities.other_person.map((item, idx) => (
                          <Badge key={idx} variant="secondary">{item}</Badge>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}

                {/* Locations (GPE) */}
                {caseNerData.aggregated_entities?.gpe?.length > 0 && (
                  <Card>
                    <CardContent className="pt-6">
                      <h3 className="font-semibold mb-3">Locations (GPE)</h3>
                      <div className="flex flex-wrap gap-2">
                        {caseNerData.aggregated_entities.gpe.map((item, idx) => (
                          <Badge key={idx} variant="outline">{item}</Badge>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}

                {/* Organizations */}
                {caseNerData.aggregated_entities?.org?.length > 0 && (
                  <Card>
                    <CardContent className="pt-6">
                      <h3 className="font-semibold mb-3">Organizations</h3>
                      <div className="flex flex-wrap gap-2">
                        {caseNerData.aggregated_entities.org.map((item, idx) => (
                          <Badge key={idx} variant="outline">{item}</Badge>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}

                {/* Precedents */}
                {caseNerData.aggregated_entities?.precedents?.length > 0 && (
                  <Card>
                    <CardContent className="pt-6">
                      <h3 className="font-semibold mb-3">Precedents / Citations</h3>
                      <div className="flex flex-wrap gap-2">
                        {caseNerData.aggregated_entities.precedents.map((item, idx) => (
                          <Badge key={idx} variant="outline">{item}</Badge>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}

                {/* Case Numbers */}
                {caseNerData.aggregated_entities?.case_numbers?.length > 0 && (
                  <Card>
                    <CardContent className="pt-6">
                      <h3 className="font-semibold mb-3">Extracted Case Numbers</h3>
                      <div className="flex flex-wrap gap-2">
                        {caseNerData.aggregated_entities.case_numbers.map((item, idx) => (
                          <Badge key={idx} variant="outline">{item}</Badge>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}
              </div>
            </div>
          </div>
        )}
      </div>
    </MainLayout>
  );
};

export default Analysis;