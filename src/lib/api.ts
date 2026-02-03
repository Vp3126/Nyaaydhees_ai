
export const getDashboardStats = async () => {
    const res = await fetch('/api/stats');
    if (!res.ok) throw new Error('Failed to fetch stats');
    return res.json();
};

export const getCases = async () => {
    const res = await fetch('/api/cases');
    if (!res.ok) throw new Error('Failed to fetch cases');
    return res.json();
};

export const getDocuments = async () => {
    const res = await fetch('/api/documents');
    if (!res.ok) throw new Error('Failed to fetch documents');
    return res.json();
};

export const getAnalysis = async () => {
    const res = await fetch('/api/analysis');
    if (!res.ok) throw new Error('Failed to fetch analysis');
    return res.json();
};
