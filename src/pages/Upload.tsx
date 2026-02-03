import React from 'react';
import { useDropzone } from 'react-dropzone';
import { MainLayout } from "@/components/layout/MainLayout";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription } from "@/components/ui/dialog";
import { FileText, Upload as UploadIcon, Eye, Trash2, Download, Copy, CheckCircle, Clock, AlertCircle, Loader2, Search, Brain } from "lucide-react";

const Upload = () => {
  const [documents, setDocuments] = React.useState([]);
  const [uploading, setUploading] = React.useState(false);
  const [selectedDoc, setSelectedDoc] = React.useState(null);
  const [showResults, setShowResults] = React.useState(false);
  const [selectedFile, setSelectedFile] = React.useState(null);

  // Case ID state
  const [caseId, setCaseId] = React.useState('');
  const [caseSuggestions, setCaseSuggestions] = React.useState([]);
  const [showSuggestions, setShowSuggestions] = React.useState(false);
  const [selectedCase, setSelectedCase] = React.useState(null);

  // NER Results state
  const [caseNerData, setCaseNerData] = React.useState(null);
  const [showNerResults, setShowNerResults] = React.useState(false);

  // Fetch documents (GLOBAL VISIBILITY - all users see all documents)
  const fetchDocuments = React.useCallback(() => {
    const token = localStorage.getItem('token');
    fetch('/api/documents?page=1&limit=50', {
      headers: { 'Authorization': `Bearer ${token}` }
    })
      .then(res => res.json())
      .then(data => {
        // Handle new paginated response format
        if (data.documents && Array.isArray(data.documents)) {
          setDocuments(data.documents);
        } else if (Array.isArray(data)) {
          // Fallback for old format
          setDocuments(data);
        }
      })
      .catch(err => console.error("Failed to fetch documents:", err));
  }, []);

  React.useEffect(() => {
    fetchDocuments();
    const interval = setInterval(fetchDocuments, 5000);
    return () => clearInterval(interval);
  }, [fetchDocuments]);

  // Search cases for autocomplete
  const searchCases = async (query) => {
    if (query.length < 2) {
      setCaseSuggestions([]);
      return;
    }

    const token = localStorage.getItem('token');
    const response = await fetch(`/api/cases/search?q=${encodeURIComponent(query)}`, {
      headers: { 'Authorization': `Bearer ${token}` }
    });
    const cases = await response.json();
    setCaseSuggestions(cases);
    setShowSuggestions(true);
  };

  // Handle case ID input change
  const handleCaseIdChange = (e) => {
    const value = e.target.value;
    setCaseId(value);
    setSelectedCase(null);
    searchCases(value);
  };

  // Select case from suggestions
  const selectCase = (caseItem) => {
    setCaseId(caseItem.case_id);
    setSelectedCase(caseItem);
    setShowSuggestions(false);
  };

  // Fetch NER data for a case
  const fetchCaseNerData = async (caseIdToFetch) => {
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`/api/cases/${caseIdToFetch}`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const data = await response.json();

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

      setCaseNerData({ ...data, aggregated_entities: allEntities });
      setShowNerResults(true);
    } catch (error) {
      console.error('Failed to fetch case NER data:', error);
    }
  };

  // Delete document function
  const deleteDocument = async (docId) => {
    if (!confirm('Are you sure you want to delete this document?')) {
      return;
    }

    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`/api/documents/${docId}`, {
        method: 'DELETE',
        headers: { 'Authorization': `Bearer ${token}` }
      });

      if (response.ok) {
        // Refresh document list
        fetchDocuments();
        alert('Document deleted successfully!');
      } else {
        alert('Failed to delete document');
      }
    } catch (error) {
      console.error('Failed to delete document:', error);
      alert('Failed to delete document');
    }
  };

  // File selection handler
  const onDrop = React.useCallback((acceptedFiles) => {
    const file = acceptedFiles[0];
    if (file) {
      setSelectedFile(file);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg', '.tiff', '.bmp'],
      'application/pdf': ['.pdf']
    },
    maxFiles: 1
  });

  // Upload handler
  const handleUpload = async () => {
    if (!selectedFile || !caseId) {
      alert('Please select a file and enter Case ID');
      return;
    }

    setUploading(true);
    const formData = new FormData();
    formData.append('file', selectedFile);
    formData.append('case_id', caseId);

    try {
      const token = localStorage.getItem('token');
      const response = await fetch('/api/documents/upload', {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` },
        body: formData
      });

      if (response.ok) {
        setSelectedFile(null);
        fetchDocuments();
        alert('Document uploaded successfully! OCR and NER processing started...');
      } else {
        const error = await response.json();
        alert(`Upload failed: ${error.error}`);
      }
    } catch (error) {
      alert(`Upload failed: ${error.message}`);
    } finally {
      setUploading(false);
    }
  };

  // View OCR results
  const viewDocument = async (doc) => {
    const token = localStorage.getItem('token');
    const response = await fetch(`/api/documents/${doc._id}`, {
      headers: { 'Authorization': `Bearer ${token}` }
    });
    const fullDoc = await response.json();
    setSelectedDoc(fullDoc);
    setShowResults(true);
  };

  // Copy text to clipboard
  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text);
    alert('Text copied to clipboard!');
  };

  // Download text
  const downloadText = (text, filename) => {
    const blob = new Blob([text], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${filename}_ocr.txt`;
    a.click();
  };

  const getStatusBadge = (status) => {
    switch (status) {
      case 'completed':
        return <Badge className="bg-green-500/10 text-green-500 hover:bg-green-500/20"><CheckCircle className="h-3 w-3 mr-1" />Completed</Badge>;
      case 'processing':
        return <Badge className="bg-blue-500/10 text-blue-500 hover:bg-blue-500/20"><Loader2 className="h-3 w-3 mr-1 animate-spin" />Processing</Badge>;
      case 'failed':
        return <Badge className="bg-red-500/10 text-red-500 hover:bg-red-500/20"><AlertCircle className="h-3 w-3 mr-1" />Failed</Badge>;
      default:
        return <Badge className="bg-yellow-500/10 text-yellow-500 hover:bg-yellow-500/20"><Clock className="h-3 w-3 mr-1" />Pending</Badge>;
    }
  };

  const formatFileSize = (bytes) => {
    if (!bytes) return '0 KB';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
  };

  const formatDate = (dateString) => {
    if (!dateString) return '';
    return new Date(dateString).toLocaleString();
  };

  return (
    <MainLayout>
      <div className="space-y-8 animate-fade-in">
        {/* Header */}
        <div className="space-y-2">
          <span className="text-primary font-medium tracking-widest uppercase text-sm">OCR Processing</span>
          <h1 className="font-serif text-5xl font-bold text-foreground">DOCUMENT UPLOAD</h1>
          <p className="text-muted-foreground max-w-2xl text-lg">
            Upload legal documents for OCR text extraction and NER analysis.
          </p>
        </div>

        {/* Upload Section */}
        <Card className="border-2 border-border/50">
          <CardContent className="p-8 space-y-6">
            {/* File Upload Dropzone */}
            <div>
              <Label className="text-base font-semibold mb-3 block">Select Document</Label>
              <div
                {...getRootProps()}
                className={`cursor-pointer border-2 border-dashed rounded-lg p-12 text-center transition-colors ${isDragActive ? 'border-primary bg-primary/5' : 'border-border/50 hover:border-primary/50'
                  }`}
              >
                <input {...getInputProps()} />
                <div className="mx-auto w-16 h-16 rounded-full bg-primary/10 flex items-center justify-center mb-4">
                  <UploadIcon className="h-8 w-8 text-primary" />
                </div>
                <p className="text-lg font-semibold text-foreground">
                  {selectedFile ? selectedFile.name : (isDragActive ? 'Drop file here' : 'Drag & drop or click to upload')}
                </p>
                <p className="text-sm text-muted-foreground mt-1">
                  Supported: PDF, PNG, JPG, JPEG, TIFF, BMP
                </p>
              </div>
            </div>

            {/* Case ID Input */}
            <div className="relative">
              <Label className="text-base font-semibold mb-3 block">
                Case ID <span className="text-destructive">*</span>
              </Label>
              <div className="relative">
                <Input
                  placeholder="e.g., CRL.M.C. 1234/2024"
                  value={caseId}
                  onChange={handleCaseIdChange}
                  onFocus={() => caseId.length >= 2 && setShowSuggestions(true)}
                  onBlur={() => setTimeout(() => setShowSuggestions(false), 200)}
                  className="text-base pr-10"
                />
                <Search className="absolute right-3 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground" />
              </div>

              {/* Autocomplete Suggestions */}
              {showSuggestions && caseSuggestions.length > 0 && (
                <Card className="absolute z-10 w-full mt-2 max-h-64 overflow-y-auto shadow-lg">
                  <CardContent className="p-2">
                    {caseSuggestions.map((caseItem) => (
                      <div
                        key={caseItem._id}
                        onClick={() => selectCase(caseItem)}
                        className="p-3 hover:bg-accent rounded-lg cursor-pointer transition-colors"
                      >
                        <div className="font-semibold text-foreground">{caseItem.case_id}</div>
                        <div className="text-sm text-muted-foreground">
                          {caseItem.case_name || `${caseItem.petitioner} vs ${caseItem.respondent}`}
                        </div>
                        {caseItem.court && (
                          <div className="text-xs text-muted-foreground mt-1">{caseItem.court}</div>
                        )}
                      </div>
                    ))}
                  </CardContent>
                </Card>
              )}

              {/* Selected Case Info */}
              {selectedCase && (
                <div className="mt-3 p-3 bg-primary/5 rounded-lg border border-primary/20">
                  <div className="text-sm">
                    <div className="font-semibold text-primary">{selectedCase.case_id}</div>
                    <div className="text-muted-foreground">{selectedCase.case_name}</div>
                  </div>
                </div>
              )}
            </div>

            {/* Upload Button */}
            <Button
              onClick={handleUpload}
              disabled={!selectedFile || !caseId || uploading}
              className="w-full h-12 text-base"
            >
              {uploading ? (
                <>
                  <Loader2 className="h-5 w-5 mr-2 animate-spin" />
                  Uploading & Processing...
                </>
              ) : (
                <>
                  <UploadIcon className="h-5 w-5 mr-2" />
                  Upload Document
                </>
              )}
            </Button>
          </CardContent>
        </Card>

        {/* Documents List */}
        <div className="space-y-4">
          <h2 className="text-2xl font-bold">Uploaded Documents</h2>
          {documents.length === 0 ? (
            <Card>
              <CardContent className="p-12 text-center text-muted-foreground">
                No documents uploaded yet. Upload your first document above!
              </CardContent>
            </Card>
          ) : (
            <div className="grid gap-4">
              {documents.map((doc) => (
                <Card key={doc._id} className="hover:shadow-md transition-shadow">
                  <CardContent className="p-6">
                    <div className="flex items-center gap-4">
                      <div className="rounded-lg bg-primary/10 p-3">
                        <FileText className="h-6 w-6 text-primary" />
                      </div>
                      <div className="flex-1 min-w-0">
                        <p className="font-semibold text-foreground truncate">{doc.original_filename}</p>
                        <div className="flex items-center gap-3 text-sm text-muted-foreground mt-1">
                          <span>{formatFileSize(doc.file_size)}</span>
                          <span>•</span>
                          <span>Case: {doc.case_id}</span>
                          <span>•</span>
                          <span>{formatDate(doc.uploaded_at)}</span>
                        </div>
                      </div>
                      <div className="flex items-center gap-2">
                        {getStatusBadge(doc.ocr_status)}
                        {doc.ocr_status === 'completed' && (
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => viewDocument(doc)}
                          >
                            <Eye className="h-4 w-4 mr-2" />
                            View Text
                          </Button>
                        )}
                        {/* Delete button - only for admin/super_owner */}
                        {(() => {
                          const user = JSON.parse(localStorage.getItem('user') || '{}');
                          const isAdmin = user.role === 'admin' || user.role === 'super_owner';
                          return isAdmin ? (
                            <Button
                              size="sm"
                              variant="ghost"
                              onClick={() => deleteDocument(doc._id)}
                            >
                              <Trash2 className="h-4 w-4 text-destructive" />
                            </Button>
                          ) : null;
                        })()}
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </div>

        {/* NER Results removed - available in AI Analysis page */}
        {false && (
          <div className="space-y-4">
            <div className="space-y-2">
              <h2 className="font-serif text-3xl font-bold">AI Analysis Results</h2>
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
        )}

        {/* OCR Results Dialog */}
        <Dialog open={showResults} onOpenChange={setShowResults}>
          <DialogContent className="max-w-4xl max-h-[80vh] overflow-y-auto">
            <DialogHeader>
              <DialogTitle>OCR Results - {selectedDoc?.original_filename}</DialogTitle>
              <DialogDescription>
                View extracted text and processing details from OCR analysis
              </DialogDescription>
            </DialogHeader>
            {selectedDoc && (
              <div className="space-y-4">
                {/* Confidence Score */}
                <div className="flex items-center justify-between p-4 bg-muted rounded-lg">
                  <span className="text-sm font-medium">Confidence Score:</span>
                  <Badge variant="secondary">
                    {(selectedDoc.ocr_result?.confidence * 100 || 0).toFixed(1)}%
                  </Badge>
                </div>

                {/* Extracted Text */}
                <div className="space-y-2">
                  <div className="flex items-center justify-between">
                    <h3 className="font-semibold">Extracted Text</h3>
                    <div className="flex gap-2">
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => copyToClipboard(selectedDoc.ocr_result?.text)}
                      >
                        <Copy className="h-4 w-4 mr-2" />
                        Copy
                      </Button>
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => downloadText(selectedDoc.ocr_result?.text, selectedDoc.original_filename)}
                      >
                        <Download className="h-4 w-4 mr-2" />
                        Download
                      </Button>
                    </div>
                  </div>
                  <Card>
                    <CardContent className="p-4">
                      <pre className="whitespace-pre-wrap text-sm font-mono max-h-96 overflow-y-auto">
                        {selectedDoc.ocr_result?.text || 'No text extracted'}
                      </pre>
                    </CardContent>
                  </Card>
                </div>

                {/* Metadata */}
                {selectedDoc.ocr_result?.metadata && (
                  <div className="space-y-2">
                    <h3 className="font-semibold">Processing Details</h3>
                    <Card>
                      <CardContent className="p-4 space-y-2 text-sm">
                        <div className="flex justify-between">
                          <span className="text-muted-foreground">Model:</span>
                          <span className="font-medium">{selectedDoc.ocr_result?.metadata?.model_name} v{selectedDoc.ocr_result?.metadata?.model_version}</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-muted-foreground">Processing Time:</span>
                          <span className="font-medium">{selectedDoc.ocr_result?.metadata?.processing_time?.toFixed(2)}s</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-muted-foreground">Word Count:</span>
                          <span className="font-medium">{selectedDoc.ocr_result?.metadata?.word_count}</span>
                        </div>
                      </CardContent>
                    </Card>
                  </div>
                )}
              </div>
            )}
          </DialogContent>
        </Dialog>
      </div>
    </MainLayout>
  );
};

export default Upload;