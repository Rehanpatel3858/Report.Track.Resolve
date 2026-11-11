import { useState, useEffect } from 'react';
import { API_BASE_URL } from '../api/config';

export default function AdminHelpManager() {
  const [departments, setDepartments] = useState([]);
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [successMsg, setSuccessMsg] = useState('');

  // Tab: 'DOCS', 'DEPTS', or 'KNOWLEDGE'
  const [subTab, setSubTab] = useState('DOCS');
  
  // Filter & Search states
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedDeptFilter, setSelectedDeptFilter] = useState('ALL');
  const [selectedStatusFilter, setSelectedStatusFilter] = useState('ALL');

  // PDF Upload & AI Knowledge Base States
  const [isUploadingPdf, setIsUploadingPdf] = useState(false);
  const [pdfFile, setPdfFile] = useState(null);
  const [pdfUploadData, setPdfUploadData] = useState({
    department_id: 'HELP-ADV',
    title: '',
    title_mr: '',
    category: 'Policy / Notification',
    issuing_authority: 'Mira Bhayandar Municipal Corporation',
    official_url: '',
    language: 'English'
  });

  // Chunks Inspection Modal States
  const [isChunksModalOpen, setIsChunksModalOpen] = useState(false);
  const [chunksLoading, setChunksLoading] = useState(false);
  const [inspectedDoc, setInspectedDoc] = useState(null);
  const [inspectedChunks, setInspectedChunks] = useState([]);

  // Document Modal States
  const [isDocModalOpen, setIsDocModalOpen] = useState(false);
  const [editingDoc, setEditingDoc] = useState(null);
  const [docFormData, setDocFormData] = useState({
    departmentId: '',
    title: '',
    title_mr: '',
    description: '',
    description_mr: '',
    category: 'Policy / Notification',
    officialUrl: '',
    documentType: 'PDF',
    language: 'English',
    issuingAuthority: 'Mira Bhayandar Municipal Corporation',
    publicationDate: new Date().toISOString().split('T')[0],
    lastVerifiedDate: new Date().toISOString().split('T')[0],
    status: 'Active',
    relatedComplaintCategories: ''
  });

  // Department Modal States
  const [isDeptModalOpen, setIsDeptModalOpen] = useState(false);
  const [editingDept, setEditingDept] = useState(null);
  const [deptFormData, setDeptFormData] = useState({
    name: '',
    name_mr: '',
    code: '',
    icon: '🏛️',
    description: '',
    description_mr: '',
    officialWebsiteUrl: '',
    topics: ''
  });

  const getAdminHeaders = () => {
    const token = localStorage.getItem('token') || 'admin-token';
    return {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    };
  };

  const loadData = async () => {
    setLoading(true);
    setError('');
    try {
      const headers = getAdminHeaders();
      const [deptRes, docsRes] = await Promise.all([
        fetch(`${API_BASE_URL}/api/help/admin/all-departments`, { headers }),
        fetch(`${API_BASE_URL}/api/help/documents`)
      ]);

      if (!deptRes.ok || !docsRes.ok) {
        throw new Error('Failed to fetch admin Help Centre data');
      }

      const depts = await deptRes.json();
      const docs = await docsRes.json();
      setDepartments(depts);
      setDocuments(docs);
      if (depts.length > 0 && !docFormData.departmentId) {
        setDocFormData(prev => ({ ...prev, departmentId: depts[0].id }));
      }
    } catch (err) {
      console.error(err);
      setError('Unable to load Help Centre items from the server.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const showNotification = (msg) => {
    setSuccessMsg(msg);
    setTimeout(() => setSuccessMsg(''), 4000);
  };

  // Open Doc Modal
  const handleOpenDocModal = (doc = null) => {
    if (doc) {
      setEditingDoc(doc);
      setDocFormData({
        departmentId: doc.departmentId,
        title: doc.title,
        title_mr: doc.title_mr || '',
        description: doc.description || '',
        description_mr: doc.description_mr || '',
        category: doc.category || 'Policy / Notification',
        officialUrl: doc.officialUrl,
        documentType: doc.documentType || 'PDF',
        language: doc.language || 'English',
        issuingAuthority: doc.issuingAuthority || 'Mira Bhayandar Municipal Corporation',
        publicationDate: doc.publicationDate || '',
        lastVerifiedDate: doc.lastVerifiedDate || new Date().toISOString().split('T')[0],
        status: doc.status || 'Active',
        relatedComplaintCategories: (doc.relatedComplaintCategories || []).join(', ')
      });
    } else {
      setEditingDoc(null);
      setDocFormData({
        departmentId: departments[0]?.id || 'HELP-ADV',
        title: '',
        title_mr: '',
        description: '',
        description_mr: '',
        category: 'Policy / Notification',
        officialUrl: '',
        documentType: 'PDF',
        language: 'English',
        issuingAuthority: 'Mira Bhayandar Municipal Corporation',
        publicationDate: new Date().toISOString().split('T')[0],
        lastVerifiedDate: new Date().toISOString().split('T')[0],
        status: 'Active',
        relatedComplaintCategories: ''
      });
    }
    setIsDocModalOpen(true);
  };

  // Submit Doc
  const handleSaveDoc = async (e) => {
    e.preventDefault();
    if (!docFormData.title.trim() || !docFormData.officialUrl.trim()) {
      alert('Please fill in Document Title and Official URL.');
      return;
    }

    const payload = {
      ...docFormData,
      relatedComplaintCategories: docFormData.relatedComplaintCategories
        .split(',')
        .map(s => s.trim())
        .filter(Boolean)
    };

    try {
      const headers = getAdminHeaders();
      let res;
      if (editingDoc) {
        res = await fetch(`${API_BASE_URL}/api/help/admin/documents/${editingDoc.documentId}`, {
          method: 'PUT',
          headers,
          body: JSON.stringify(payload)
        });
      } else {
        res = await fetch(`${API_BASE_URL}/api/help/admin/documents`, {
          method: 'POST',
          headers,
          body: JSON.stringify(payload)
        });
      }

      if (!res.ok) throw new Error('Failed to save document');
      setIsDocModalOpen(false);
      showNotification(editingDoc ? 'Document successfully updated!' : 'New official document added to repository!');
      loadData();
    } catch (err) {
      alert(`Error saving document: ${err.message}`);
    }
  };

  // Delete Doc
  const handleDeleteDoc = async (docId) => {
    if (!window.confirm(`Are you sure you want to permanently remove document ${docId}?`)) {
      return;
    }
    try {
      const headers = getAdminHeaders();
      const res = await fetch(`${API_BASE_URL}/api/help/admin/documents/${docId}`, {
        method: 'DELETE',
        headers
      });
      if (!res.ok) throw new Error('Failed to delete document');
      showNotification(`Document ${docId} deleted.`);
      loadData();
    } catch (err) {
      alert(`Error deleting document: ${err.message}`);
    }
  };

  // Toggle Doc Status (Active <-> Archived)
  const handleToggleDocStatus = async (doc) => {
    const newStatus = doc.status === 'Active' ? 'Archived' : 'Active';
    try {
      const headers = getAdminHeaders();
      const res = await fetch(`${API_BASE_URL}/api/help/admin/documents/${doc.documentId}`, {
        method: 'PUT',
        headers,
        body: JSON.stringify({ status: newStatus })
      });
      if (!res.ok) throw new Error('Failed to update status');
      showNotification(`Status updated to ${newStatus}`);
      loadData();
    } catch (err) {
      alert(`Error: ${err.message}`);
    }
  };

  // Upload PDF to Knowledge Base
  const handleUploadPdf = async (e) => {
    e.preventDefault();
    if (!pdfFile) {
      alert('Please select an official PDF file.');
      return;
    }
    if (!pdfUploadData.title.trim()) {
      alert('Please enter a document title.');
      return;
    }

    setIsUploadingPdf(true);
    try {
      const token = localStorage.getItem('token') || 'admin-token';
      const formData = new FormData();
      formData.append('file', pdfFile);
      formData.append('department_id', pdfUploadData.department_id);
      formData.append('title', pdfUploadData.title);
      formData.append('title_mr', pdfUploadData.title_mr || '');
      formData.append('category', pdfUploadData.category);
      formData.append('issuing_authority', pdfUploadData.issuing_authority);
      formData.append('official_url', pdfUploadData.official_url || '');
      formData.append('language', pdfUploadData.language);

      const res = await fetch(`${API_BASE_URL}/api/help/admin/upload-pdf`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`
        },
        body: formData
      });

      if (!res.ok) {
        const errJson = await res.json().catch(() => ({}));
        throw new Error(errJson.detail || 'PDF processing and chunking failed');
      }

      const resData = await res.json();
      showNotification(`Document processed! Extracted ${resData.chunksCount} chunks with AI summary. Status: Pending Verification.`);
      setPdfFile(null);
      setPdfUploadData(prev => ({ ...prev, title: '', title_mr: '', official_url: '' }));
      loadData();
    } catch (err) {
      alert(`Error uploading PDF: ${err.message}`);
    } finally {
      setIsUploadingPdf(false);
    }
  };

  // Generate / Regenerate AI Summary
  const handleGenerateSummary = async (docId) => {
    try {
      const headers = getAdminHeaders();
      const res = await fetch(`${API_BASE_URL}/api/help/admin/documents/${docId}/generate-summary`, {
        method: 'POST',
        headers
      });
      if (!res.ok) throw new Error('Failed to generate summary');
      showNotification(`AI summary generated for ${docId}!`);
      loadData();
    } catch (err) {
      alert(`Error: ${err.message}`);
    }
  };

  // Toggle Verification Gate
  const handleToggleVerification = async (doc) => {
    const nextStatus = doc.verificationStatus === 'Verified' ? 'Pending Verification' : 'Verified';
    try {
      const headers = getAdminHeaders();
      const res = await fetch(`${API_BASE_URL}/api/help/admin/documents/${doc.documentId}/verify`, {
        method: 'POST',
        headers,
        body: JSON.stringify({
          verificationStatus: nextStatus,
          notes: `Updated by administrator on ${new Date().toISOString()}`
        })
      });
      if (!res.ok) throw new Error('Failed to update verification status');
      showNotification(`Document ${doc.documentId} verification set to: ${nextStatus}`);
      loadData();
    } catch (err) {
      alert(`Error: ${err.message}`);
    }
  };

  // View Chunks Modal
  const handleViewChunks = async (doc) => {
    setInspectedDoc(doc);
    setIsChunksModalOpen(true);
    setChunksLoading(true);
    try {
      const headers = getAdminHeaders();
      const res = await fetch(`${API_BASE_URL}/api/help/admin/documents/${doc.documentId}/chunks`, { headers });
      if (!res.ok) throw new Error('Failed to load chunks');
      const data = await res.json();
      setInspectedChunks(data);
    } catch (err) {
      console.error(err);
      setInspectedChunks([]);
    } finally {
      setChunksLoading(false);
    }
  };

  // Open Dept Modal
  const handleOpenDeptModal = (dept = null) => {
    if (dept) {
      setEditingDept(dept);
      setDeptFormData({
        name: dept.name,
        name_mr: dept.name_mr || '',
        code: dept.code,
        icon: dept.icon || '🏛️',
        description: dept.description || '',
        description_mr: dept.description_mr || '',
        officialWebsiteUrl: dept.officialWebsiteUrl || '',
        topics: (dept.topics || []).join(', ')
      });
    } else {
      setEditingDept(null);
      setDeptFormData({
        name: '',
        name_mr: '',
        code: '',
        icon: '🏛️',
        description: '',
        description_mr: '',
        officialWebsiteUrl: 'https://mbmc.gov.in',
        topics: ''
      });
    }
    setIsDeptModalOpen(true);
  };

  // Submit Dept
  const handleSaveDept = async (e) => {
    e.preventDefault();
    if (!deptFormData.name.trim() || !deptFormData.code.trim()) {
      alert('Please fill in Department Name and Code.');
      return;
    }

    const payload = {
      ...deptFormData,
      topics: deptFormData.topics.split(',').map(s => s.trim()).filter(Boolean)
    };

    try {
      const headers = getAdminHeaders();
      let res;
      if (editingDept) {
        res = await fetch(`${API_BASE_URL}/api/help/admin/departments/${editingDept.id}`, {
          method: 'PUT',
          headers,
          body: JSON.stringify(payload)
        });
      } else {
        res = await fetch(`${API_BASE_URL}/api/help/admin/departments`, {
          method: 'POST',
          headers,
          body: JSON.stringify(payload)
        });
      }

      if (!res.ok) throw new Error('Failed to save department');
      setIsDeptModalOpen(false);
      showNotification(editingDept ? 'Department updated!' : 'New municipal department added!');
      loadData();
    } catch (err) {
      alert(`Error saving department: ${err.message}`);
    }
  };

  // Delete Dept
  const handleDeleteDept = async (deptId) => {
    if (!window.confirm(`Are you sure you want to remove department ${deptId}?`)) {
      return;
    }
    try {
      const headers = getAdminHeaders();
      const res = await fetch(`${API_BASE_URL}/api/help/admin/departments/${deptId}`, {
        method: 'DELETE',
        headers
      });
      if (!res.ok) throw new Error('Failed to delete department');
      showNotification(`Department ${deptId} removed.`);
      loadData();
    } catch (err) {
      alert(`Error deleting department: ${err.message}`);
    }
  };

  // Filtered documents
  const filteredDocs = documents.filter(doc => {
    if (selectedDeptFilter !== 'ALL' && doc.departmentId !== selectedDeptFilter) return false;
    if (selectedStatusFilter !== 'ALL' && doc.status !== selectedStatusFilter) return false;
    if (searchQuery.trim()) {
      const q = searchQuery.toLowerCase();
      const match = doc.title.toLowerCase().includes(q) ||
        doc.departmentName.toLowerCase().includes(q) ||
        doc.issuingAuthority.toLowerCase().includes(q) ||
        doc.documentId.toLowerCase().includes(q);
      if (!match) return false;
    }
    return true;
  });

  const activeCount = documents.filter(d => d.status === 'Active').length;
  const archivedCount = documents.filter(d => d.status === 'Archived').length;

  return (
    <div className="space-y-6">
      {/* Top Controls & Stats */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 pb-5">
          <div>
            <h2 className="text-xl font-bold text-slate-900 flex items-center gap-2">
              <span>📚</span> Manage Help Centre & Official Regulations
            </h2>
            <p className="text-xs text-slate-500 mt-1">
              Maintain municipal circulars, Acts, Gazettes, URLs, and grievance category mappings.
            </p>
          </div>

          <div className="flex flex-wrap gap-2">
            <button
              onClick={() => {
                setSubTab('KNOWLEDGE');
                window.scrollTo({ top: 300, behavior: 'smooth' });
              }}
              className="px-4 py-2 bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-700 hover:to-indigo-700 text-white font-bold text-xs rounded-xl shadow-sm transition-all flex items-center gap-1.5"
            >
              <span>🧠 + Upload PDF to AI</span>
            </button>
            <button
              onClick={() => handleOpenDocModal()}
              className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs rounded-xl shadow-sm transition-all flex items-center gap-1.5"
            >
              <span>+ Add Document URL</span>
            </button>
            <button
              onClick={() => handleOpenDeptModal()}
              className="px-3.5 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold text-xs rounded-xl border border-slate-200 transition-all flex items-center gap-1.5"
            >
              <span>+ Add Department</span>
            </button>
          </div>
        </div>

        {/* Success toast */}
        {successMsg && (
          <div className="mt-4 p-3 bg-emerald-50 border border-emerald-200 text-emerald-800 rounded-lg text-xs font-semibold flex items-center gap-2">
            <span>✓</span> {successMsg}
          </div>
        )}

        {/* Stats Row */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mt-5">
          <div className="bg-slate-50 border border-slate-200 rounded-xl p-3.5">
            <span className="text-[11px] font-semibold text-slate-500 uppercase block">Total Documents</span>
            <span className="text-2xl font-bold text-slate-900">{documents.length}</span>
          </div>
          <div className="bg-purple-50 border border-purple-200 rounded-xl p-3.5">
            <span className="text-[11px] font-semibold text-purple-700 uppercase block">AI Vector Chunks</span>
            <span className="text-2xl font-bold text-purple-800">
              {documents.reduce((acc, d) => acc + (d.chunksCount || 0), 0)}
            </span>
          </div>
          <div className="bg-emerald-50 border border-emerald-200 rounded-xl p-3.5">
            <span className="text-[11px] font-semibold text-emerald-700 uppercase block">Approved / Verified</span>
            <span className="text-2xl font-bold text-emerald-800">
              {documents.filter(d => d.verificationStatus === 'Verified').length}
            </span>
          </div>
          <div className="bg-blue-50 border border-blue-200 rounded-xl p-3.5">
            <span className="text-[11px] font-semibold text-blue-700 uppercase block">Departments</span>
            <span className="text-2xl font-bold text-blue-800">{departments.length}</span>
          </div>
        </div>
      </div>

      {/* Tabs Switcher: Documents vs AI Knowledge Base vs Departments */}
      <div className="flex border-b border-slate-200 gap-4">
        <button
          onClick={() => setSubTab('DOCS')}
          className={`pb-3 text-sm font-bold border-b-2 transition-all flex items-center gap-2 ${
            subTab === 'DOCS'
              ? 'border-blue-600 text-blue-600'
              : 'border-transparent text-slate-500 hover:text-slate-800'
          }`}
        >
          <span>📑 Official Documents ({documents.length})</span>
        </button>
        <button
          onClick={() => setSubTab('KNOWLEDGE')}
          className={`pb-3 text-sm font-bold border-b-2 transition-all flex items-center gap-2 ${
            subTab === 'KNOWLEDGE'
              ? 'border-purple-600 text-purple-600'
              : 'border-transparent text-slate-500 hover:text-slate-800'
          }`}
        >
          <span>🧠 Manage AI Knowledge Base ({documents.filter(d => (d.chunksCount || 0) > 0).length})</span>
        </button>
        <button
          onClick={() => setSubTab('DEPTS')}
          className={`pb-3 text-sm font-bold border-b-2 transition-all flex items-center gap-2 ${
            subTab === 'DEPTS'
              ? 'border-blue-600 text-blue-600'
              : 'border-transparent text-slate-500 hover:text-slate-800'
          }`}
        >
          <span>🏢 Municipal Departments ({departments.length})</span>
        </button>
      </div>

      {/* SUB-VIEW 1: DOCUMENTS TABLE */}
      {subTab === 'DOCS' && (
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
          {/* Filters Bar */}
          <div className="p-4 bg-slate-50 border-b border-slate-200 flex flex-col md:flex-row items-center justify-between gap-3">
            <div className="relative w-full md:w-72">
              <input
                type="text"
                placeholder="Search documents, authority, ID..."
                value={searchQuery}
                onChange={e => setSearchQuery(e.target.value)}
                className="w-full pl-8 pr-3 py-1.5 text-xs rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white"
              />
              <span className="absolute left-2.5 top-2 text-slate-400 text-xs">🔍</span>
            </div>

            <div className="flex items-center gap-3 w-full md:w-auto">
              <select
                value={selectedDeptFilter}
                onChange={e => setSelectedDeptFilter(e.target.value)}
                className="text-xs border border-slate-300 rounded-lg px-2.5 py-1.5 bg-white font-medium"
              >
                <option value="ALL">All Departments</option>
                {departments.map(d => (
                  <option key={d.id} value={d.id}>{d.name}</option>
                ))}
              </select>

              <select
                value={selectedStatusFilter}
                onChange={e => setSelectedStatusFilter(e.target.value)}
                className="text-xs border border-slate-300 rounded-lg px-2.5 py-1.5 bg-white font-medium"
              >
                <option value="ALL">All Status</option>
                <option value="Active">Active</option>
                <option value="Archived">Archived</option>
              </select>
            </div>
          </div>

          {/* Table */}
          {loading ? (
            <div className="p-8 text-center text-slate-500 animate-pulse">Loading documents...</div>
          ) : filteredDocs.length === 0 ? (
            <div className="p-8 text-center text-slate-500">No documents match the filter.</div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs text-slate-700">
                <thead className="bg-slate-100 text-slate-600 uppercase font-semibold text-[10px] tracking-wider">
                  <tr>
                    <th className="px-4 py-3">ID / Title</th>
                    <th className="px-4 py-3">Department</th>
                    <th className="px-4 py-3">Category</th>
                    <th className="px-4 py-3">AI Chunks</th>
                    <th className="px-4 py-3">Approval Gate</th>
                    <th className="px-4 py-3">Status</th>
                    <th className="px-4 py-3 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {filteredDocs.map((doc) => (
                    <tr key={doc.documentId} className="hover:bg-slate-50/70 transition-colors">
                      <td className="px-4 py-3 max-w-xs">
                        <div className="font-mono text-[10px] text-blue-600 font-bold">{doc.documentId}</div>
                        <div className="font-semibold text-slate-900 line-clamp-2">{doc.title}</div>
                        <a
                          href={doc.officialUrl}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-[10px] text-slate-400 hover:text-blue-600 underline truncate block mt-0.5"
                        >
                          {doc.officialUrl}
                        </a>
                      </td>
                      <td className="px-4 py-3 whitespace-nowrap">
                        <span className="font-medium text-slate-800">{doc.departmentName}</span>
                      </td>
                      <td className="px-4 py-3 whitespace-nowrap">
                        <span className="px-2 py-0.5 rounded text-[10px] bg-slate-100 font-semibold text-slate-700">
                          {doc.category}
                        </span>
                      </td>
                      <td className="px-4 py-3 whitespace-nowrap">
                        {doc.chunksCount > 0 ? (
                          <button
                            onClick={() => handleViewChunks(doc)}
                            className="px-2 py-0.5 rounded text-[10px] font-bold bg-purple-100 text-purple-800 hover:bg-purple-200 transition-colors"
                          >
                            🧠 {doc.chunksCount} chunks
                          </button>
                        ) : (
                          <span className="text-[10px] text-slate-400 italic">No chunks</span>
                        )}
                      </td>
                      <td className="px-4 py-3 whitespace-nowrap">
                        <button
                          onClick={() => handleToggleVerification(doc)}
                          className={`px-2 py-0.5 rounded text-[10px] font-bold cursor-pointer transition-colors ${
                            doc.verificationStatus === 'Verified'
                              ? 'bg-emerald-100 text-emerald-800 hover:bg-emerald-200'
                              : 'bg-amber-100 text-amber-800 hover:bg-amber-200'
                          }`}
                          title="Click to toggle citizen publication approval"
                        >
                          {doc.verificationStatus === 'Verified' ? '✓ Verified' : '⏳ Pending'}
                        </button>
                      </td>
                      <td className="px-4 py-3 whitespace-nowrap">
                        <button
                          onClick={() => handleToggleDocStatus(doc)}
                          className={`px-2 py-0.5 rounded text-[10px] font-bold cursor-pointer transition-colors ${
                            doc.status === 'Active'
                              ? 'bg-emerald-100 text-emerald-800 hover:bg-emerald-200'
                              : 'bg-amber-100 text-amber-800 hover:bg-amber-200'
                          }`}
                          title="Click to toggle status"
                        >
                          {doc.status} ↺
                        </button>
                      </td>
                      <td className="px-4 py-3 text-right whitespace-nowrap space-x-1.5">
                        <button
                          onClick={() => handleGenerateSummary(doc.documentId)}
                          className="px-2 py-1 bg-purple-50 hover:bg-purple-100 text-purple-700 font-semibold rounded text-[11px] transition-colors"
                          title="Trigger AI Summary Generation"
                        >
                          AI Summary
                        </button>
                        <button
                          onClick={() => handleOpenDocModal(doc)}
                          className="px-2 py-1 bg-slate-100 hover:bg-blue-50 text-slate-700 hover:text-blue-700 font-semibold rounded text-[11px] transition-colors"
                        >
                          Edit
                        </button>
                        <button
                          onClick={() => handleDeleteDoc(doc.documentId)}
                          className="px-2 py-1 bg-red-50 hover:bg-red-100 text-red-600 font-semibold rounded text-[11px] transition-colors"
                        >
                          Delete
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {/* SUB-VIEW: AI KNOWLEDGE BASE & PDF INGESTION */}
      {subTab === 'KNOWLEDGE' && (
        <div className="space-y-6">
          {/* PDF Upload Card */}
          <div className="bg-gradient-to-br from-slate-900 via-indigo-950 to-purple-950 text-white rounded-2xl p-6 sm:p-8 shadow-xl border border-purple-500/30">
            <div className="max-w-3xl mb-6">
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-purple-500/20 text-purple-300 border border-purple-400/30 text-xs font-semibold uppercase tracking-wider mb-2">
                ⚡ Automated RAG Pipeline
              </div>
              <h3 className="text-2xl font-black tracking-tight mb-2">
                Ingest Official Government PDF into Vector Knowledge Base
              </h3>
              <p className="text-purple-200/80 text-xs sm:text-sm leading-relaxed">
                Upload authentic municipal PDFs (gazettes, circulars, Acts, guidelines). CivicResolve will extract page-by-page text, generate semantic chunks with exact page citations, run Gemini AI summary extraction, and place the document in a verified approval queue.
              </p>
            </div>

            <form onSubmit={handleUploadPdf} className="bg-slate-900/80 backdrop-blur-md rounded-xl p-5 border border-purple-400/20 space-y-4 text-xs">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block font-semibold text-purple-200 mb-1">Target Department *</label>
                  <select
                    value={pdfUploadData.department_id}
                    onChange={e => setPdfUploadData({ ...pdfUploadData, department_id: e.target.value })}
                    className="w-full p-2.5 rounded-lg bg-slate-800 border border-slate-700 text-white focus:ring-2 focus:ring-purple-400"
                    required
                  >
                    {departments.map(d => (
                      <option key={d.id} value={d.id}>{d.name} ({d.code})</option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block font-semibold text-purple-200 mb-1">Document Category *</label>
                  <select
                    value={pdfUploadData.category}
                    onChange={e => setPdfUploadData({ ...pdfUploadData, category: e.target.value })}
                    className="w-full p-2.5 rounded-lg bg-slate-800 border border-slate-700 text-white focus:ring-2 focus:ring-purple-400"
                  >
                    <option value="Policy / Notification">Policy / Notification</option>
                    <option value="Act / Rules">Act / Rules</option>
                    <option value="Circular">Circular</option>
                    <option value="Guidelines">Guidelines</option>
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block font-semibold text-purple-200 mb-1">Document Title (English) *</label>
                  <input
                    type="text"
                    value={pdfUploadData.title}
                    onChange={e => setPdfUploadData({ ...pdfUploadData, title: e.target.value })}
                    placeholder="e.g. MBMC Sky Sign & Hoarding Policy 2026"
                    className="w-full p-2.5 rounded-lg bg-slate-800 border border-slate-700 text-white placeholder-slate-400 focus:ring-2 focus:ring-purple-400"
                    required
                  />
                </div>

                <div>
                  <label className="block font-semibold text-purple-200 mb-1">Title (Marathi / पर्यायी नाव)</label>
                  <input
                    type="text"
                    value={pdfUploadData.title_mr}
                    onChange={e => setPdfUploadData({ ...pdfUploadData, title_mr: e.target.value })}
                    placeholder="उदा. मिरा भाईंदर आकाशचिन्ह व जाहिरात नियमावली"
                    className="w-full p-2.5 rounded-lg bg-slate-800 border border-slate-700 text-white placeholder-slate-400 focus:ring-2 focus:ring-purple-400"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                <div>
                  <label className="block font-semibold text-purple-200 mb-1">Issuing Authority</label>
                  <input
                    type="text"
                    value={pdfUploadData.issuing_authority}
                    onChange={e => setPdfUploadData({ ...pdfUploadData, issuing_authority: e.target.value })}
                    className="w-full p-2.5 rounded-lg bg-slate-800 border border-slate-700 text-white focus:ring-2 focus:ring-purple-400"
                  />
                </div>

                <div>
                  <label className="block font-semibold text-purple-200 mb-1">Official Source URL (if any)</label>
                  <input
                    type="url"
                    value={pdfUploadData.official_url}
                    onChange={e => setPdfUploadData({ ...pdfUploadData, official_url: e.target.value })}
                    placeholder="https://www.mbmc.gov.in/..."
                    className="w-full p-2.5 rounded-lg bg-slate-800 border border-slate-700 text-white placeholder-slate-400 focus:ring-2 focus:ring-purple-400"
                  />
                </div>

                <div>
                  <label className="block font-semibold text-purple-200 mb-1">Document Language</label>
                  <select
                    value={pdfUploadData.language}
                    onChange={e => setPdfUploadData({ ...pdfUploadData, language: e.target.value })}
                    className="w-full p-2.5 rounded-lg bg-slate-800 border border-slate-700 text-white focus:ring-2 focus:ring-purple-400"
                  >
                    <option value="English">English</option>
                    <option value="Marathi">Marathi</option>
                    <option value="Bilingual">Bilingual</option>
                  </select>
                </div>
              </div>

              {/* File Dropzone */}
              <div className="border-2 border-dashed border-purple-500/40 rounded-xl p-4 text-center hover:border-purple-400 transition-colors">
                <input
                  type="file"
                  id="pdf-file-input"
                  accept="application/pdf"
                  onChange={e => setPdfFile(e.target.files[0] || null)}
                  className="hidden"
                />
                <label htmlFor="pdf-file-input" className="cursor-pointer block">
                  <span className="text-3xl block mb-1">📄</span>
                  {pdfFile ? (
                    <span className="font-bold text-emerald-400 block">
                      Selected: {pdfFile.name} ({(pdfFile.size / 1024).toFixed(1)} KB)
                    </span>
                  ) : (
                    <>
                      <span className="font-bold text-purple-300 block">Click to select official PDF document</span>
                      <span className="text-slate-400 text-[11px]">Maximum file size: 25 MB (.pdf only)</span>
                    </>
                  )}
                </label>
              </div>

              <div className="flex justify-end pt-2">
                <button
                  type="submit"
                  disabled={isUploadingPdf || !pdfFile}
                  className="px-6 py-3 bg-gradient-to-r from-purple-500 to-indigo-600 hover:from-purple-600 hover:to-indigo-700 disabled:opacity-50 text-white font-bold rounded-xl shadow-lg transition-all flex items-center gap-2"
                >
                  {isUploadingPdf ? (
                    <>
                      <span className="animate-spin">⏳</span>
                      <span>Extracting Text & Generating Chunks...</span>
                    </>
                  ) : (
                    <>
                      <span>⚙️</span>
                      <span>Extract Text, Chunk & Process Document</span>
                    </>
                  )}
                </button>
              </div>
            </form>
          </div>

          {/* AI Knowledge Base Repository Grid */}
          <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-200 pb-4">
              <div>
                <h4 className="font-bold text-slate-900 text-base flex items-center gap-2">
                  <span>📚</span> Processed Documents & Vector Store
                </h4>
                <p className="text-xs text-slate-500">
                  Review page citations, chunk embeddings, and approval status before citizen portal publication.
                </p>
              </div>
              <span className="text-xs font-semibold text-purple-700 bg-purple-50 px-3 py-1 rounded-full border border-purple-200 self-start sm:self-auto">
                {documents.filter(d => (d.chunksCount || 0) > 0).length} Indexed for RAG
              </span>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {documents.map((doc) => (
                <div
                  key={doc.documentId}
                  className="bg-slate-50 border border-slate-200 rounded-xl p-4 flex flex-col justify-between hover:shadow-sm transition-shadow"
                >
                  <div className="space-y-2">
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-mono text-[10px] text-blue-700 font-bold bg-blue-50 px-2 py-0.5 rounded border border-blue-200">
                        {doc.documentId}
                      </span>
                      <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                        doc.verificationStatus === 'Verified'
                          ? 'bg-emerald-100 text-emerald-800'
                          : 'bg-amber-100 text-amber-800'
                      }`}>
                        {doc.verificationStatus === 'Verified' ? '✓ Verified & Approved' : '⏳ Pending Approval'}
                      </span>
                    </div>

                    <h5 className="font-bold text-slate-900 text-sm">{doc.title}</h5>
                    <div className="text-xs text-slate-500 font-medium">
                      🏛️ {doc.issuingAuthority} • {doc.departmentName}
                    </div>

                    {doc.aiSummary && (
                      <div className="p-2.5 bg-white border border-slate-200 rounded-lg text-[11px] text-slate-600 space-y-1">
                        <strong className="text-slate-800 block text-[10px] uppercase tracking-wider">
                          ✨ AI Summary Preview:
                        </strong>
                        <p className="line-clamp-2">{doc.aiSummary}</p>
                      </div>
                    )}

                    <div className="flex items-center gap-3 text-[11px] text-slate-500 pt-1">
                      <span><strong>Chunks:</strong> {doc.chunksCount || 0} indexed</span>
                      <span>•</span>
                      <span><strong>Type:</strong> {doc.documentType}</span>
                      <span>•</span>
                      <span><strong>Lang:</strong> {doc.language}</span>
                    </div>
                  </div>

                  <div className="pt-3 mt-3 border-t border-slate-200 flex flex-wrap items-center gap-2">
                    <button
                      onClick={() => handleViewChunks(doc)}
                      className="px-2.5 py-1.5 bg-purple-600 hover:bg-purple-700 text-white font-semibold rounded text-xs transition-colors flex items-center gap-1 shadow-sm"
                    >
                      <span>🔍 View Chunks ({doc.chunksCount || 0})</span>
                    </button>
                    <button
                      onClick={() => handleGenerateSummary(doc.documentId)}
                      className="px-2.5 py-1.5 bg-slate-200 hover:bg-slate-300 text-slate-800 font-semibold rounded text-xs transition-colors"
                    >
                      Regenerate AI
                    </button>
                    <button
                      onClick={() => handleToggleVerification(doc)}
                      className={`px-2.5 py-1.5 font-semibold rounded text-xs transition-colors ${
                        doc.verificationStatus === 'Verified'
                          ? 'bg-amber-100 hover:bg-amber-200 text-amber-800'
                          : 'bg-emerald-600 hover:bg-emerald-700 text-white'
                      }`}
                    >
                      {doc.verificationStatus === 'Verified' ? 'Revoke Approval' : 'Approve & Publish'}
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* SUB-VIEW 2: DEPARTMENTS DIRECTORY */}
      {subTab === 'DEPTS' && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {departments.map((dept) => (
            <div key={dept.id} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3 flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-2xl">{dept.icon}</span>
                  <span className="font-mono text-xs font-bold text-slate-400">{dept.id}</span>
                </div>
                <h3 className="font-bold text-slate-900 text-base">{dept.name}</h3>
                {dept.name_mr && <div className="text-xs text-slate-500 mb-1">{dept.name_mr}</div>}
                <p className="text-xs text-slate-600 line-clamp-3">{dept.description}</p>
                <div className="mt-3 text-[11px] text-blue-600 truncate">
                  <a href={dept.officialWebsiteUrl} target="_blank" rel="noopener noreferrer" className="underline">
                    {dept.officialWebsiteUrl} ↗
                  </a>
                </div>
              </div>

              <div className="pt-3 border-t border-slate-100 flex items-center justify-between">
                <span className="text-xs text-slate-500 font-medium">
                  {dept.topics?.length || 0} topics configured
                </span>
                <div className="space-x-2">
                  <button
                    onClick={() => handleOpenDeptModal(dept)}
                    className="px-2.5 py-1 bg-slate-100 hover:bg-blue-50 text-slate-700 hover:text-blue-700 text-xs font-semibold rounded"
                  >
                    Edit
                  </button>
                  <button
                    onClick={() => handleDeleteDept(dept.id)}
                    className="px-2.5 py-1 bg-red-50 hover:bg-red-100 text-red-600 text-xs font-semibold rounded"
                  >
                    Delete
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* DOCUMENT CREATE/EDIT MODAL */}
      {isDocModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/75 backdrop-blur-sm animate-in fade-in">
          <div className="bg-white rounded-2xl shadow-2xl border border-slate-200 w-full max-w-2xl max-h-[92vh] flex flex-col overflow-hidden">
            <div className="px-6 py-4 bg-slate-900 text-white flex items-center justify-between">
              <h3 className="font-bold text-base">
                {editingDoc ? `Edit Document (${editingDoc.documentId})` : 'Add New Official Document'}
              </h3>
              <button onClick={() => setIsDocModalOpen(false)} className="text-slate-400 hover:text-white">✕</button>
            </div>

            <form onSubmit={handleSaveDoc} className="p-6 overflow-y-auto space-y-4 text-xs">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Department *</label>
                  <select
                    value={docFormData.departmentId}
                    onChange={e => setDocFormData({ ...docFormData, departmentId: e.target.value })}
                    className="w-full p-2 border border-slate-300 rounded-lg bg-white"
                    required
                  >
                    {departments.map(d => (
                      <option key={d.id} value={d.id}>{d.name}</option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Document Category *</label>
                  <select
                    value={docFormData.category}
                    onChange={e => setDocFormData({ ...docFormData, category: e.target.value })}
                    className="w-full p-2 border border-slate-300 rounded-lg bg-white"
                  >
                    <option value="Policy / Notification">Policy / Notification</option>
                    <option value="Act / Rules">Act / Rules</option>
                    <option value="Circular">Circular</option>
                    <option value="Guidelines">Guidelines</option>
                    <option value="Official Website">Official Website</option>
                  </select>
                </div>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Official Document Title (English) *</label>
                <input
                  type="text"
                  value={docFormData.title}
                  onChange={e => setDocFormData({ ...docFormData, title: e.target.value })}
                  placeholder="e.g. Maharashtra State Advertisement Policy Notification"
                  className="w-full p-2 border border-slate-300 rounded-lg"
                  required
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Official Title (Marathi / पर्यायी नाव)</label>
                <input
                  type="text"
                  value={docFormData.title_mr}
                  onChange={e => setDocFormData({ ...docFormData, title_mr: e.target.value })}
                  placeholder="e.g. महाराष्ट्र राज्य जाहिरात धोरण अधिसूचना"
                  className="w-full p-2 border border-slate-300 rounded-lg"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Official Source URL *</label>
                <input
                  type="url"
                  value={docFormData.officialUrl}
                  onChange={e => setDocFormData({ ...docFormData, officialUrl: e.target.value })}
                  placeholder="https://www.mbmc.gov.in/assets/uploads/file-xxxx.pdf"
                  className="w-full p-2 border border-slate-300 rounded-lg"
                  required
                />
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Document Type</label>
                  <select
                    value={docFormData.documentType}
                    onChange={e => setDocFormData({ ...docFormData, documentType: e.target.value })}
                    className="w-full p-2 border border-slate-300 rounded-lg bg-white"
                  >
                    <option value="PDF">PDF</option>
                    <option value="Webpage">Webpage</option>
                  </select>
                </div>
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Language</label>
                  <select
                    value={docFormData.language}
                    onChange={e => setDocFormData({ ...docFormData, language: e.target.value })}
                    className="w-full p-2 border border-slate-300 rounded-lg bg-white"
                  >
                    <option value="English">English</option>
                    <option value="Marathi">Marathi</option>
                    <option value="Bilingual">Bilingual</option>
                  </select>
                </div>
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Status</label>
                  <select
                    value={docFormData.status}
                    onChange={e => setDocFormData({ ...docFormData, status: e.target.value })}
                    className="w-full p-2 border border-slate-300 rounded-lg bg-white"
                  >
                    <option value="Active">Active</option>
                    <option value="Archived">Archived</option>
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Issuing Authority</label>
                  <input
                    type="text"
                    value={docFormData.issuingAuthority}
                    onChange={e => setDocFormData({ ...docFormData, issuingAuthority: e.target.value })}
                    className="w-full p-2 border border-slate-300 rounded-lg"
                  />
                </div>
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Publication Date</label>
                  <input
                    type="date"
                    value={docFormData.publicationDate}
                    onChange={e => setDocFormData({ ...docFormData, publicationDate: e.target.value })}
                    className="w-full p-2 border border-slate-300 rounded-lg"
                  />
                </div>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">CivicResolve Explanatory Description</label>
                <textarea
                  value={docFormData.description}
                  onChange={e => setDocFormData({ ...docFormData, description: e.target.value })}
                  placeholder="Short explanatory description written by CivicResolve summarizing key provisions."
                  rows={3}
                  className="w-full p-2 border border-slate-300 rounded-lg"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Related Complaint Categories (comma-separated)</label>
                <input
                  type="text"
                  value={docFormData.relatedComplaintCategories}
                  onChange={e => setDocFormData({ ...docFormData, relatedComplaintCategories: e.target.value })}
                  placeholder="Unauthorized Hoarding, Promotional Banners, Sky Signs"
                  className="w-full p-2 border border-slate-300 rounded-lg"
                />
              </div>

              <div className="pt-3 border-t border-slate-200 flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setIsDocModalOpen(false)}
                  className="px-4 py-2 border border-slate-300 text-slate-700 font-semibold rounded-lg hover:bg-slate-50"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-5 py-2 bg-blue-600 text-white font-bold rounded-lg hover:bg-blue-700"
                >
                  {editingDoc ? 'Update Document' : 'Save Document'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* DEPARTMENT CREATE/EDIT MODAL */}
      {isDeptModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/75 backdrop-blur-sm animate-in fade-in">
          <div className="bg-white rounded-2xl shadow-2xl border border-slate-200 w-full max-w-lg max-h-[92vh] flex flex-col overflow-hidden">
            <div className="px-6 py-4 bg-slate-900 text-white flex items-center justify-between">
              <h3 className="font-bold text-base">
                {editingDept ? `Edit Department (${editingDept.id})` : 'Add New Department'}
              </h3>
              <button onClick={() => setIsDeptModalOpen(false)} className="text-slate-400 hover:text-white">✕</button>
            </div>

            <form onSubmit={handleSaveDept} className="p-6 overflow-y-auto space-y-4 text-xs">
              <div className="grid grid-cols-3 gap-3">
                <div className="col-span-2">
                  <label className="block font-semibold text-slate-700 mb-1">Department Name (English) *</label>
                  <input
                    type="text"
                    value={deptFormData.name}
                    onChange={e => setDeptFormData({ ...deptFormData, name: e.target.value })}
                    placeholder="e.g. Fire & Emergency Services"
                    className="w-full p-2 border border-slate-300 rounded-lg"
                    required
                  />
                </div>
                <div>
                  <label className="block font-semibold text-slate-700 mb-1">Code *</label>
                  <input
                    type="text"
                    value={deptFormData.code}
                    onChange={e => setDeptFormData({ ...deptFormData, code: e.target.value })}
                    placeholder="FIRE"
                    className="w-full p-2 border border-slate-300 rounded-lg"
                    required
                  />
                </div>
              </div>

              <div className="grid grid-cols-4 gap-3">
                <div className="col-span-1">
                  <label className="block font-semibold text-slate-700 mb-1">Icon</label>
                  <input
                    type="text"
                    value={deptFormData.icon}
                    onChange={e => setDeptFormData({ ...deptFormData, icon: e.target.value })}
                    placeholder="🔥"
                    className="w-full p-2 border border-slate-300 rounded-lg text-center"
                  />
                </div>
                <div className="col-span-3">
                  <label className="block font-semibold text-slate-700 mb-1">Department Name (Marathi)</label>
                  <input
                    type="text"
                    value={deptFormData.name_mr}
                    onChange={e => setDeptFormData({ ...deptFormData, name_mr: e.target.value })}
                    placeholder="अग्निशमन विभाग"
                    className="w-full p-2 border border-slate-300 rounded-lg"
                  />
                </div>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Official Website URL</label>
                <input
                  type="url"
                  value={deptFormData.officialWebsiteUrl}
                  onChange={e => setDeptFormData({ ...deptFormData, officialWebsiteUrl: e.target.value })}
                  placeholder="https://mbmc.gov.in/..."
                  className="w-full p-2 border border-slate-300 rounded-lg"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Description</label>
                <textarea
                  value={deptFormData.description}
                  onChange={e => setDeptFormData({ ...deptFormData, description: e.target.value })}
                  placeholder="Brief description of municipal responsibilities handled by this department."
                  rows={3}
                  className="w-full p-2 border border-slate-300 rounded-lg"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Topics Handled (comma-separated)</label>
                <input
                  type="text"
                  value={deptFormData.topics}
                  onChange={e => setDeptFormData({ ...deptFormData, topics: e.target.value })}
                  placeholder="Fire safety, building NOC, emergency hazard"
                  className="w-full p-2 border border-slate-300 rounded-lg"
                />
              </div>

              <div className="pt-3 border-t border-slate-200 flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setIsDeptModalOpen(false)}
                  className="px-4 py-2 border border-slate-300 text-slate-700 font-semibold rounded-lg hover:bg-slate-50"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-5 py-2 bg-blue-600 text-white font-bold rounded-lg hover:bg-blue-700"
                >
                  {editingDept ? 'Update Department' : 'Save Department'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* CHUNKS INSPECTION MODAL */}
      {isChunksModalOpen && inspectedDoc && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/80 backdrop-blur-sm animate-in fade-in">
          <div className="bg-white rounded-2xl shadow-2xl border border-slate-200 w-full max-w-4xl max-h-[90vh] flex flex-col overflow-hidden">
            {/* Header */}
            <div className="px-6 py-4 bg-slate-900 text-white flex items-center justify-between">
              <div>
                <div className="flex items-center gap-2">
                  <span className="text-xl">🧠</span>
                  <h3 className="font-bold text-base">
                    Vector Chunks & Page Citations
                  </h3>
                </div>
                <div className="text-xs text-slate-400 mt-0.5 truncate max-w-xl">
                  {inspectedDoc.title} ({inspectedDoc.documentId}) • {inspectedDoc.issuingAuthority}
                </div>
              </div>
              <button
                onClick={() => {
                  setIsChunksModalOpen(false);
                  setInspectedDoc(null);
                  setInspectedChunks([]);
                }}
                className="text-slate-400 hover:text-white p-1 rounded-lg"
              >
                ✕
              </button>
            </div>

            {/* Sub-header info */}
            <div className="px-6 py-2.5 bg-purple-50 border-b border-purple-100 flex items-center justify-between text-xs text-purple-900">
              <span>
                <strong>Total Chunks:</strong> {inspectedChunks.length} passages extracted with authentic page and section anchors.
              </span>
              <span className="font-semibold text-purple-700">
                Grounding Source for Gemini RAG
              </span>
            </div>

            {/* Content List */}
            <div className="p-6 overflow-y-auto space-y-4 flex-1">
              {chunksLoading ? (
                <div className="p-12 text-center text-slate-500 animate-pulse">
                  Loading extracted chunks...
                </div>
              ) : inspectedChunks.length === 0 ? (
                <div className="p-12 text-center text-slate-500 bg-slate-50 rounded-xl border border-slate-200">
                  No chunks have been generated for this document yet. Upload a PDF or click &apos;Generate AI Summary&apos; to process.
                </div>
              ) : (
                inspectedChunks.map((chunk, idx) => (
                  <div
                    key={chunk.chunkId || idx}
                    className="p-4 bg-slate-50 border border-slate-200 rounded-xl space-y-2 hover:border-purple-300 transition-colors"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 pb-2">
                      <div className="flex items-center gap-2">
                        <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-purple-100 text-purple-800">
                          Chunk #{idx + 1}
                        </span>
                        <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-blue-100 text-blue-800">
                          📄 Page {chunk.pageNumber}
                        </span>
                        <span className="font-mono text-[10px] text-slate-500">
                          {chunk.chunkId}
                        </span>
                      </div>
                      <span className="text-[10px] text-slate-400">
                        {chunk.text?.length || 0} characters
                      </span>
                    </div>

                    <div className="text-xs font-bold text-slate-900">
                      § {chunk.sectionHeading}
                    </div>

                    <div className="p-3 bg-white rounded-lg border border-slate-200 font-mono text-[11px] text-slate-700 leading-relaxed whitespace-pre-wrap max-h-48 overflow-y-auto">
                      {chunk.text}
                    </div>

                    {chunk.keywords?.length > 0 && (
                      <div className="flex flex-wrap gap-1 pt-1">
                        <span className="text-[10px] font-semibold text-slate-400">Key Anchors:</span>
                        {chunk.keywords.map((kw, kIdx) => (
                          <span key={kIdx} className="text-[9px] bg-slate-200/80 text-slate-700 px-1.5 py-0.5 rounded">
                            {kw}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                ))
              )}
            </div>

            {/* Footer */}
            <div className="px-6 py-3 bg-slate-50 border-t border-slate-200 flex justify-end">
              <button
                onClick={() => {
                  setIsChunksModalOpen(false);
                  setInspectedDoc(null);
                  setInspectedChunks([]);
                }}
                className="px-4 py-2 bg-slate-200 hover:bg-slate-300 text-slate-800 font-semibold text-xs rounded-lg"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

