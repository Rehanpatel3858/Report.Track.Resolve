import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { API_BASE_URL } from '../api/config';
import BackButton from '../components/BackButton';
import { getAuthToken, clearAuthSession } from '../utils/auth';

export default function OfficerDashboard() {
  const navigate = useNavigate();
  const [complaints, setComplaints] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [officerInfo, setOfficerInfo] = useState(null);
  const [selectedComplaint, setSelectedComplaint] = useState(null);
  
  // Action form state
  const [actionStatus, setActionStatus] = useState('');
  const [progress, setProgress] = useState(0);
  const [remark, setRemark] = useState('');
  const [beforeImage, setBeforeImage] = useState(null);
  const [afterImage, setAfterImage] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  const fetchComplaints = async () => {
    setLoading(true);
    setError(null);
    try {
      const token = getAuthToken();
      if (!token) {
        clearAuthSession();
        navigate('/officer/login', { replace: true });
        return;
      }

      const [compRes, meRes] = await Promise.all([
        fetch(`${API_BASE_URL}/api/officers/me/complaints`, { 
          headers: { 'Authorization': `Bearer ${token}`, 'Cache-Control': 'no-cache' }
        }),
        fetch(`${API_BASE_URL}/api/auth/me`, {
          headers: { 'Authorization': `Bearer ${token}` }
        })
      ]);

      if (compRes.status === 401 || compRes.status === 403) {
        clearAuthSession();
        navigate('/officer/login', { replace: true });
        return;
      }

      if (!compRes.ok) {
        throw new Error(`GET /api/officers/me/complaints returned HTTP ${compRes.status}`);
      }

      const compData = await compRes.json();
      setComplaints(compData);

      if (meRes.ok) {
        setOfficerInfo(await meRes.json());
      }
    } catch (e) {
      console.error("Failed to fetch officer complaints", e);
      setError({
        endpoint: `${API_BASE_URL}/api/officers/me/complaints`,
        message: e.message || 'Network error or server unreachable'
      });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchComplaints();
  }, []);

  const handleSelectComplaint = (c) => {
    setSelectedComplaint(c);
    setActionStatus(c.status);
    setProgress(c.progress);
    setRemark('');
    setBeforeImage(null);
    setAfterImage(null);
  };

  const handleUpdate = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    
    try {
      const token = getAuthToken();
      if (!token) {
        clearAuthSession();
        navigate('/officer/login', { replace: true });
        return;
      }
      const res = await fetch(`${API_BASE_URL}/api/officers/complaints/${selectedComplaint.id}/status`, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          status: actionStatus,
          progress: parseInt(progress),
          remarks: remark,
          before_image: beforeImage,
          after_image: afterImage
        })
      });

      if (res.status === 401 || res.status === 403) {
        clearAuthSession();
        navigate('/officer/login', { replace: true });
        return;
      }
      
      if (res.ok) {
        alert("Status updated successfully.");
        setSelectedComplaint(null);
        fetchComplaints();
      } else {
        alert("Failed to update status.");
      }
    } catch (e) {
      console.error("Failed to update complaint", e);
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className="p-12 text-center bg-white rounded-xl shadow-sm border border-slate-200">
        <div className="inline-block animate-spin rounded-full h-8 w-8 border-4 border-blue-600 border-t-transparent mb-3"></div>
        <p className="text-slate-600 font-medium">Loading Officer Dashboard...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-8 bg-red-50 border border-red-200 rounded-2xl max-w-2xl mx-auto my-8 text-center space-y-4">
        <div className="text-red-500 text-4xl">⚠️</div>
        <h2 className="text-xl font-bold text-red-900">Failed to Load Officer Dashboard</h2>
        <div className="bg-white p-4 rounded-xl border border-red-100 text-left text-xs font-mono text-slate-700 space-y-1">
          <p><span className="font-bold text-red-700">API Endpoint:</span> {error.endpoint}</p>
          <p><span className="font-bold text-red-700">Reason:</span> {error.message}</p>
        </div>
        <button 
          onClick={fetchComplaints}
          className="px-6 py-2.5 bg-red-600 hover:bg-red-700 text-white font-semibold rounded-xl shadow transition-colors text-sm"
        >
          🔄 Retry Loading Officer Dashboard
        </button>
      </div>
    );
  }

  const handleLogout = () => {
    clearAuthSession();
    navigate('/officer/login', { replace: true });
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 pb-5">
        <div className="flex items-start sm:items-center gap-3 flex-wrap">
          <BackButton fallbackTo="/officer/login" />
          <div>
            <h1 className="text-2xl font-bold text-slate-900">
              Officer Dashboard {officerInfo ? `— ${officerInfo.name}` : ''}
            </h1>
            <p className="text-sm text-slate-500 mt-0.5">
              {officerInfo
                ? `ID: ${officerInfo.id} • Department: ${officerInfo.department_id || 'General'}`
                : 'Manage complaints assigned to your department/account.'}
            </p>
          </div>
        </div>
        <button 
          type="button"
          onClick={handleLogout}
          className="px-4 py-2 bg-red-600 hover:bg-red-700 text-white font-semibold rounded-lg transition-colors text-sm shadow-xs self-start sm:self-auto"
        >
          Logout
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-1 bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
          <div className="px-6 py-4 border-b border-slate-200 bg-slate-50">
            <h2 className="text-lg font-semibold text-slate-900">My Assigned Complaints</h2>
          </div>
          
          <div className="overflow-y-auto max-h-[600px]">
            {complaints.length === 0 ? (
              <div className="p-6 text-center text-slate-500">No complaints assigned to you.</div>
            ) : (
              <ul className="divide-y divide-slate-200">
                {complaints.map(c => (
                  <li 
                    key={c.id} 
                    className={`p-4 cursor-pointer hover:bg-slate-50 transition-colors ${selectedComplaint?.id === c.id ? 'bg-blue-50 border-l-4 border-blue-600' : ''}`}
                    onClick={() => handleSelectComplaint(c)}
                  >
                    <div className="flex justify-between items-center mb-1">
                      <span className="font-semibold text-slate-900">{c.id}</span>
                      <span className="text-xs px-2 py-1 bg-slate-200 rounded font-medium">{c.status}</span>
                    </div>
                    <p className="text-sm text-slate-600 truncate">{c.description}</p>
                    <div className="text-xs text-slate-400 mt-2 flex justify-between">
                      <span>{c.priority} Priority</span>
                      <span>Progress: {c.progress}%</span>
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>
        
        <div className="lg:col-span-2">
          {selectedComplaint ? (
            <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
              <div className="px-6 py-4 border-b border-slate-200 bg-slate-50">
                <h2 className="text-lg font-semibold text-slate-900">Complaint Details: {selectedComplaint.id}</h2>
              </div>
              
              <div className="p-6 space-y-6">
                <div className="grid grid-cols-2 gap-4 bg-slate-50 p-4 rounded-lg">
                  <div>
                    <span className="text-xs text-slate-500 block uppercase font-bold">Category</span>
                    <p className="text-slate-900">{selectedComplaint.category}</p>
                  </div>
                  <div>
                    <span className="text-xs text-slate-500 block uppercase font-bold">Location</span>
                    <p className="text-slate-900">{selectedComplaint.location?.address}</p>
                  </div>
                  <div>
                    <span className="text-xs text-slate-500 block uppercase font-bold">Priority</span>
                    <p className="text-slate-900">{selectedComplaint.priority}</p>
                  </div>
                  <div>
                    <span className="text-xs text-slate-500 block uppercase font-bold">Admin Remark</span>
                    <p className="text-slate-900">{selectedComplaint.admin_remark || 'None'}</p>
                  </div>
                  <div className="col-span-2">
                    <span className="text-xs text-slate-500 block uppercase font-bold">GPS Location</span>
                    {selectedComplaint.location?.latitude ? (
                      <div className="text-slate-900 text-sm">
                        {selectedComplaint.location.latitude.toFixed(5)}, {selectedComplaint.location.longitude.toFixed(5)}
                        <a 
                          href={`https://www.google.com/maps/search/?api=1&query=${selectedComplaint.location.latitude},${selectedComplaint.location.longitude}`}
                          target="_blank" 
                          rel="noopener noreferrer"
                          className="ml-2 text-blue-600 hover:underline inline-flex items-center font-medium"
                        >
                          [ View on Map ]
                        </a>
                      </div>
                    ) : (
                      <p className="text-slate-900">Not Available</p>
                    )}
                  </div>
                  <div className="col-span-2">
                    <span className="text-xs text-slate-500 block uppercase font-bold">Description</span>
                    <p className="text-slate-900">{selectedComplaint.description}</p>
                  </div>
                  
                  <div className="col-span-2 bg-blue-50 border border-blue-100 p-3 rounded-lg flex justify-between items-center">
                    <div>
                      <span className="text-xs text-blue-700 block uppercase font-bold">Community Impact & Support</span>
                      <p className="text-blue-900 font-bold text-sm">👥 {selectedComplaint.support_count || 1} Citizens have reported or support this issue</p>
                    </div>
                    {selectedComplaint.supporters && selectedComplaint.supporters.length > 1 && (
                      <span className="text-xs bg-blue-200 text-blue-800 px-2.5 py-1 rounded-full font-semibold">
                        +{selectedComplaint.supporters.length - 1} Linked Citizen Reports
                      </span>
                    )}
                  </div>

                  
                  {selectedComplaint.image_url && (
                    <div className="col-span-2 mt-4">
                      <span className="text-xs text-slate-500 block uppercase font-bold mb-2">CITIZEN EVIDENCE</span>
                      <img src={selectedComplaint.image_url} alt="Citizen Evidence" className="rounded-lg max-h-64 object-cover border border-slate-200" />
                    </div>
                  )}
                </div>

                <div className="border-t border-slate-200 pt-6">
                  <h3 className="text-lg font-bold text-slate-900 mb-4">Update Status</h3>
                  
                  <form onSubmit={handleUpdate} className="space-y-4">
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <label className="block text-sm font-medium text-slate-700 mb-1">Status</label>
                        <select 
                          value={actionStatus}
                          onChange={e => setActionStatus(e.target.value)}
                          className="w-full p-2 border border-slate-300 rounded focus:ring-blue-500"
                        >
                          <option value="Assigned">Assigned</option>
                          <option value="Accepted by Officer">Accept Complaint</option>
                          <option value="In Progress">In Progress</option>
                          <option value="Work Completed">Work Completed</option>
                        </select>
                      </div>
                      
                      <div>
                        <label className="block text-sm font-medium text-slate-700 mb-1">Progress (%)</label>
                        <input 
                          type="number"
                          min="0"
                          max="100"
                          value={progress}
                          onChange={e => setProgress(e.target.value)}
                          className="w-full p-2 border border-slate-300 rounded focus:ring-blue-500"
                        />
                      </div>
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium text-slate-700 mb-1">Add Remark / Work Log</label>
                      <textarea
                        value={remark}
                        onChange={e => setRemark(e.target.value)}
                        placeholder="Describe the work done..."
                        className="w-full p-2 border border-slate-300 rounded focus:ring-blue-500 h-24"
                      ></textarea>
                    </div>

                    <div className="border-t border-slate-200 pt-4 mt-4">
                      <h4 className="text-sm font-bold text-slate-700 uppercase mb-3">WORK EVIDENCE</h4>
                      <div className="grid grid-cols-2 gap-4">
                        <div>
                          <label className="block text-sm font-medium text-slate-700 mb-1">Before Work Image</label>
                          {beforeImage ? (
                            <div className="relative inline-block">
                              <img src={beforeImage} className="h-24 object-cover rounded border border-slate-300" />
                              <button type="button" onClick={() => setBeforeImage(null)} className="absolute -top-2 -right-2 bg-red-500 text-white rounded-full w-5 h-5 flex items-center justify-center text-xs">×</button>
                            </div>
                          ) : (
                            <input 
                              type="file" 
                              accept="image/jpeg, image/png, image/webp"
                              className="w-full text-xs"
                              onChange={(e) => {
                                const file = e.target.files[0];
                                if (file) {
                                  const reader = new FileReader();
                                  reader.onloadend = () => setBeforeImage(reader.result);
                                  reader.readAsDataURL(file);
                                }
                              }}
                            />
                          )}
                        </div>
                        <div>
                          <label className="block text-sm font-medium text-slate-700 mb-1">After Work Image</label>
                          {afterImage ? (
                            <div className="relative inline-block">
                              <img src={afterImage} className="h-24 object-cover rounded border border-slate-300" />
                              <button type="button" onClick={() => setAfterImage(null)} className="absolute -top-2 -right-2 bg-red-500 text-white rounded-full w-5 h-5 flex items-center justify-center text-xs">×</button>
                            </div>
                          ) : (
                            <input 
                              type="file" 
                              accept="image/jpeg, image/png, image/webp"
                              className="w-full text-xs"
                              onChange={(e) => {
                                const file = e.target.files[0];
                                if (file) {
                                  const reader = new FileReader();
                                  reader.onloadend = () => setAfterImage(reader.result);
                                  reader.readAsDataURL(file);
                                }
                              }}
                            />
                          )}
                        </div>
                      </div>
                    </div>
                    
                    <button 
                      type="submit"
                      disabled={submitting}
                      className="w-full py-2 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded shadow-sm transition-colors disabled:opacity-50"
                    >
                      {submitting ? 'Updating...' : 'Update Complaint'}
                    </button>
                  </form>
                </div>
              </div>
            </div>
          ) : (
            <div className="h-full flex items-center justify-center bg-slate-50 border-2 border-dashed border-slate-200 rounded-xl">
              <div className="text-center p-10">
                <div className="text-4xl mb-4 text-slate-300">📋</div>
                <h3 className="text-lg font-medium text-slate-900 mb-1">No Complaint Selected</h3>
                <p className="text-slate-500">Select a complaint from the list to view details and update its status.</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
