import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { API_BASE_URL } from '../api/config';
import AdminHelpManager from '../components/AdminHelpManager';

export default function AdminDashboard() {
  const [complaints, setComplaints] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [activeTab, setActiveTab] = useState('New');
  const [mainViewTab, setMainViewTab] = useState('grievances'); // 'grievances' | 'help_centre'

  const fetchDashboardData = async () => {
    setLoading(true);
    setError('');

    // Ensure valid admin token for prototype session
    let token = localStorage.getItem('token');
    let role = localStorage.getItem('role');
    if (!token || token !== 'admin-token' || role !== 'ADMIN') {
      token = 'admin-token';
      localStorage.setItem('token', 'admin-token');
      localStorage.setItem('role', 'ADMIN');
    }

    const headers = { 
      'Authorization': `Bearer ${token}`,
      'Cache-Control': 'no-cache',
      'Pragma': 'no-cache'
    };
    
    let compSuccess = false;

    // 1. Fetch Complaints List
    try {
      const compRes = await fetch(`${API_BASE_URL}/api/admin/complaints`, { headers });
      if (compRes.status === 401 || compRes.status === 403) {
        // Retry with refreshed admin token
        localStorage.setItem('token', 'admin-token');
        const retryRes = await fetch(`${API_BASE_URL}/api/admin/complaints`, { 
          headers: { ...headers, 'Authorization': 'Bearer admin-token' }
        });
        if (!retryRes.ok) throw new Error(`Admin Authorization Failed (${retryRes.status})`);
        setComplaints(await retryRes.json());
        compSuccess = true;
      } else if (!compRes.ok) {
        throw new Error(`Failed to load grievances (HTTP ${compRes.status}: ${compRes.statusText})`);
      } else {
        setComplaints(await compRes.json());
        compSuccess = true;
      }
    } catch (err) {
      console.error("[AdminDashboard Error] Complaints fetch failed:", err);
      setError(`Unable to connect to Admin API at ${API_BASE_URL}. (${err.message})`);
    }

    // 2. Fetch Analytics (Independent Call - Does not block dashboard if it fails)
    try {
      const analyticsRes = await fetch(`${API_BASE_URL}/api/admin/analytics`, { 
        headers: { 'Authorization': 'Bearer admin-token', 'Cache-Control': 'no-cache' }
      });
      if (analyticsRes.ok) {
        setAnalytics(await analyticsRes.json());
      }
    } catch (err) {
      console.warn("[AdminDashboard Warning] Analytics API failed, using computed fallback:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const tabs = [
    { label: 'New', status: 'Awaiting Admin Review' },
    { label: 'Under Review', status: 'Under Admin Review' },
    { label: 'Assigned', status: 'Assigned' },
    { label: 'Accepted', status: 'Accepted by Officer' },
    { label: 'In Progress', status: 'In Progress' },
    { label: 'Completed', status: 'Work Completed' },
    { label: 'Resolved', status: 'Resolved' },
    { label: 'Reopened', status: 'Reopened' },
    { label: 'All', status: 'All' }
  ];
  
  const getFilteredComplaints = () => {
    const activeTabObj = tabs.find(t => t.label === activeTab);
    if (!activeTabObj || activeTabObj.status === 'All') return complaints;
    if (activeTabObj.label === 'Completed') {
      return complaints.filter(c => c.status === 'Work Completed' || c.status === 'Awaiting Citizen Verification');
    }
    return complaints.filter(c => c.status === activeTabObj.status);
  };

  const filtered = getFilteredComplaints();

  // Dynamic stats fallback when analytics API is loading or unavailable
  const totalCount = complaints.length;
  const newCount = complaints.filter(c => c.status === 'Awaiting Admin Review' || c.status === 'Under Admin Review').length;
  const inProgressCount = complaints.filter(c => c.status === 'In Progress' || c.status === 'Assigned' || c.status === 'Accepted by Officer').length;
  const resolvedCount = complaints.filter(c => c.status === 'Resolved').length;

  return (
    <div className="space-y-6 max-w-7xl mx-auto font-sans">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-slate-200 pb-5">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Admin Portal Dashboard</h1>
          <p className="text-sm text-slate-500 mt-1">Platform overview, grievance verification & AI triage analytics.</p>
        </div>
        <div className="flex gap-2">
          <button
            onClick={fetchDashboardData}
            className="px-3.5 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold text-xs rounded-xl transition-colors flex items-center gap-1.5"
          >
            🔄 Refresh Data
          </button>
          <Link 
            to="/officer/login" 
            className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white font-semibold text-xs rounded-xl transition-colors shadow-sm"
          >
            Officer Directory &rarr;
          </Link>
        </div>
      </div>

      {/* Top View Selector: Grievances vs Help Centre Manager */}
      <div className="flex border-b border-slate-200 gap-6">
        <button
          onClick={() => setMainViewTab('grievances')}
          className={`pb-3 text-sm font-bold border-b-2 transition-all flex items-center gap-2 ${
            mainViewTab === 'grievances'
              ? 'border-blue-600 text-blue-600'
              : 'border-transparent text-slate-500 hover:text-slate-800'
          }`}
        >
          <span>📋 Grievance Management</span>
          <span className="px-2 py-0.5 rounded-full text-xs bg-blue-100 text-blue-800 font-extrabold">
            {complaints.length}
          </span>
        </button>

        <button
          onClick={() => setMainViewTab('help_centre')}
          className={`pb-3 text-sm font-bold border-b-2 transition-all flex items-center gap-2 ${
            mainViewTab === 'help_centre'
              ? 'border-blue-600 text-blue-600'
              : 'border-transparent text-slate-500 hover:text-slate-800'
          }`}
        >
          <span>📚 Manage Help Centre</span>
          <span className="px-2 py-0.5 rounded-full text-xs bg-indigo-100 text-indigo-800 font-extrabold">
            Rules & Regulations
          </span>
        </button>
      </div>

      {/* Render Manage Help Centre Tab */}
      {mainViewTab === 'help_centre' && (
        <AdminHelpManager />
      )}

      {/* Render Grievance Management Tab */}
      {mainViewTab === 'grievances' && (
        <>
          {/* Loading Spinner */}
          {loading && (
            <div className="py-16 text-center space-y-3">
              <div className="w-10 h-10 border-4 border-blue-600 border-t-transparent rounded-full animate-spin mx-auto"></div>
              <p className="text-slate-600 font-semibold text-base">Loading Admin Dashboard...</p>
              <p className="text-xs text-slate-400 font-mono">Fetching active grievances & analytics from {API_BASE_URL}</p>
            </div>
          )}

          {/* Error Banner with Retry */}
          {error && !loading && (
            <div className="p-6 bg-red-50 border border-red-200 text-red-800 rounded-2xl space-y-3 text-center">
              <div className="text-xl">⚠️</div>
              <h3 className="font-bold text-base text-red-900">Admin Dashboard Loading Issue</h3>
              <p className="text-xs font-mono text-red-700">{error}</p>
              <button
                onClick={fetchDashboardData}
                className="px-5 py-2.5 bg-red-600 hover:bg-red-700 text-white font-bold text-xs rounded-xl transition-all shadow-sm flex items-center gap-2 mx-auto"
              >
                🔄 Retry Loading Dashboard
              </button>
            </div>
          )}

          {/* Main Dashboard Content */}
          {!loading && (
            <>
          {/* Summary Stat Cards */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-5">
            <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-5">
              <div className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-1">Total Issues</div>
              <div className="text-3xl font-extrabold text-slate-900">
                {analytics ? analytics.total_complaints : totalCount}
              </div>
            </div>
            <div 
              className="bg-white rounded-xl shadow-sm border border-blue-200 p-5 cursor-pointer hover:bg-blue-50/50 transition-colors" 
              onClick={() => setActiveTab('New')}
            >
              <div className="text-xs font-bold uppercase tracking-wider text-blue-600 mb-1">New Complaints</div>
              <div className="text-3xl font-extrabold text-blue-700">
                {analytics ? analytics.new_complaints : newCount}
              </div>
            </div>
            <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-5">
              <div className="text-xs font-bold uppercase tracking-wider text-amber-600 mb-1">In Progress</div>
              <div className="text-3xl font-extrabold text-amber-600">
                {analytics ? analytics.in_progress : inProgressCount}
              </div>
            </div>
            <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-5">
              <div className="text-xs font-bold uppercase tracking-wider text-emerald-600 mb-1">Resolved</div>
              <div className="text-3xl font-extrabold text-emerald-600">
                {analytics ? analytics.resolved_complaints : resolvedCount}
              </div>
            </div>
          </div>

          {/* AI Analytics Card */}
          {analytics && analytics.ai_accuracy ? (
            <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 space-y-4">
              <div className="flex justify-between items-center border-b border-slate-100 pb-3">
                <h3 className="font-bold text-slate-900 flex items-center gap-2">
                  <span>🤖</span> AI Recommendation System Analytics
                </h3>
                <span className="text-xs font-mono bg-blue-50 text-blue-700 border border-blue-200 px-2.5 py-0.5 rounded-full font-bold">
                  {analytics.ai_accuracy.total_reviewed} Reviewed Grievances
                </span>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-center text-sm">
                <div className="bg-slate-50 p-4 rounded-xl border border-slate-200">
                  <span className="text-xs font-bold text-slate-500 uppercase block mb-1">Accepted As-Is</span>
                  <span className="text-2xl font-extrabold text-emerald-600">{analytics.ai_accuracy.accepted_pct}%</span>
                  <span className="text-xs text-slate-400 block mt-0.5">{analytics.ai_accuracy.accepted_as_is_count} Complaints</span>
                </div>
                <div className="bg-slate-50 p-4 rounded-xl border border-slate-200">
                  <span className="text-xs font-bold text-slate-500 uppercase block mb-1">Admin Modified</span>
                  <span className="text-2xl font-extrabold text-amber-600">{analytics.ai_accuracy.modified_pct}%</span>
                  <span className="text-xs text-slate-400 block mt-0.5">{analytics.ai_accuracy.modified_count} Complaints</span>
                </div>
                <div className="bg-slate-50 p-4 rounded-xl border border-slate-200">
                  <span className="text-xs font-bold text-slate-500 uppercase block mb-1">Department Accuracy</span>
                  <span className="text-2xl font-extrabold text-blue-600">{analytics.ai_accuracy.department_accuracy_pct}%</span>
                  <span className="text-xs text-slate-400 block mt-0.5">Category Match: {analytics.ai_accuracy.category_accuracy_pct}%</span>
                </div>
              </div>
            </div>
          ) : (
            <div className="p-4 bg-slate-50 border border-slate-200 text-slate-500 rounded-xl text-xs font-medium text-center italic">
              AI Analytics temporarily updating from active reviews.
            </div>
          )}

          {/* Grievance Management Section */}
          <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 space-y-5">
            <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
              <h2 className="text-lg font-bold text-slate-900">Grievance Management Inbox</h2>
              <span className="text-xs font-medium text-slate-500">Showing {filtered.length} of {complaints.length} Total Complaints</span>
            </div>

            {/* Filter Tabs */}
            <div className="flex flex-wrap gap-1.5 border-b border-slate-200 pb-3">
              {tabs.map((tab) => {
                const count = tab.status === 'All' 
                  ? complaints.length 
                  : tab.label === 'Completed'
                  ? complaints.filter(c => c.status === 'Work Completed' || c.status === 'Awaiting Citizen Verification').length
                  : complaints.filter(c => c.status === tab.status).length;

                return (
                  <button
                    key={tab.label}
                    onClick={() => setActiveTab(tab.label)}
                    className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all flex items-center gap-1.5 ${
                      activeTab === tab.label
                        ? 'bg-blue-600 text-white shadow-sm'
                        : 'bg-slate-100 hover:bg-slate-200 text-slate-600'
                    }`}
                  >
                    <span>{tab.label}</span>
                    <span className={`px-1.5 py-0.2 rounded-full text-[10px] ${
                      activeTab === tab.label ? 'bg-blue-800 text-white' : 'bg-slate-200 text-slate-700'
                    }`}>
                      {count}
                    </span>
                  </button>
                );
              })}
            </div>

            {/* Complaints List Table / Cards */}
            {filtered.length === 0 ? (
              <div className="py-12 text-center text-slate-500 bg-slate-50 rounded-xl border border-dashed border-slate-200 font-medium">
                No complaints currently in <strong className="text-slate-700">{activeTab}</strong> state.
              </div>
            ) : (
              <div className="divide-y divide-slate-100">
                {filtered.map((c) => (
                  <div key={c.id} className="py-4 hover:bg-slate-50/80 px-3 rounded-lg transition-colors flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                    <div className="space-y-1 max-w-2xl">
                      <div className="flex items-center gap-2 flex-wrap">
                        <span className="font-mono text-xs font-extrabold text-blue-700 bg-blue-50 px-2 py-0.5 rounded border border-blue-200">
                          {c.id}
                        </span>
                        <span className={`px-2.5 py-0.5 rounded-full text-xs font-bold ${
                          c.status === 'Awaiting Admin Review' ? 'bg-blue-100 text-blue-800' :
                          c.status === 'Under Admin Review' ? 'bg-indigo-100 text-indigo-800' :
                          c.status === 'Assigned' ? 'bg-purple-100 text-purple-800' :
                          c.status === 'Accepted by Officer' ? 'bg-cyan-100 text-cyan-800' :
                          c.status === 'In Progress' ? 'bg-amber-100 text-amber-800' :
                          c.status === 'Work Completed' || c.status === 'Awaiting Citizen Verification' ? 'bg-emerald-100 text-emerald-800' :
                          c.status === 'Resolved' ? 'bg-green-100 text-green-800' : 'bg-slate-100 text-slate-800'
                        }`}>
                          {c.status}
                        </span>
                        {(c.priority || c.final_ai_priority || c.ai_priority || c.ml_priority) && (
                          <span className={`px-2 py-0.5 rounded text-[11px] font-bold ${
                            (c.priority || c.final_ai_priority || c.ai_priority || c.ml_priority) === 'Critical' ? 'bg-red-500 text-white' :
                            (c.priority || c.final_ai_priority || c.ai_priority || c.ml_priority) === 'High' ? 'bg-orange-500 text-white' :
                            (c.priority || c.final_ai_priority || c.ai_priority || c.ml_priority) === 'Low' ? 'bg-emerald-600 text-white' : 'bg-blue-500 text-white'
                          }`}>
                            {c.priority || c.final_ai_priority || c.ai_priority || c.ml_priority}
                          </span>
                        )}
                        {c.progress !== undefined && c.progress > 0 && (
                          <span className="text-xs font-mono font-bold text-amber-700 bg-amber-50 px-2 py-0.5 rounded border border-amber-200">
                            {c.progress}% Progress
                          </span>
                        )}
                      </div>

                      <p className="text-sm font-semibold text-slate-900 line-clamp-1">
                        {c.description}
                      </p>

                      <div className="text-xs text-slate-500 flex gap-4 flex-wrap">
                        <span>📍 {c.location?.address || 'Unknown'}</span>
                        <span>🏢 {c.department_name || c.ai_department || 'Unassigned'}</span>
                        <span>👤 {c.officer_name || 'Unassigned Officer'}</span>
                      </div>
                    </div>

                    <div className="flex items-center gap-3 self-end sm:self-center shrink-0">
                      <Link
                        to={`/admin/complaints/${c.id}/review`}
                        className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white text-xs font-bold rounded-lg shadow-sm transition-all"
                      >
                        {c.status === 'Awaiting Admin Review' ? 'Review & Assign →' : 'View Details →'}
                      </Link>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </>
      )}
    </>
  )}
</div>
  );
}
