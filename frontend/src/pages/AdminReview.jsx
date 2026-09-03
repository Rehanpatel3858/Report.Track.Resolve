import { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';

export default function AdminReview() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [complaint, setComplaint] = useState(null);
  const [departments, setDepartments] = useState([]);
  const [officers, setOfficers] = useState([]);
  const [loading, setLoading] = useState(true);
  
  // Assignment Form State
  const [priority, setPriority] = useState('Medium');
  const [departmentId, setDepartmentId] = useState('');
  const [officerId, setOfficerId] = useState('');
  const [adminRemark, setAdminRemark] = useState('');
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const token = localStorage.getItem('token');
        const headers = { 'Authorization': `Bearer ${token}` };
        
        // Mark as under review
        await fetch(`http://localhost:8000/api/admin/complaints/${id}/review`, { 
          method: 'PUT',
          headers
        });

        // Fetch complaint details and departments
        const [compRes, deptRes] = await Promise.all([
          fetch(`http://localhost:8000/api/complaints/${id}`, { headers }),
          fetch('http://localhost:8000/api/admin/departments', { headers })
        ]);
        
        if (compRes.ok) {
          const c = await compRes.json();
          setComplaint(c);
          setPriority(c.ai_priority || 'Medium');
        }
        
        if (deptRes.ok) {
          setDepartments(await deptRes.json());
        }
      } catch (e) {
        console.error("Failed to fetch review data", e);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [id]);

  // Fetch officers when department changes
  useEffect(() => {
    const fetchOfficers = async () => {
      if (!departmentId) {
        setOfficers([]);
        return;
      }
      try {
        const token = localStorage.getItem('token');
        const headers = { 'Authorization': `Bearer ${token}` };
        const res = await fetch(`http://localhost:8000/api/admin/departments/${departmentId}/officers`, { headers });
        if (res.ok) {
          setOfficers(await res.json());
        }
      } catch (e) {
        console.error("Failed to fetch officers", e);
      }
    };
    fetchOfficers();
  }, [departmentId]);

  const handleAssign = async (e) => {
    e.preventDefault();
    if (!departmentId || !officerId) {
      alert("Please select a department and an officer.");
      return;
    }
    
    setSubmitting(true);
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`http://localhost:8000/api/admin/complaints/${id}/assign`, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          priority,
          department_id: departmentId,
          officer_id: officerId,
          admin_remark: adminRemark
        })
      });
      
      if (res.ok) {
        navigate('/admin');
      } else {
        alert("Assignment failed. Please try again.");
      }
    } catch (e) {
      console.error("Failed to assign complaint", e);
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) return <div className="p-10 text-center text-slate-500 animate-pulse">Loading Complaint Details...</div>;
  if (!complaint) return <div className="p-10 text-center text-red-500">Complaint not found.</div>;

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4 border-b border-slate-200 pb-5">
        <Link to="/admin" className="p-2 bg-slate-100 hover:bg-slate-200 text-slate-600 rounded-full transition-colors">
          ←
        </Link>
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Review Complaint: {complaint.id}</h1>
          <p className="text-sm text-slate-500 mt-1">Status: {complaint.status}</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 space-y-4">
          <h2 className="text-lg font-semibold border-b pb-2 mb-4">Complaint Details</h2>
          
          <div>
            <span className="text-sm text-slate-500 block">Description</span>
            <p className="text-slate-900 font-medium">{complaint.description}</p>
          </div>
          
          <div className="grid grid-cols-2 gap-4 mt-4">
            <div>
              <span className="text-sm text-slate-500 block">Category</span>
              <p className="text-slate-900">{complaint.category || 'N/A'}</p>
            </div>
            <div>
              <span className="text-sm text-slate-500 block">Submitted On</span>
              <p className="text-slate-900">{new Date(complaint.created_at).toLocaleString()}</p>
            </div>
            <div className="col-span-2">
              <span className="text-sm text-slate-500 block">Location</span>
              <p className="text-slate-900">{complaint.location?.address || 'Unknown'}</p>
              {complaint.location?.latitude && (
                <div className="text-xs text-slate-500 mt-1">
                  GPS: {complaint.location.latitude.toFixed(5)}, {complaint.location.longitude.toFixed(5)}
                  <a 
                    href={`https://www.google.com/maps/search/?api=1&query=${complaint.location.latitude},${complaint.location.longitude}`}
                    target="_blank" 
                    rel="noopener noreferrer"
                    className="ml-2 text-blue-600 hover:underline inline-flex items-center"
                  >
                    [ View on Map ]
                  </a>
                </div>
              )}
            </div>
            <div>
              <span className="text-sm text-slate-500 block">Citizen ID</span>
              <p className="text-slate-900">{complaint.citizen_id}</p>
            </div>
          </div>
          
          {/* EVIDENCE SECTIONS */}
          {(complaint.image_url || complaint.before_image || complaint.after_image) && (
            <div className="mt-6 border-t border-slate-200 pt-4 space-y-4">
              {complaint.image_url && (
                <div>
                  <h3 className="text-sm font-bold text-slate-700 uppercase tracking-wide mb-2">CITIZEN EVIDENCE</h3>
                  <img src={complaint.image_url} alt="Citizen Evidence" className="rounded-lg w-full max-h-64 object-cover border border-slate-200 shadow-sm" />
                </div>
              )}

              {(complaint.before_image || complaint.after_image) && (
                <div className="pt-2">
                  <h3 className="text-sm font-bold text-slate-700 uppercase tracking-wide mb-2">OFFICER EVIDENCE</h3>
                  <div className="grid grid-cols-2 gap-4">
                    {complaint.before_image && (
                      <div>
                        <span className="text-xs text-slate-500 mb-1 block">Before Work:</span>
                        <img src={complaint.before_image} alt="Before" className="rounded-lg w-full max-h-40 object-cover border border-slate-200" />
                      </div>
                    )}
                    {complaint.after_image && (
                      <div>
                        <span className="text-xs text-slate-500 mb-1 block">After Work:</span>
                        <img src={complaint.after_image} alt="After" className="rounded-lg w-full max-h-40 object-cover border border-slate-200" />
                      </div>
                    )}
                  </div>
                  {complaint.officer_remark && (
                    <div className="mt-3 bg-slate-50 p-3 rounded text-sm text-slate-700 border border-slate-200">
                      <strong>Officer Remark:</strong> {complaint.officer_remark}
                    </div>
                  )}
                </div>
              )}
            </div>
          )}
          
          {complaint.ai_category && (
            <div className="bg-blue-50 border border-blue-100 p-5 rounded-lg mt-6">
              <h3 className="font-bold text-blue-900 mb-4 flex items-center gap-2">
                🤖 AI ANALYSIS
              </h3>
              <div className="grid grid-cols-2 gap-y-3 gap-x-4 text-sm">
                <div>
                  <span className="text-blue-700 font-semibold block">Category:</span>
                  <span className="text-blue-900">{complaint.ai_category}</span>
                </div>
                <div>
                  <span className="text-blue-700 font-semibold block">AI Priority:</span>
                  <span className={`font-bold ${complaint.ai_priority === 'Critical' ? 'text-red-600' : 'text-blue-900'}`}>{complaint.ai_priority}</span>
                </div>
                <div className="col-span-2">
                  <span className="text-blue-700 font-semibold block">AI Suggested Department:</span>
                  <span className="text-blue-900">{complaint.ai_department}</span>
                </div>
                {complaint.ai_summary && (
                  <div className="col-span-2 mt-2">
                    <span className="text-blue-700 font-semibold block">AI Summary:</span>
                    <span className="text-blue-900 italic">"{complaint.ai_summary}"</span>
                  </div>
                )}
                {complaint.ai_reason && (
                  <div className="col-span-2 mt-2">
                    <span className="text-blue-700 font-semibold block">AI Reason:</span>
                    <span className="text-blue-900">{complaint.ai_reason}</span>
                  </div>
                )}
                <div className="col-span-2 mt-2 pt-2 border-t border-blue-200">
                  <span className="text-blue-700 font-semibold">Confidence: </span>
                  <span className="text-blue-900">{Math.round(complaint.ai_confidence * 100)}%</span>
                </div>
              </div>
            </div>
          )}
        </div>

        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
          <h2 className="text-lg font-semibold border-b pb-2 mb-4">ADMIN DECISION</h2>
          
          <form onSubmit={handleAssign} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Priority</label>
              <select 
                value={priority}
                onChange={e => setPriority(e.target.value)}
                className="w-full p-2.5 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500"
              >
                <option value="Low">Low</option>
                <option value="Medium">Medium</option>
                <option value="High">High</option>
                <option value="Critical">Critical</option>
              </select>
            </div>
            
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Department</label>
              <select 
                value={departmentId}
                onChange={e => setDepartmentId(e.target.value)}
                className="w-full p-2.5 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                required
              >
                <option value="">-- Select Department --</option>
                {departments.map(d => (
                  <option key={d.id} value={d.id}>{d.name}</option>
                ))}
              </select>
            </div>
            
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Officer</label>
              <select 
                value={officerId}
                onChange={e => setOfficerId(e.target.value)}
                className="w-full p-2.5 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                disabled={!departmentId || officers.length === 0}
                required
              >
                <option value="">-- Select Officer --</option>
                {officers.map(o => (
                  <option key={o.id} value={o.id}>{o.name}</option>
                ))}
              </select>
              {departmentId && officers.length === 0 && (
                <p className="text-xs text-red-500 mt-1">No officers found for this department.</p>
              )}
            </div>
            
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Admin Remark</label>
              <textarea 
                value={adminRemark}
                onChange={e => setAdminRemark(e.target.value)}
                className="w-full p-2.5 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 h-24"
                placeholder="Instructions for the officer..."
              ></textarea>
            </div>
            
            <button 
              type="submit"
              disabled={submitting}
              className="w-full py-3 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-lg shadow-sm transition-colors disabled:opacity-50"
            >
              {submitting ? 'Assigning...' : 'Assign Complaint'}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
