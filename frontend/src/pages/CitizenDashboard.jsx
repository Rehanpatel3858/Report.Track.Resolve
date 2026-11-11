import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { API_BASE_URL } from '../api/config';

export default function CitizenDashboard() {
  const [complaints, setComplaints] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchComplaints = async () => {
      try {
        const token = localStorage.getItem('token');
        const headers = { 'Authorization': `Bearer ${token}` };
        
        const res = await fetch(`${API_BASE_URL}/api/complaints/me`, { headers });
        if (res.ok) {
          const data = await res.json();
          setComplaints(data);
        }
      } catch (e) {
        console.error("Failed to fetch citizen complaints", e);
      } finally {
        setLoading(false);
      }
    };
    fetchComplaints();
  }, []);

  const total = complaints.length;
  const inProgress = complaints.filter(c => c.status === 'In Progress' || c.status === 'Assigned' || c.status === 'Accepted by Officer').length;
  const resolved = complaints.filter(c => c.status === 'Resolved' || c.status === 'Work Completed' || c.status === 'Awaiting Citizen Verification').length;

  if (loading) return <div className="p-10 text-center text-slate-500 animate-pulse">Loading Your Dashboard...</div>;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between border-b border-slate-200 pb-5">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Citizen Dashboard</h1>
          <p className="text-sm text-slate-500 mt-1">Track and manage your submitted grievances.</p>
        </div>
        <div className="flex gap-3">
          <Link to="/report" className="px-4 py-2 bg-blue-600 text-white rounded font-medium shadow-sm hover:bg-blue-700">
            Report New Issue
          </Link>
          <button 
            onClick={() => {
              localStorage.removeItem('token');
              localStorage.removeItem('role');
              window.location.href = '/login';
            }}
            className="px-4 py-2 bg-red-50 text-red-600 hover:bg-red-100 font-medium rounded-lg transition-colors"
          >
            Logout
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
          <div className="text-sm font-medium text-slate-500 mb-1">Total Complaints</div>
          <div className="text-3xl font-bold text-slate-900">{total}</div>
        </div>
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
          <div className="text-sm font-medium text-slate-500 mb-1">In Progress</div>
          <div className="text-3xl font-bold text-blue-600">{inProgress}</div>
        </div>
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
          <div className="text-sm font-medium text-slate-500 mb-1">Resolved</div>
          <div className="text-3xl font-bold text-green-600">{resolved}</div>
        </div>
      </div>

      <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-200 bg-slate-50">
          <h2 className="text-lg font-semibold text-slate-900">Recent Complaints</h2>
        </div>
        {complaints.length === 0 ? (
          <div className="p-10 text-center text-slate-500">
            You haven't submitted any complaints yet.
          </div>
        ) : (
          <ul className="divide-y divide-slate-200">
            {complaints.map((c) => (
              <li key={c.id} className="p-6 hover:bg-slate-50 transition-colors">
                <Link to={`/track/${c.id}`} className="block">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-medium text-blue-600">{c.id}</span>
                    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                      c.status.includes('Progress') || c.status === 'Assigned' ? 'bg-blue-100 text-blue-800' : 
                      c.status.includes('Resolved') || c.status.includes('Completed') ? 'bg-green-100 text-green-800' :
                      'bg-slate-100 text-slate-800'
                    }`}>
                      {c.status}
                    </span>
                  </div>
                  <h3 className="text-base font-medium text-slate-900 mb-1">
                    {c.category} - {c.description.substring(0, 60)}{c.description.length > 60 ? '...' : ''}
                  </h3>
                  <div className="flex flex-wrap items-center text-sm text-slate-500 gap-4 mt-2">
                    <span>Submitted on {new Date(c.created_at).toLocaleDateString()}</span>
                    {(c.priority || c.admin_verified_priority || c.final_ai_priority || c.ai_priority || c.ml_priority) && (
                      <span className="flex items-center gap-1 font-medium">
                        <span className={`w-2 h-2 rounded-full ${
                          (c.priority || c.admin_verified_priority || c.final_ai_priority || c.ai_priority || c.ml_priority || '').toUpperCase() === 'CRITICAL' ? 'bg-red-500' : 
                          (c.priority || c.admin_verified_priority || c.final_ai_priority || c.ai_priority || c.ml_priority || '').toUpperCase() === 'HIGH' ? 'bg-orange-500' : 
                          (c.priority || c.admin_verified_priority || c.final_ai_priority || c.ai_priority || c.ml_priority || '').toUpperCase() === 'LOW' ? 'bg-emerald-500' : 'bg-amber-500'
                        }`}></span>
                        {c.priority || c.admin_verified_priority || c.final_ai_priority || c.ai_priority || c.ml_priority} Priority
                      </span>
                    )}
                    {(c.department_name || c.ai_department) && (
                      <span className="font-medium text-slate-700">
                        🏢 {c.department_name ? c.department_name : `${c.ai_department} (AI Recommended)`}
                      </span>
                    )}
                    {c.officer_name && (
                      <span className="font-medium text-slate-700">👤 {c.officer_name}</span>
                    )}
                  </div>
                  
                  {c.progress > 0 && (
                     <div className="mt-4">
                        <div className="flex justify-between text-xs mb-1">
                          <span className="font-medium text-slate-700">Progress</span>
                          <span className="text-blue-600 font-bold">{c.progress}%</span>
                        </div>
                        <div className="w-full bg-slate-200 rounded-full h-2">
                          <div className="bg-blue-600 h-2 rounded-full transition-all duration-500" style={{ width: `${c.progress}%` }}></div>
                        </div>
                     </div>
                  )}
                </Link>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
