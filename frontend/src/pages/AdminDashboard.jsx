import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';

export default function AdminDashboard() {
  const [complaints, setComplaints] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('New');

  const fetchDashboardData = async () => {
    try {
      const token = localStorage.getItem('token');
      const headers = { 
        'Authorization': `Bearer ${token}`,
        'Cache-Control': 'no-cache',
        'Pragma': 'no-cache'
      };
      
      const [compRes, analyticsRes] = await Promise.all([
        fetch('http://localhost:8000/api/admin/complaints', { headers }),
        fetch('http://localhost:8000/api/admin/analytics', { headers })
      ]);
      
      if (compRes.ok) setComplaints(await compRes.json());
      if (analyticsRes.ok) setAnalytics(await analyticsRes.json());
    } catch (e) {
      console.error("Failed to fetch admin data", e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboardData();
  }, []);

  if (loading) return <div className="p-10 text-center text-slate-500 animate-pulse">Loading Admin Dashboard...</div>;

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
    return complaints.filter(c => c.status === activeTabObj.status);
  };

  const filtered = getFilteredComplaints();

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('role');
    window.location.href = '/admin';
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between border-b border-slate-200 pb-5">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Admin Dashboard</h1>
          <p className="text-sm text-slate-500 mt-1">Platform overview and analytics.</p>
        </div>
        <button 
          onClick={handleLogout}
          className="px-4 py-2 bg-red-50 text-red-600 hover:bg-red-100 font-medium rounded-lg transition-colors"
        >
          Logout
        </button>
      </div>

      {analytics && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
          <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
            <div className="text-sm font-medium text-slate-500 mb-1">Total Issues</div>
            <div className="text-3xl font-bold text-slate-900">{analytics.total_complaints}</div>
          </div>
          <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 cursor-pointer hover:bg-slate-50" onClick={() => setActiveTab('New')}>
            <div className="text-sm font-medium text-blue-600 mb-1">New Complaints</div>
            <div className="text-3xl font-bold text-blue-700">{analytics.new_complaints}</div>
          </div>
          <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
            <div className="text-sm font-medium text-slate-500 mb-1">In Progress</div>
            <div className="text-3xl font-bold text-amber-600">{analytics.in_progress}</div>
          </div>
          <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
            <div className="text-sm font-medium text-slate-500 mb-1">Resolved</div>
            <div className="text-3xl font-bold text-green-600">{analytics.resolved_complaints}</div>
          </div>
        </div>
      )}

      <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden mt-8">
        <div className="px-6 py-4 border-b border-slate-200 bg-slate-50 flex gap-4 overflow-x-auto">
          {tabs.map(tab => (
            <button
              key={tab.label}
              onClick={() => setActiveTab(tab.label)}
              className={`px-4 py-2 text-sm font-medium rounded-lg whitespace-nowrap transition-colors ${
                activeTab === tab.label 
                  ? 'bg-slate-900 text-white' 
                  : 'text-slate-600 hover:bg-slate-200'
              }`}
            >
              {tab.label === 'New' ? 'New Complaints' : tab.label}
            </button>
          ))}
        </div>
        
        <div className="p-6">
          {activeTab === 'New' && (
            <div className="mb-4 text-sm font-medium text-amber-600 bg-amber-50 p-3 rounded-lg border border-amber-100 inline-block">
              ⚠️ These complaints require Admin review and assignment to a department.
            </div>
          )}
          
          {filtered.length === 0 ? (
            <div className="text-center py-10 text-slate-500 border-2 border-dashed border-slate-200 rounded-xl">
              No complaints found in this category.
            </div>
          ) : (
            <div className="space-y-4">
              {filtered.map(c => (
                <div key={c.id} className="border border-slate-200 rounded-xl p-5 hover:border-slate-300 transition-colors">
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-3">
                    <div className="flex items-center gap-3">
                      <span className="font-bold text-slate-900">{c.id}</span>
                      <span className="px-2.5 py-1 bg-slate-100 text-slate-700 text-xs font-semibold rounded">
                        {c.status}
                      </span>
                      {activeTab === 'New' && c.ai_priority && (
                        <span className={`px-2.5 py-1 text-xs font-semibold rounded ${
                          c.ai_priority === 'Critical' ? 'bg-red-100 text-red-700' : 
                          c.ai_priority === 'High' ? 'bg-orange-100 text-orange-700' : 'bg-blue-100 text-blue-700'
                        }`}>
                          AI Priority: {c.ai_priority}
                        </span>
                      )}
                    </div>
                    
                    <div className="text-sm text-slate-500">
                      {new Date(c.created_at).toLocaleDateString()}
                    </div>
                  </div>
                  
                  <p className="text-slate-700 font-medium mb-1">
                    {c.description.length > 100 ? c.description.substring(0, 100) + '...' : c.description}
                  </p>
                  
                  <div className="text-sm text-slate-500 mb-4 flex gap-4">
                    <span>📍 {c.location?.address || 'Unknown'}</span>
                    {c.ai_category && <span>🏷️ AI Cat: {c.ai_category}</span>}
                  </div>
                  
                  <div className="flex gap-3">
                    {activeTab === 'New' ? (
                      <Link 
                        to={`/admin/complaints/${c.id}/review`}
                        className="px-4 py-2 bg-blue-600 text-white text-sm font-medium rounded-lg hover:bg-blue-700 transition-colors"
                      >
                        Review & Assign
                      </Link>
                    ) : (
                      <Link 
                        to={`/admin/complaints/${c.id}/review`}
                        className="px-4 py-2 bg-slate-100 text-slate-700 text-sm font-medium rounded-lg hover:bg-slate-200 transition-colors"
                      >
                        View Details
                      </Link>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
