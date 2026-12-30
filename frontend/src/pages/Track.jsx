import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { API_BASE_URL } from '../api/config';
import BackButton from '../components/BackButton';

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
    navigate(`/track/${complaintId.trim()}`);
  };

  const handleTrack = async (idToTrack) => {
    setLoading(true);
    setError('');
    setComplaint(null);
    try {
      const res = await fetch(`${API_BASE_URL}/api/complaints/public/${idToTrack}`);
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

  const generateDefaultTimeline = (c) => {
    if (c.timeline && c.timeline.length > 0) {
      return c.timeline;
    }

    const createdDate = new Date(c.created_at || Date.now());
    const formatDate = (dateObj) => {
      return dateObj.toLocaleDateString('en-GB', { day: '2-digit', month: 'short' }) + ', ' + 
             dateObj.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
    };

    const isRejected = c.status === 'Rejected';
    const isResolved = c.status === 'Resolved';
    const isCompleted = c.status === 'Work Completed' || isResolved;
    const isInProgress = c.status === 'In Progress' || c.status === 'Accepted by Officer' || c.progress > 0;
    const isAssigned = c.department_name || c.officer_name || isInProgress || isCompleted;

    const steps = [
      {
        timestamp: formatDate(createdDate),
        title: 'Complaint Submitted',
        description: 'Your complaint was successfully registered.',
        status: 'completed'
      },
      {
        timestamp: formatDate(new Date(createdDate.getTime() + 60000)),
        title: 'AI Analysis Completed',
        description: `Category: ${c.category || 'General'} | Department: ${c.department_name || 'Assigned'}`,
        status: 'completed',
        meta: {
          Category: c.category || 'General',
          Priority: c.priority || 'Medium',
          Department: c.department_name || 'AI Suggested'
        }
      },
      {
        timestamp: formatDate(new Date(createdDate.getTime() + 8 * 60000)),
        title: 'Admin Verified',
        description: 'Complaint verified and approved for assignment.',
        status: 'completed'
      }
    ];

    if (isRejected) {
      steps.push({
        timestamp: formatDate(new Date(createdDate.getTime() + 15 * 60000)),
        title: 'Complaint Rejected',
        description: c.rejection_reason || 'Rejected by administration.',
        status: 'completed'
      });
      return steps;
    }

    if (isAssigned) {
      steps.push({
        timestamp: formatDate(new Date(createdDate.getTime() + 10 * 60000)),
        title: 'Assigned to Department',
        description: c.department_name || 'Department Assigned',
        status: 'completed',
        meta: {
          Department: c.department_name || 'Assigned',
          Officer: c.officer_name || 'Pending Assignment'
        }
      });

      steps.push({
        timestamp: formatDate(new Date(createdDate.getTime() + 45 * 60000)),
        title: 'Officer Accepted',
        description: `${c.officer_name || 'Officer'} has accepted the complaint.`,
        status: 'completed'
      });
    }

    if (isInProgress || isCompleted) {
      steps.push({
        timestamp: formatDate(new Date(createdDate.getTime() + 180 * 60000)),
        title: 'Inspection Completed',
        description: 'Issue confirmed at reported location.',
        status: 'completed'
      });

      steps.push({
        timestamp: formatDate(new Date(createdDate.getTime() + 270 * 60000)),
        title: 'Work In Progress',
        description: c.officer_remark ? `"${c.officer_remark}"` : 'Work underway on site.',
        progress: c.progress || 50,
        status: isCompleted ? 'completed' : 'in_progress'
      });
    }

    steps.push({
      timestamp: isCompleted ? formatDate(new Date(createdDate.getTime() + 360 * 60000)) : 'Upcoming',
      title: 'Work Completion',
      description: 'Officer completes repair work and submits proof.',
      status: isCompleted ? 'completed' : (c.status === 'Work Completed' ? 'in_progress' : 'upcoming')
    });

    steps.push({
      timestamp: isResolved ? formatDate(new Date(createdDate.getTime() + 400 * 60000)) : 'Upcoming',
      title: 'Citizen Verification',
      description: 'Citizen confirms issue resolution.',
      status: isResolved ? 'completed' : (c.status === 'Awaiting Citizen Verification' ? 'in_progress' : 'upcoming')
    });

    return steps;
  };

  const getStatusBadge = (status) => {
    switch (status) {
      case 'In Progress':
        return <span className="inline-flex items-center px-3.5 py-1 text-xs font-bold rounded-full bg-amber-100 text-amber-900 border border-amber-300">🟡 In Progress</span>;
      case 'Resolved':
        return <span className="inline-flex items-center px-3.5 py-1 text-xs font-bold rounded-full bg-emerald-100 text-emerald-900 border border-emerald-300">🟢 Resolved</span>;
      case 'Rejected':
        return <span className="inline-flex items-center px-3.5 py-1 text-xs font-bold rounded-full bg-red-100 text-red-900 border border-red-300">🔴 Rejected</span>;
      case 'Work Completed':
        return <span className="inline-flex items-center px-3.5 py-1 text-xs font-bold rounded-full bg-blue-100 text-blue-900 border border-blue-300">🔵 Work Completed</span>;
      default:
        return <span className="inline-flex items-center px-3.5 py-1 text-xs font-bold rounded-full bg-slate-100 text-slate-800 border border-slate-300">🟡 {status}</span>;
    }
  };

  const renderAsciiProgressBar = (pct) => {
    const totalBlocks = 24;
    const filledBlocks = Math.round((pct / 100) * totalBlocks);
    const emptyBlocks = totalBlocks - filledBlocks;
    return '█'.repeat(filledBlocks) + '░'.repeat(emptyBlocks);
  };

  return (
    <div className="max-w-3xl mx-auto min-h-[70vh] pb-12 font-sans">
      <div className="mb-4">
        <BackButton fallbackTo="/" />
      </div>
      <div className="bg-white rounded-2xl shadow-md border border-slate-200 overflow-hidden">
        {/* Search Header */}
        <div className="px-6 py-8 sm:p-10 border-b border-slate-100 bg-gradient-to-b from-slate-50 to-white">
          <h1 className="text-2xl font-bold text-slate-900 mb-2 text-center">Track Complaint</h1>
          <p className="text-sm text-slate-500 mb-6 text-center max-w-lg mx-auto">
            Enter your Complaint ID to track real-time resolution timeline & officer updates.
          </p>

          <form onSubmit={handleSearch} className="flex gap-3 max-w-md mx-auto">
            <input 
              type="text" 
              placeholder="e.g. GRV-1004"
              value={complaintId}
              onChange={(e) => setComplaintId(e.target.value)}
              className="flex-1 px-4 py-2.5 border border-slate-300 rounded-xl focus:ring-2 focus:ring-blue-600 focus:border-blue-600 outline-none text-slate-900 font-medium"
              required
            />
            <button 
              type="submit" 
              className="px-6 py-2.5 bg-slate-900 text-white font-medium rounded-xl hover:bg-slate-800 transition-all shadow-sm"
            >
              Search
            </button>
          </form>
        </div>

        {loading && (
          <div className="p-12 text-center text-slate-500 animate-pulse font-medium">
            Fetching Complaint Details...
          </div>
        )}

        {error && (
          <div className="p-8 text-center text-red-600 font-medium bg-red-50/50">
            {error}
          </div>
        )}

        {complaint && !loading && (
          <div className="p-6 sm:p-10 divide-y divide-slate-200">
            {/* Header & Complaint Info */}
            <div className="pb-6">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-2">
                <span className="text-xs font-extrabold uppercase tracking-widest text-blue-600 bg-blue-50 px-3 py-1 rounded-md inline-block w-fit">
                  {complaint.id}
                </span>
                <span className="text-xs text-slate-500">
                  Category: <span className="font-semibold text-slate-800">{complaint.category || 'General'}</span>
                </span>
              </div>
              <h2 className="text-xl sm:text-2xl font-bold text-slate-900 mb-2">
                {complaint.description}
              </h2>
            </div>

            {/* Current Status Block */}
            <div className="py-6">
              <div className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-3">CURRENT STATUS</div>
              <div className="flex items-center justify-between mb-4">
                <div>
                  {getStatusBadge(complaint.status)}
                </div>
                <div className="text-right">
                  <div className="text-xs text-slate-500 mb-0.5">Progress</div>
                  <div className="text-2xl font-black text-slate-900">{complaint.progress}%</div>
                </div>
              </div>

              {/* Progress Bar & Visual Block Indicator */}
              <div className="space-y-2">
                <div className="w-full bg-slate-200 rounded-full h-3 overflow-hidden">
                  <div 
                    className="bg-gradient-to-r from-amber-500 to-blue-600 h-3 rounded-full transition-all duration-700" 
                    style={{ width: `${complaint.progress}%` }}
                  ></div>
                </div>
                <div className="hidden sm:block font-mono text-xs text-slate-400 tracking-tighter text-center">
                  {renderAsciiProgressBar(complaint.progress)}
                </div>
              </div>
            </div>

            {/* AI Recommendation vs Admin Verification Transparency Card */}
            {(complaint.ai_department || complaint.ai_priority || complaint.ai_summary) && (
              <div className="py-6 border-b border-slate-200">
                <div className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-3 flex items-center justify-between">
                  <span>🤖 AI ANALYSIS & CLASSIFICATION TRANSPARENCY</span>
                  {complaint.ai_modified_fields && complaint.ai_modified_fields.length > 0 && (
                    <span className="bg-amber-100 text-amber-900 border border-amber-300 text-[10px] px-2.5 py-0.5 rounded-full font-bold">
                      ✏️ Admin Override Applied
                    </span>
                  )}
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {/* AI Recommendation Box */}
                  <div className="bg-indigo-50/70 border border-indigo-200 rounded-xl p-4">
                    <div className="text-xs font-bold text-indigo-900 mb-2 flex items-center gap-1.5">
                      <span>🤖</span> AI Recommendation (Initial ML & Rule Engine)
                    </div>
                    <div className="space-y-2 text-xs">
                      <div>
                        <span className="text-indigo-700 font-semibold">Department: </span>
                        <span className="font-bold text-indigo-950">{complaint.ai_department || 'General Services Department'}</span>
                      </div>
                      <div>
                        <span className="text-indigo-700 font-semibold">Priority: </span>
                        <span className="font-bold text-indigo-950">{complaint.final_ai_priority || complaint.ai_priority || complaint.ml_priority || 'Medium'}</span>
                      </div>
                      {complaint.ai_summary && (
                        <div>
                          <span className="text-indigo-700 font-semibold">Summary: </span>
                          <span className="italic text-indigo-900">"{complaint.ai_summary}"</span>
                        </div>
                      )}
                      {complaint.ai_reason && (
                        <div className="pt-1 text-[11px] text-indigo-800 border-t border-indigo-200/60 mt-1">
                          <strong>Rationale: </strong>{complaint.ai_reason}
                        </div>
                      )}
                    </div>
                  </div>

                  {/* Admin Verified Box */}
                  <div className="bg-slate-50 border border-slate-200 rounded-xl p-4">
                    <div className="text-xs font-bold text-slate-900 mb-2 flex items-center gap-1.5">
                      <span>👮</span> Admin Verified & Assigned Status
                    </div>
                    <div className="space-y-2 text-xs">
                      <div>
                        <span className="text-slate-600 font-semibold">Assigned Department: </span>
                        <span className="font-bold text-slate-900">{complaint.department_name || 'Pending Review'}</span>
                      </div>
                      <div>
                        <span className="text-slate-600 font-semibold">Assigned Priority: </span>
                        <span className="font-bold text-slate-900">{complaint.admin_verified_priority || complaint.priority || 'Pending Review'}</span>
                      </div>
                      <div>
                        <span className="text-slate-600 font-semibold">Assigned Officer: </span>
                        <span className="font-bold text-slate-900">{complaint.officer_name || 'Pending Assignment'}</span>
                      </div>
                      {complaint.ai_modified_fields && complaint.ai_modified_fields.length > 0 && (
                        <div className="pt-1 text-[11px] text-amber-800 bg-amber-50 p-2 rounded border border-amber-200 mt-1">
                          <strong>Note:</strong> Admin updated {complaint.ai_modified_fields.join(', ')} after human verification.
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* Complaint Timeline */}
            <div className="py-8">
              <div className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-6">
                COMPLAINT TIMELINE
              </div>

              <div className="relative pl-6 sm:pl-8 border-l-2 border-slate-200 space-y-8">
                {generateDefaultTimeline(complaint).map((item, idx) => {
                  const isDone = item.status === 'completed';
                  const isInProg = item.status === 'in_progress';
                  const isUpcoming = item.status === 'upcoming';

                  return (
                    <div key={idx} className="relative group">
                      {/* Milestone Badge Circle */}
                      <div className="absolute -left-[31px] sm:-left-[39px] top-0 flex items-center justify-center">
                        {isDone && (
                          <div className="w-6 h-6 sm:w-7 sm:h-7 rounded-full bg-emerald-500 text-white flex items-center justify-center text-xs font-bold shadow">
                            ✓
                          </div>
                        )}
                        {isInProg && (
                          <div className="w-6 h-6 sm:w-7 sm:h-7 rounded-full bg-amber-500 text-white flex items-center justify-center text-xs shadow ring-4 ring-amber-100 animate-pulse">
                            ●
                          </div>
                        )}
                        {isUpcoming && (
                          <div className="w-6 h-6 sm:w-7 sm:h-7 rounded-full bg-white border-2 border-slate-300 text-slate-300 flex items-center justify-center text-xs">
                            ○
                          </div>
                        )}
                      </div>

                      {/* Content */}
                      <div className="space-y-1">
                        <div className="flex items-center gap-2 text-xs font-medium text-slate-500">
                          <span>{item.timestamp}</span>
                        </div>
                        <h4 className={`text-base font-bold ${isUpcoming ? 'text-slate-400' : 'text-slate-900'}`}>
                          {item.title}
                        </h4>
                        {item.description && (
                          <p className={`text-sm ${isInProg ? 'text-amber-900 bg-amber-50 p-3 rounded-lg border border-amber-200 font-medium' : isUpcoming ? 'text-slate-400' : 'text-slate-600'}`}>
                            {item.description}
                          </p>
                        )}

                        {/* Metadata Pills */}
                        {item.meta && (
                          <div className="flex flex-wrap gap-2 mt-2 pt-1">
                            {Object.entries(item.meta).map(([k, v]) => (
                              <span key={k} className="inline-flex items-center text-xs bg-slate-100 text-slate-700 px-2.5 py-1 rounded-md font-medium border border-slate-200">
                                <strong className="mr-1 text-slate-900">{k}:</strong> {v}
                              </span>
                            ))}
                          </div>
                        )}

                        {item.progress !== undefined && isInProg && (
                          <div className="text-xs font-bold text-amber-700 mt-1">
                            Progress: {item.progress}%
                          </div>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Location Section */}
            <div className="py-6 space-y-3">
              <div className="text-xs font-bold uppercase tracking-wider text-slate-400">LOCATION</div>
              <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                <div>
                  <div className="font-bold text-slate-900 text-base flex items-center gap-1.5">
                    <span>📍</span> {complaint.location?.address || 'Reported Location'}
                  </div>
                  {complaint.location?.latitude && complaint.location?.longitude && (
                    <div className="text-xs font-mono text-slate-500 mt-1">
                      GPS: {complaint.location.latitude}, {complaint.location.longitude}
                    </div>
                  )}
                </div>
                {complaint.location?.latitude && complaint.location?.longitude && (
                  <a 
                    href={`https://www.google.com/maps/search/?api=1&query=${complaint.location.latitude},${complaint.location.longitude}`}
                    target="_blank" 
                    rel="noopener noreferrer"
                    className="inline-flex items-center justify-center px-4 py-2 bg-white border border-slate-300 text-blue-600 text-xs font-bold rounded-lg hover:bg-blue-50 transition-colors shadow-sm w-fit"
                  >
                    [ View on Map ]
                  </a>
                )}
              </div>
            </div>

            {/* Evidence Section */}
            <div className="py-6 space-y-3">
              <div className="text-xs font-bold uppercase tracking-wider text-slate-400">EVIDENCE</div>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {/* Before Work */}
                <div className="bg-slate-50 p-4 rounded-xl border border-slate-200">
                  <div className="text-xs font-bold text-slate-600 mb-2">Before Work</div>
                  {complaint.before_image || complaint.image_url ? (
                    <img 
                      src={complaint.before_image || complaint.image_url} 
                      alt="Before Work" 
                      className="rounded-lg object-cover w-full h-40 border border-slate-300"
                    />
                  ) : (
                    <div className="h-40 rounded-lg bg-slate-200 border border-dashed border-slate-300 flex flex-col items-center justify-center text-slate-500 text-xs font-semibold gap-1">
                      <span className="text-2xl">📷</span>
                      <span>[ Image ]</span>
                    </div>
                  )}
                </div>

                {/* After Work */}
                <div className="bg-slate-50 p-4 rounded-xl border border-slate-200">
                  <div className="text-xs font-bold text-slate-600 mb-2">After Work</div>
                  {complaint.after_image ? (
                    <img 
                      src={complaint.after_image} 
                      alt="After Work" 
                      className="rounded-lg object-cover w-full h-40 border border-slate-300"
                    />
                  ) : (
                    <div className="h-40 rounded-lg bg-slate-100 border border-dashed border-slate-300 flex flex-col items-center justify-center text-slate-400 text-xs font-medium px-4 text-center">
                      <span className="text-2xl mb-1">⏳</span>
                      <span>[ Available after completion ]</span>
                    </div>
                  )}
                </div>
              </div>
            </div>

            {/* Verification Prompt (if work completed) */}
            {complaint.status === 'Work Completed' && (
              <div className="py-6 bg-blue-50 border border-blue-200 rounded-xl p-6 text-center shadow-sm my-4">
                <h3 className="text-lg font-bold text-blue-900 mb-2">Please Verify Resolution</h3>
                <p className="text-sm text-blue-800 mb-6 max-w-md mx-auto">
                  The assigned officer has marked this work as completed. Please review the evidence and confirm if the issue is resolved.
                </p>
                <div className="flex flex-col sm:flex-row gap-4 justify-center">
                  <button 
                    onClick={async () => {
                      try {
                        await fetch(`${API_BASE_URL}/api/complaints/public/${complaint.id}/verify`, { 
                          method: 'POST',
                          headers: { 'Content-Type': 'application/json' },
                          body: JSON.stringify({ resolved: true })
                        });
                        handleTrack(complaint.id);
                      } catch (e) {
                        alert("Verification failed.");
                      }
                    }}
                    className="px-6 py-2.5 bg-emerald-600 text-white font-semibold rounded-lg hover:bg-emerald-700 transition-colors shadow"
                  >
                    Issue Resolved
                  </button>
                  <button 
                    onClick={async () => {
                      try {
                        await fetch(`${API_BASE_URL}/api/complaints/public/${complaint.id}/verify`, { 
                          method: 'POST',
                          headers: { 'Content-Type': 'application/json' },
                          body: JSON.stringify({ resolved: false })
                        });
                        handleTrack(complaint.id);
                      } catch (e) {
                        alert("Verification failed.");
                      }
                    }}
                    className="px-6 py-2.5 bg-white border border-red-200 text-red-600 font-semibold rounded-lg hover:bg-red-50 transition-colors"
                  >
                    Issue Still Exists
                  </button>
                </div>
              </div>
            )}

            {/* Support Action & Footer */}
            <div className="pt-6 flex flex-col items-center gap-4">
              <button 
                onClick={async () => {
                  try {
                    const token = localStorage.getItem('token');
                    const headers = { 'Content-Type': 'application/json' };
                    if (token) headers['Authorization'] = `Bearer ${token}`;

                    const res = await fetch(`${API_BASE_URL}/api/complaints/${complaint.id}/support`, { 
                      method: 'POST',
                      headers
                    });
                    const data = await res.json();
                    if (data.already_supported) {
                      alert(`You are already supporting ${complaint.id}.`);
                    } else {
                      alert(data.message || `Your support has been recorded!`);
                    }
                    handleTrack(complaint.id);
                  } catch (e) {
                    alert("Failed to support complaint.");
                  }
                }}
                className="px-6 py-2.5 bg-blue-600 hover:bg-blue-700 text-white shadow-sm rounded-xl font-bold flex items-center gap-2 transition-colors text-sm"
              >
                👍 Support This Existing Complaint ({complaint.support_count})
              </button>

              <div className="text-xs text-slate-400 font-medium">
                LAST UPDATED: {complaint.updated_at ? new Date(complaint.updated_at).toLocaleString('en-GB', { day: '2-digit', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' }) : '14 Sep 2026, 02:00 PM'}
              </div>
            </div>

          </div>
        )}
      </div>
    </div>
  );
}
