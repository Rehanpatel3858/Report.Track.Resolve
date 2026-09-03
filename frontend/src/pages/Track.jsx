import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';

export default function Track() {
  const { id: routeId } = useParams();
  const navigate = useNavigate();
  const [complaintId, setComplaintId] = useState(routeId || '');
  const [complaint, setComplaint] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (routeId) {
      handleTrack(routeId);
    }
  }, [routeId]);

  const handleSearch = (e) => {
    e.preventDefault();
    if (!complaintId.trim()) return;
    navigate(`/track/${complaintId}`);
  };

  const handleTrack = async (idToTrack) => {
    setLoading(true);
    setError('');
    setComplaint(null);
    try {
      const res = await fetch(`http://localhost:8000/api/complaints/public/${idToTrack}`);
      if (!res.ok) {
        if (res.status === 404) throw new Error('Complaint not found.');
        throw new Error('Failed to fetch complaint details.');
      }
      const data = await res.json();
      setComplaint(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto min-h-[70vh]">
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
        <div className="px-6 py-8 sm:p-10 border-b border-slate-100">
          <h1 className="text-2xl font-bold text-slate-900 mb-2 text-center">Track Complaint</h1>
          <p className="text-sm text-slate-500 mb-8 text-center max-w-lg mx-auto">
            Enter your Complaint ID to track its progress. Only public information is displayed for privacy.
          </p>

          <form onSubmit={handleSearch} className="flex gap-3 max-w-md mx-auto">
            <input 
              type="text" 
              placeholder="e.g. GRV-1001"
              value={complaintId}
              onChange={(e) => setComplaintId(e.target.value)}
              className="flex-1 px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-600 focus:border-blue-600 outline-none"
              required
            />
            <button 
              type="submit" 
              className="px-6 py-2 bg-slate-900 text-white font-medium rounded-lg hover:bg-slate-800 transition-colors"
            >
              Search
            </button>
          </form>
        </div>

        {loading && (
          <div className="p-12 text-center text-slate-500 animate-pulse">
            Searching...
          </div>
        )}

        {error && (
          <div className="p-8 text-center text-red-600 font-medium">
            {error}
          </div>
        )}

        {complaint && !loading && (
          <div className="p-6 sm:p-10 bg-slate-50">
            <div className="flex justify-between items-start mb-6">
              <div>
                <h2 className="text-xl font-bold text-slate-900">{complaint.id}</h2>
                <span className="inline-block mt-2 px-3 py-1 bg-blue-100 text-blue-800 text-xs font-semibold rounded-full">
                  {complaint.status}
                </span>
              </div>
              <div className="text-right">
                <div className="text-sm text-slate-500 mb-1">Progress</div>
                <div className="text-2xl font-bold text-slate-900">{complaint.progress}%</div>
              </div>
            </div>

            {/* Progress Bar */}
            <div className="w-full bg-slate-200 rounded-full h-2.5 mb-8">
              <div className="bg-blue-600 h-2.5 rounded-full transition-all duration-500" style={{ width: `${complaint.progress}%` }}></div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
              <div className="space-y-4">
                <div>
                  <div className="text-sm font-medium text-slate-500">Category</div>
                  <div className="text-slate-900 font-medium">{complaint.category}</div>
                </div>
                <div>
                  <div className="text-sm font-medium text-slate-500">General Location</div>
                  <div className="text-slate-900">{complaint.location?.address || 'Not specified'}</div>
                  {complaint.location?.latitude && (
                    <a 
                      href={`https://www.google.com/maps/search/?api=1&query=${complaint.location.latitude},${complaint.location.longitude}`}
                      target="_blank" 
                      rel="noopener noreferrer"
                      className="text-xs text-blue-600 hover:underline inline-flex items-center mt-1 font-medium"
                    >
                      [ View on Map ]
                    </a>
                  )}
                </div>
                <div>
                  <div className="text-sm font-medium text-slate-500">Reported On</div>
                  <div className="text-slate-900">{new Date(complaint.created_at).toLocaleDateString()}</div>
                </div>
              </div>
              <div className="space-y-4">
                <div>
                  <div className="text-sm font-medium text-slate-500">Assigned Department</div>
                  <div className="text-slate-900 font-medium">{complaint.department_name || 'Unassigned'}</div>
                </div>
                <div>
                  <div className="text-sm font-medium text-slate-500">Priority</div>
                  <div className={`font-medium ${
                    complaint.priority === 'Critical' ? 'text-red-600' : 
                    complaint.priority === 'High' ? 'text-orange-600' : 'text-green-600'
                  }`}>
                    {complaint.priority}
                  </div>
                </div>
                <div>
                  <div className="text-sm font-medium text-slate-500">Supporters</div>
                  <div className="text-slate-900">{complaint.support_count} Citizens</div>
                </div>
              </div>
            </div>

            <div className="mt-8 pt-6 border-t border-slate-200">
              <h3 className="text-sm font-medium text-slate-900 mb-4">Public Description</h3>
              <p className="text-slate-600 italic bg-white p-4 rounded-lg border border-slate-200">
                "{complaint.description}"
              </p>
            </div>
            
            {(complaint.image_url || complaint.before_image || complaint.after_image) && (
              <div className="mt-6 border-t border-slate-200 pt-6">
                <h3 className="text-sm font-medium text-slate-900 mb-4">Evidences & Logs</h3>
                
                {complaint.image_url && (
                  <div className="mb-6">
                    <h4 className="text-xs font-bold text-slate-500 uppercase tracking-wide mb-2">Original Evidence</h4>
                    <img src={complaint.image_url} alt="Original Complaint" className="rounded-lg w-full max-w-md border border-slate-200 shadow-sm" />
                  </div>
                )}
                
                {(complaint.before_image || complaint.after_image) && (
                  <div className="bg-slate-100 p-4 rounded-lg border border-slate-200">
                    <h4 className="text-xs font-bold text-slate-500 uppercase tracking-wide mb-3">Officer Work Proof</h4>
                    
                    {complaint.officer_remark && (
                      <p className="text-sm text-slate-700 mb-4 italic">"{complaint.officer_remark}"</p>
                    )}

                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      {complaint.before_image && (
                        <div>
                          <span className="text-xs text-slate-500 mb-1 block">Before</span>
                          <img src={complaint.before_image} alt="Before" className="rounded object-cover w-full h-32 border border-slate-300" />
                        </div>
                      )}
                      {complaint.after_image && (
                        <div>
                          <span className="text-xs text-slate-500 mb-1 block">After</span>
                          <img src={complaint.after_image} alt="After" className="rounded object-cover w-full h-32 border border-slate-300" />
                        </div>
                      )}
                    </div>
                  </div>
                )}
              </div>
            )}
            
            {complaint.status === 'Work Completed' && (
              <div className="mt-8 bg-blue-50 border border-blue-200 rounded-lg p-6 text-center shadow-sm">
                <h3 className="text-lg font-bold text-blue-900 mb-2">Please Verify Resolution</h3>
                <p className="text-sm text-blue-800 mb-6 max-w-md mx-auto">
                  The assigned officer has marked this work as completed. Please review the evidence and confirm if the issue is resolved.
                </p>
                <div className="flex flex-col sm:flex-row gap-4 justify-center">
                  <button 
                    onClick={async () => {
                      try {
                        await fetch(`http://localhost:8000/api/complaints/public/${complaint.id}/verify`, { 
                          method: 'POST',
                          headers: { 'Content-Type': 'application/json' },
                          body: JSON.stringify({ resolved: true })
                        });
                        handleTrack(complaint.id);
                      } catch (e) {
                        alert("Verification failed.");
                      }
                    }}
                    className="px-6 py-2.5 bg-green-600 text-white font-medium rounded-lg hover:bg-green-700 transition-colors"
                  >
                    Issue Resolved
                  </button>
                  <button 
                    onClick={async () => {
                      try {
                        await fetch(`http://localhost:8000/api/complaints/public/${complaint.id}/verify`, { 
                          method: 'POST',
                          headers: { 'Content-Type': 'application/json' },
                          body: JSON.stringify({ resolved: false })
                        });
                        handleTrack(complaint.id);
                      } catch (e) {
                        alert("Verification failed.");
                      }
                    }}
                    className="px-6 py-2.5 bg-white border border-red-200 text-red-600 font-medium rounded-lg hover:bg-red-50 transition-colors"
                  >
                    Issue Still Exists
                  </button>
                </div>
              </div>
            )}
            
            <div className="mt-6 flex justify-center">
              <button 
                onClick={async () => {
                  try {
                    await fetch(`http://localhost:8000/api/complaints/${complaint.id}/support`, { method: 'POST' });
                    // Refresh data
                    handleTrack(complaint.id);
                  } catch (e) {
                    alert("Failed to support.");
                  }
                }}
                className="px-6 py-2 bg-white border border-slate-300 shadow-sm rounded-lg text-slate-700 hover:bg-slate-50 font-medium"
              >
                👍 Support this Issue
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
