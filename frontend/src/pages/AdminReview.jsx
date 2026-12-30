import { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { API_BASE_URL } from '../api/config';
import BackButton from '../components/BackButton';
import { getAuthToken, clearAuthSession } from '../utils/auth';

export default function AdminReview() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [complaint, setComplaint] = useState(null);
  const [departments, setDepartments] = useState([]);
  const [officers, setOfficers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  // Assignment Form State
  const [priority, setPriority] = useState('Medium');
  const [departmentId, setDepartmentId] = useState('');
  const [officerId, setOfficerId] = useState('');
  const [adminRemark, setAdminRemark] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [isEditing, setIsEditing] = useState(false);

  // Rejection State
  const [showRejectModal, setShowRejectModal] = useState(false);
  const [rejectionReason, setRejectionReason] = useState('');
  const [rejecting, setRejecting] = useState(false);

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      setError(null);
      try {
        const token = getAuthToken();
        if (!token) {
          clearAuthSession();
          navigate('/admin/login', { replace: true });
          return;
        }
        const headers = { 'Authorization': `Bearer ${token}` };
        
        // Mark as under review
        const revRes = await fetch(`${API_BASE_URL}/api/admin/complaints/${id}/review`, { 
          method: 'PUT',
          headers
        });
        if (revRes.status === 401 || revRes.status === 403) {
          clearAuthSession();
          navigate('/admin/login', { replace: true });
          return;
        }

        // Fetch complaint details and departments
        const [compRes, deptRes] = await Promise.all([
          fetch(`${API_BASE_URL}/api/complaints/${id}`, { headers }),
          fetch(`${API_BASE_URL}/api/admin/departments`, { headers })
        ]);
        
        let cData = null;
        if (compRes.ok) {
          cData = await compRes.json();
          setComplaint(cData);
        } else {
          throw new Error(`GET /api/complaints/${id} returned HTTP ${compRes.status}`);
        }

        if (deptRes.ok) {
          setDepartments(await deptRes.json());
        }

        // Fetch AI recommendation if not attached
        let aiRec = cData?.ai_recommendation;
        if (!aiRec && cData) {
          const recRes = await fetch(`${API_BASE_URL}/api/admin/complaints/${id}/ai-recommendation`, {
            method: 'POST',
            headers
          });
          if (recRes.ok) {
            aiRec = await recRes.json();
            setComplaint(prev => ({ ...prev, ai_recommendation: aiRec }));
          }
        }

        // Pre-fill form from AI Recommendation or existing assignment
        if (cData) {
          const defaultPrio = cData.priority || cData.final_ai_priority || aiRec?.final_ai_priority || aiRec?.priority || cData.ai_priority || cData.ml_priority || 'Medium';
          setPriority(defaultPrio);
          const deptId = cData.department_id || aiRec?.suggested_department_id || 'D1';
          setDepartmentId(deptId);
          setAdminRemark(cData.admin_remark || aiRec?.admin_remark || '');
        }

      } catch (e) {
        console.error("Failed to fetch review data", e);
        setError({
          endpoint: `${API_BASE_URL}/api/complaints/${id}`,
          message: e.message || 'Failed to connect to backend server'
        });
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [id]);

  // Fetch officers when department changes (Department-Officer Dependency Rule)
  useEffect(() => {
    const fetchOfficers = async () => {
      if (!departmentId) {
        setOfficers([]);
        setOfficerId('');
        return;
      }
      try {
        const token = getAuthToken();
        if (!token) return;
        const headers = { 'Authorization': `Bearer ${token}` };
        const res = await fetch(`${API_BASE_URL}/api/admin/departments/${departmentId}/officers`, { headers });
        if (res.ok) {
          const officerList = await res.json();
          setOfficers(officerList);
          
          // Select officer matching AI recommendation or existing officer, or default to lowest workload
          const aiOfficerId = complaint?.ai_recommendation?.suggested_officer_id;
          const matchingOfficer = officerList.find(o => o.id === (complaint?.officer_id || aiOfficerId));
          if (matchingOfficer) {
            setOfficerId(matchingOfficer.id);
          } else if (officerList.length > 0) {
            setOfficerId(officerList[0].id);
          } else {
            setOfficerId('');
          }
        }
      } catch (e) {
        console.error("Failed to fetch officers", e);
      }
    };
    fetchOfficers();
  }, [departmentId, complaint]);

  const handleApproveAndAssign = async (e) => {
    e.preventDefault();
    if (!departmentId || !officerId) {
      alert("Please select a department and an officer.");
      return;
    }
    
    setSubmitting(true);
    try {
      const token = getAuthToken();
      if (!token) {
        clearAuthSession();
        navigate('/admin/login', { replace: true });
        return;
      }
      const res = await fetch(`${API_BASE_URL}/api/admin/complaints/${id}/approve`, {
        method: 'POST',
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
        const updated = await res.json();
        setComplaint(updated);
        alert(`Complaint ${id} successfully approved & assigned to ${updated.officer_name} (${updated.department_name}).`);
        navigate('/admin');
      } else {
        const err = await res.json();
        alert(err.detail || "Assignment failed. Please try again.");
      }
    } catch (e) {
      console.error("Failed to approve complaint", e);
    } finally {
      setSubmitting(false);
    }
  };

  const handleRejectComplaint = async () => {
    if (!rejectionReason.trim()) {
      alert("Please enter a reason for rejection.");
      return;
    }

    setRejecting(true);
    try {
      const token = getAuthToken();
      if (!token) {
        clearAuthSession();
        navigate('/admin/login', { replace: true });
        return;
      }
      const res = await fetch(`${API_BASE_URL}/api/admin/complaints/${id}/reject`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ rejection_reason: rejectionReason })
      });
      
      if (res.ok) {
        const updated = await res.json();
        setComplaint(updated);
        setShowRejectModal(false);
        alert(`Complaint ${id} has been rejected.`);
        navigate('/admin');
      } else {
        const err = await res.json();
        alert(err.detail || "Rejection failed.");
      }
    } catch (e) {
      console.error("Failed to reject complaint", e);
    } finally {
      setRejecting(false);
    }
  };

  const handleDuplicateOverride = async (confirmDuplicate) => {
    try {
      const token = getAuthToken();
      if (!token) {
        clearAuthSession();
        navigate('/admin/login', { replace: true });
        return;
      }
      const res = await fetch(`${API_BASE_URL}/api/admin/complaints/${id}/duplicate-override`, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ confirm_duplicate: confirmDuplicate })
      });
      if (res.ok) {
        const updated = await res.json();
        setComplaint(updated);
        alert(confirmDuplicate ? "Complaint marked as confirmed duplicate." : "Complaint marked as unique/different issue.");
      } else {
        alert("Failed to override duplicate status.");
      }
    } catch (e) {
      console.error("Failed to override duplicate status", e);
    }
  };

  if (loading) return <div className="p-10 text-center text-slate-500 animate-pulse">Loading Complaint & AI Recommendation...</div>;
  if (!complaint) return <div className="p-10 text-center text-red-500">Complaint not found.</div>;

  const aiRec = complaint.ai_recommendation || {};
  const isAssigned = complaint.status === 'Assigned' || complaint.status === 'In Progress' || complaint.status === 'Work Completed' || complaint.status === 'Resolved';
  const isRejected = complaint.status === 'Rejected';

  return (
    <div className="space-y-6 max-w-6xl mx-auto">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-slate-200 pb-5">
        <div className="flex items-center gap-4">
          <BackButton fallbackTo="/admin" />
          <div>
            <div className="flex items-center gap-3">
              <h1 className="text-2xl font-bold text-slate-900">Review Complaint: {complaint.id}</h1>
              <span className={`px-3 py-1 text-xs font-bold rounded-full ${
                isAssigned ? 'bg-green-100 text-green-800' :
                isRejected ? 'bg-red-100 text-red-800' : 'bg-amber-100 text-amber-800'
              }`}>
                {complaint.status}
              </span>
            </div>
            <p className="text-sm text-slate-500 mt-1">Submitted on {new Date(complaint.created_at).toLocaleString()}</p>
          </div>
        </div>

        {/* Action Header Pills */}
        <div className="flex gap-2">
          {!isAssigned && !isRejected && (
            <button
              onClick={() => setShowRejectModal(true)}
              className="px-4 py-2 bg-red-50 hover:bg-red-100 text-red-700 text-sm font-semibold rounded-lg border border-red-200 transition-colors"
            >
              ✕ Reject Complaint
            </button>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        
        {/* LEFT COLUMN: Complaint Details & AI Recommendation Card */}
        <div className="space-y-6">
          
          {/* Complaint Details */}
          <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 space-y-4">
            <h2 className="text-lg font-semibold border-b pb-2 mb-4 text-slate-900">Complaint Description & Location</h2>
            
            <div>
              <span className="text-xs font-bold text-slate-500 block uppercase">Issue Description</span>
              <p className="text-slate-900 font-medium text-base mt-1">{complaint.description}</p>
            </div>
            
            <div className="grid grid-cols-2 gap-4 mt-4 text-sm">
              <div>
                <span className="text-xs font-bold text-slate-500 block uppercase">Reported Category</span>
                <p className="text-slate-900">{complaint.category || 'General'}</p>
              </div>
              <div>
                <span className="text-xs font-bold text-slate-500 block uppercase">Community Supporters</span>
                <p className="text-blue-700 font-bold">👥 {complaint.support_count || 1} Citizens</p>
              </div>
              <div className="col-span-2">
                <span className="text-xs font-bold text-slate-500 block uppercase">Location</span>
                <p className="text-slate-900">{complaint.location?.address || 'Unknown'}</p>
                {complaint.location?.latitude && (
                  <div className="text-xs text-slate-500 mt-1">
                    GPS: {complaint.location.latitude.toFixed(5)}, {complaint.location.longitude.toFixed(5)}
                    <a 
                      href={`https://www.google.com/maps/search/?api=1&query=${complaint.location.latitude},${complaint.location.longitude}`}
                      target="_blank" 
                      rel="noopener noreferrer"
                      className="ml-2 text-blue-600 hover:underline inline-flex items-center font-medium"
                    >
                      [ View on Map ]
                    </a>
                  </div>
                )}
              </div>
            </div>

            {/* Evidence Image */}
            {complaint.image_url && (
              <div className="mt-4 pt-4 border-t border-slate-100">
                <span className="text-xs font-bold text-slate-500 block uppercase mb-2">Uploaded Evidence Photo</span>
                <img src={complaint.image_url} alt="Evidence" className="rounded-lg w-full max-h-60 object-cover border border-slate-200 shadow-sm" />
              </div>
            )}
          </div>

          {/* 🤖 AI ASSIGNMENT RECOMMENDATION CARD */}
          <div className="bg-gradient-to-br from-blue-900 via-slate-900 to-indigo-950 text-white rounded-xl shadow-md p-6 space-y-5 border border-blue-800 relative overflow-hidden">
            <div className="flex justify-between items-center border-b border-blue-800/80 pb-3">
              <div className="flex items-center gap-2">
                <span className="text-2xl">🤖</span>
                <div>
                  <h3 className="font-bold text-lg text-blue-100">AI ASSIGNMENT RECOMMENDATION</h3>
                  <p className="text-xs text-blue-300">Powered by Google Gemini AI Analysis</p>
                </div>
              </div>
              <div className="text-right">
                <span className="text-xs text-blue-300 block font-medium">Confidence</span>
                <span className="text-lg font-extrabold text-green-400">{Math.round((aiRec.confidence || 0.90) * 100)}%</span>
              </div>
            </div>

            {/* Suspicious Verification Alert */}
            {aiRec.verification_required && (
              <div className="bg-red-950/80 border border-red-500/80 rounded-lg p-3 text-red-200 text-xs space-y-1">
                <div className="font-bold flex items-center gap-1.5 text-red-300">
                  <span>⚠️ VERIFICATION REQUIRED</span>
                </div>
                <p>Potential anomaly or unclear details detected in complaint description/image.</p>
                {aiRec.suspicious_indicators?.map((ind, i) => (
                  <div key={i} className="text-red-300 pl-3 italic">• {ind}</div>
                ))}
              </div>
            )}

            {/* HYBRID MODEL BREAKDOWN */}
            <div className="bg-white/5 rounded-lg p-3.5 border border-white/10 space-y-3 text-xs">
              <div className="font-semibold text-blue-200 uppercase tracking-wider text-[11px] border-b border-white/10 pb-1.5 flex justify-between items-center">
                <span>Hybrid Intelligence Routing Engine</span>
                <div className="flex items-center gap-2">
                  <span className="bg-indigo-900/90 text-indigo-200 border border-indigo-500/50 px-2 py-0.5 rounded-full font-mono text-[10px]">
                    🌐 {aiRec.detected_language || 'Multilingual'}
                  </span>
                  <span className="text-emerald-400 font-mono">TF-IDF + LinearSVM + Gemini</span>
                </div>
              </div>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {/* ML Model Signals (Dept + Priority) */}
                <div className="bg-slate-950/60 p-2.5 rounded border border-slate-700/60 space-y-1.5">
                  <div className="flex justify-between items-center text-slate-300">
                    <span className="font-bold text-amber-300 flex items-center gap-1">📊 ML Dual Classifier</span>
                    <span className="font-mono text-emerald-400 font-bold">{Math.round((aiRec.ml_confidence || aiRec.confidence || 0.94) * 100)}% Conf</span>
                  </div>
                  <div>
                    <span className="text-[10px] text-slate-400 block uppercase">Department Prediction</span>
                    <div className="font-semibold text-white text-xs">{aiRec.ml_department || aiRec.suggested_department_name}</div>
                  </div>
                  <div>
                    <span className="text-[10px] text-slate-400 block uppercase">Severity Priority Prediction</span>
                    <div className="flex items-center gap-2 mt-0.5">
                      <span className={`px-2 py-0.5 rounded text-[11px] font-bold ${
                        (aiRec.ml_priority || 'MEDIUM').toUpperCase() === 'CRITICAL' ? 'bg-red-600 text-white' :
                        (aiRec.ml_priority || 'MEDIUM').toUpperCase() === 'HIGH' ? 'bg-orange-600 text-white' :
                        (aiRec.ml_priority || 'MEDIUM').toUpperCase() === 'LOW' ? 'bg-emerald-600 text-white' :
                        'bg-amber-500 text-black'
                      }`}>
                        {(aiRec.ml_priority || 'MEDIUM').toUpperCase() === 'CRITICAL' ? '🔴 CRITICAL' :
                         (aiRec.ml_priority || 'MEDIUM').toUpperCase() === 'HIGH' ? '🟠 HIGH' :
                         (aiRec.ml_priority || 'MEDIUM').toUpperCase() === 'LOW' ? '🟢 LOW' : '🟡 MEDIUM'}
                      </span>
                      <span className="text-[10px] text-slate-300 font-mono">({Math.round((aiRec.ml_priority_confidence || 0.85) * 100)}% Prio Conf)</span>
                    </div>
                  </div>
                  {aiRec.ml_supporting_signals && aiRec.ml_supporting_signals.length > 0 && (
                    <div className="flex flex-wrap gap-1 mt-1">
                      {aiRec.ml_supporting_signals.map((sig, i) => (
                        <span key={i} className="bg-amber-950/80 text-amber-200 border border-amber-800/60 text-[10px] px-1.5 py-0.5 rounded font-mono">
                          #{sig}
                        </span>
                      ))}
                    </div>
                  )}
                </div>

                {/* Gemini Model Signals (Dept + Priority) */}
                <div className="bg-slate-950/60 p-2.5 rounded border border-slate-700/60 space-y-1.5">
                  <div className="flex justify-between items-center text-slate-300">
                    <span className="font-bold text-cyan-300 flex items-center gap-1">✨ Gemini Semantic AI</span>
                    <span className="font-mono text-emerald-400 font-bold">{Math.round((aiRec.gemini_confidence || 0.91) * 100)}% Conf</span>
                  </div>
                  <div>
                    <span className="text-[10px] text-slate-400 block uppercase">Department Recommendation</span>
                    <div className="font-semibold text-white text-xs">{aiRec.gemini_department || aiRec.suggested_department_name}</div>
                  </div>
                  <div>
                    <span className="text-[10px] text-slate-400 block uppercase">Semantic Severity Priority</span>
                    <span className={`inline-block px-2 py-0.5 rounded text-[11px] font-bold mt-0.5 ${
                      (aiRec.gemini_priority || aiRec.priority || 'MEDIUM').toUpperCase() === 'CRITICAL' ? 'bg-red-600 text-white' :
                      (aiRec.gemini_priority || aiRec.priority || 'MEDIUM').toUpperCase() === 'HIGH' ? 'bg-orange-600 text-white' :
                      (aiRec.gemini_priority || aiRec.priority || 'MEDIUM').toUpperCase() === 'LOW' ? 'bg-emerald-600 text-white' :
                      'bg-amber-500 text-black'
                    }`}>
                      {(aiRec.gemini_priority || aiRec.priority || 'MEDIUM').toUpperCase() === 'CRITICAL' ? '🔴 CRITICAL' :
                       (aiRec.gemini_priority || aiRec.priority || 'MEDIUM').toUpperCase() === 'HIGH' ? '🟠 HIGH' :
                       (aiRec.gemini_priority || aiRec.priority || 'MEDIUM').toUpperCase() === 'LOW' ? '🟢 LOW' : '🟡 MEDIUM'}
                    </span>
                  </div>
                  <div className="text-slate-400 italic text-[11px] truncate">"{aiRec.primary_issue || 'Semantic issue analysis'}"</div>
                </div>
              </div>

              {/* Conflict Alert Banner if ML & Gemini disagree on Department OR Priority */}
              {aiRec.classification_conflict && (
                <div className="bg-amber-950/90 border border-amber-500/80 rounded-lg p-3 text-amber-200 text-xs space-y-1.5 shadow-md">
                  <div className="font-bold text-amber-300 flex items-center gap-1.5 text-xs">
                    <span className="text-sm">⚠️</span>
                    <span>AI RECOMMENDATION CONFLICT DETECTED</span>
                  </div>
                  <p className="text-amber-100 text-[11px]">
                    ML Classifier and Gemini AI recommendations have conflicting parameters. Admin manual verification is mandatory.
                  </p>
                  {aiRec.conflict_reasons && aiRec.conflict_reasons.length > 0 ? (
                    aiRec.conflict_reasons.map((reason, idx) => (
                      <div key={idx} className="text-amber-200 font-mono text-[10px] pl-3">• {reason}</div>
                    ))
                  ) : (
                    <div className="text-amber-200 font-mono text-[10px] pl-3">
                      • ML ({aiRec.ml_department} - {aiRec.ml_priority}) vs Gemini ({aiRec.gemini_department} - {aiRec.gemini_priority})
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* Recommendation Grid */}
            <div className="grid grid-cols-2 gap-4 text-sm bg-white/5 p-4 rounded-lg border border-white/10">
              <div className="col-span-2 border-b border-white/10 pb-2 mb-1">
                <span className="text-xs text-blue-300 font-semibold block uppercase">Primary Issue Identified</span>
                <span className="font-bold text-amber-300 text-base">{aiRec.primary_issue || complaint.description}</span>
              </div>
              <div>
                <span className="text-xs text-blue-300 font-semibold block uppercase">Suggested Category</span>
                <span className="font-semibold text-white">{aiRec.category || complaint.ai_category || 'General'}</span>
                {aiRec.subcategory && <span className="text-xs text-blue-200 block font-mono">Sub: {aiRec.subcategory}</span>}
              </div>
              <div>
                <span className="text-xs text-blue-300 font-semibold block uppercase">AI Priority</span>
                <span className={`inline-block px-2.5 py-0.5 rounded text-xs font-bold mt-1 ${
                  aiRec.priority === 'Critical' ? 'bg-red-500 text-white' :
                  aiRec.priority === 'High' ? 'bg-orange-500 text-white' : 'bg-blue-500 text-white'
                }`}>
                  {aiRec.priority || complaint.ai_priority || 'High'}
                </span>
              </div>
              <div className="col-span-2">
                <span className="text-xs text-blue-300 font-semibold block uppercase">Recommended Department</span>
                <span className="font-bold text-blue-100 text-base">{aiRec.suggested_department_name || complaint.ai_department}</span>
              </div>
              <div className="col-span-2">
                <span className="text-xs text-blue-300 font-semibold block uppercase">Recommended Officer (Workload Optimal)</span>
                <div className="flex items-center justify-between mt-1">
                  <span className="font-bold text-green-300 text-base">👤 {aiRec.suggested_officer_name || 'Rahul Sharma'}</span>
                  <span className="text-xs bg-green-950 text-green-300 border border-green-700/60 px-2 py-0.5 rounded font-mono">
                    {aiRec.suggested_officer_active_workload || 0} Active Complaints
                  </span>
                </div>
              </div>
            </div>

            {/* Reason & AI Admin Remark */}
            <div className="space-y-3 pt-1">
              <div>
                <span className="text-xs text-blue-300 font-semibold block uppercase">Why this recommendation?</span>
                <p className="text-xs text-slate-200 italic mt-0.5 leading-relaxed bg-black/20 p-2.5 rounded border border-white/5">
                  "{aiRec.reason || 'Analyzed based on public safety impact, severity, and official department domain.'}"
                </p>
              </div>

              <div>
                <span className="text-xs text-blue-300 font-semibold block uppercase">Generated Admin Instructions</span>
                <p className="text-xs text-blue-100 font-mono bg-blue-950/60 p-3 rounded border border-blue-700/50 mt-0.5">
                  "{aiRec.admin_remark || 'Please inspect the reported issue location, assess the condition, and initiate required repair work.'}"
                </p>
              </div>
            </div>

            {/* Confidence Breakdown */}
            {aiRec.confidence_breakdown && (
              <div className="pt-2 border-t border-white/10 flex justify-between text-xs text-blue-300 font-mono">
                <span>Cat: {Math.round((aiRec.confidence_breakdown.category || 0.90) * 100)}%</span>
                <span>Pri: {Math.round((aiRec.confidence_breakdown.priority || 0.92) * 100)}%</span>
                <span>Dept: {Math.round((aiRec.confidence_breakdown.department || 0.95) * 100)}%</span>
                <span>Overall: {Math.round((aiRec.confidence_breakdown.overall || 0.92) * 100)}%</span>
              </div>
            )}
          </div>

          {/* DUPLICATE ANALYSIS CARD */}
          <div className="bg-slate-50 border border-slate-200 p-5 rounded-xl text-sm">
            <h3 className="font-bold text-slate-900 mb-3 flex items-center justify-between border-b pb-2">
              <span>🔍 DUPLICATE CHECK RESULT</span>
              <span className={`px-2.5 py-0.5 text-xs font-bold rounded-full ${
                complaint.duplicate_status === 'duplicate' ? 'bg-red-100 text-red-700' :
                complaint.duplicate_status === 'possible_duplicate' ? 'bg-amber-100 text-amber-800' :
                'bg-green-100 text-green-700'
              }`}>
                {complaint.duplicate_status ? complaint.duplicate_status.toUpperCase() : 'UNIQUE'}
              </span>
            </h3>
            <div className="grid grid-cols-2 gap-y-2 text-slate-700">
              <div>
                <span className="font-semibold block text-slate-500 text-xs">Duplicate Status:</span>
                <span className="capitalize">{complaint.duplicate_status || 'Unique'}</span>
              </div>
              <div>
                <span className="font-semibold block text-slate-500 text-xs">Matched Complaint:</span>
                <span>{complaint.matched_complaint_id || complaint.duplicate_of || 'None'}</span>
              </div>
            </div>

            <div className="mt-4 pt-3 border-t border-slate-200 flex gap-2">
              <button
                type="button"
                onClick={() => handleDuplicateOverride(true)}
                className="px-3 py-1.5 bg-red-600 hover:bg-red-700 text-white text-xs font-semibold rounded shadow-sm transition-colors"
              >
                Confirm Duplicate
              </button>
              <button
                type="button"
                onClick={() => handleDuplicateOverride(false)}
                className="px-3 py-1.5 bg-slate-200 hover:bg-slate-300 text-slate-800 text-xs font-semibold rounded shadow-sm transition-colors"
              >
                Mark As Different Issue
              </button>
            </div>
          </div>
        </div>

        {/* RIGHT COLUMN: ADMIN VERIFICATION GATE FORM */}
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 flex flex-col justify-between space-y-6">
          <div>
            <div className="border-b border-slate-200 pb-3 mb-6">
              <div className="flex items-center gap-2">
                <span className="text-xl">🛡️</span>
                <h2 className="text-lg font-bold text-slate-900 uppercase tracking-wide">ADMIN VERIFICATION GATE</h2>
              </div>
              <p className="text-xs text-slate-500 mt-1">
                Review AI recommendations before assigning. The complaint remains in <strong className="text-amber-700">Awaiting Verification</strong> until you approve.
              </p>
            </div>

            {isAssigned ? (
              <div className="bg-green-50 border border-green-200 rounded-xl p-6 text-center space-y-3">
                <div className="w-12 h-12 bg-green-100 text-green-600 rounded-full flex items-center justify-center mx-auto text-2xl">✓</div>
                <h3 className="text-lg font-bold text-green-900">Complaint Assigned</h3>
                <div className="text-sm text-green-800 space-y-1 text-left bg-white p-4 rounded-lg border border-green-200">
                  <div><strong>Department:</strong> {complaint.department_name}</div>
                  <div><strong>Assigned Officer:</strong> {complaint.officer_name}</div>
                  <div><strong>Priority:</strong> {complaint.priority}</div>
                  <div><strong>Admin Remark:</strong> "{complaint.admin_remark}"</div>
                  {complaint.admin_approved_at && (
                    <div className="text-xs text-slate-500 pt-2 border-t mt-2">
                      Approved on {new Date(complaint.admin_approved_at).toLocaleString()}
                    </div>
                  )}
                </div>
              </div>
            ) : isRejected ? (
              <div className="bg-red-50 border border-red-200 rounded-xl p-6 text-center space-y-3">
                <div className="w-12 h-12 bg-red-100 text-red-600 rounded-full flex items-center justify-center mx-auto text-2xl">✕</div>
                <h3 className="text-lg font-bold text-red-900">Complaint Rejected</h3>
                <p className="text-sm text-red-800 italic bg-white p-4 rounded-lg border border-red-200">
                  Rejection Reason: "{complaint.rejection_reason || 'Insufficient evidence.'}"
                </p>
              </div>
            ) : (
              <form onSubmit={handleApproveAndAssign} className="space-y-5">
                
                {/* Priority Selection */}
                <div>
                  <div className="flex justify-between items-center mb-1">
                    <label className="block text-xs font-bold text-slate-700 uppercase">
                      Priority Level
                    </label>
                    <span className="text-[11px] font-bold text-indigo-700 bg-indigo-50 border border-indigo-200 px-2 py-0.5 rounded">
                      🤖 AI Recommended: {complaint?.ai_recommendation?.final_ai_priority || complaint?.final_ai_priority || complaint?.ai_priority || complaint?.ml_priority || 'Medium'}
                    </span>
                  </div>
                  <select 
                    value={priority}
                    onChange={e => {
                      setPriority(e.target.value);
                      setIsEditing(true);
                    }}
                    className="w-full p-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-600 font-semibold"
                  >
                    <option value="Low">Low Priority</option>
                    <option value="Medium">Medium Priority</option>
                    <option value="High">High Priority</option>
                    <option value="Critical">Critical Priority 🚨</option>
                  </select>
                </div>
                
                {/* Department Selection */}
                <div>
                  <label className="block text-xs font-bold text-slate-700 uppercase mb-1">
                    Assigned Department (Official 10 Departments)
                  </label>
                  <select 
                    value={departmentId}
                    onChange={e => {
                      setDepartmentId(e.target.value);
                      setIsEditing(true);
                    }}
                    className="w-full p-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-600 font-semibold"
                    required
                  >
                    <option value="">-- Select Department --</option>
                    {departments.map(d => (
                      <option key={d.id} value={d.id}>{d.name}</option>
                    ))}
                  </select>
                </div>
                
                {/* Officer Selection (Department-Officer Dependency) */}
                <div>
                  <label className="block text-xs font-bold text-slate-700 uppercase mb-1">
                    Assigned Department Officer
                  </label>
                  <select 
                    value={officerId}
                    onChange={e => {
                      setOfficerId(e.target.value);
                      setIsEditing(true);
                    }}
                    className="w-full p-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-600 font-semibold disabled:bg-slate-100"
                    disabled={!departmentId || officers.length === 0}
                    required
                  >
                    <option value="">-- Select Officer --</option>
                    {officers.map(o => (
                      <option key={o.id} value={o.id}>
                        {o.name} ({o.active_workload} Active Workload)
                      </option>
                    ))}
                  </select>
                  {departmentId && officers.length === 0 && (
                    <p className="text-xs text-red-500 mt-1">No officers registered for this department.</p>
                  )}
                  {officerId && (
                    <p className="text-xs text-blue-600 mt-1 font-medium">
                      ✓ Officer verified & filtered for selected department.
                    </p>
                  )}
                </div>
                
                {/* Admin Remark */}
                <div>
                  <label className="block text-xs font-bold text-slate-700 uppercase mb-1">
                    Official Admin Remark / Instructions for Officer
                  </label>
                  <textarea 
                    value={adminRemark}
                    onChange={e => {
                      setAdminRemark(e.target.value);
                      setIsEditing(true);
                    }}
                    className="w-full p-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-600 h-28 text-sm"
                    placeholder="Instructions for the officer regarding site inspection and evidence upload..."
                    required
                  ></textarea>
                </div>
                
                {/* Action Buttons */}
                <div className="pt-4 border-t border-slate-200 space-y-3">
                  <button 
                    type="submit"
                    disabled={submitting}
                    className="w-full py-3.5 bg-green-600 hover:bg-green-700 text-white font-bold text-base rounded-lg shadow-md transition-all flex items-center justify-center gap-2 disabled:opacity-50"
                  >
                    <span>✓</span>
                    <span>{submitting ? 'Approving & Assigning...' : 'APPROVE & ASSIGN COMPLAINT'}</span>
                  </button>

                  <div className="flex gap-3">
                    <button 
                      type="button"
                      onClick={() => setIsEditing(true)}
                      className="flex-1 py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold rounded-lg text-xs transition-colors"
                    >
                      ✎ Edit Recommendation
                    </button>
                    <button 
                      type="button"
                      onClick={() => setShowRejectModal(true)}
                      className="flex-1 py-2.5 bg-red-50 hover:bg-red-100 text-red-700 font-semibold rounded-lg text-xs border border-red-200 transition-colors"
                    >
                      ✕ Reject Complaint
                    </button>
                  </div>
                </div>

              </form>
            )}
          </div>
        </div>

      </div>

      {/* REJECTION REASON MODAL */}
      {showRejectModal && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-sm flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 shadow-xl space-y-4">
            <h3 className="text-lg font-bold text-slate-900 flex items-center gap-2">
              <span className="text-red-600">✕</span> Reject Complaint: {complaint.id}
            </h3>
            <p className="text-sm text-slate-600">
              Please provide a reason for rejecting this complaint. This reason will be recorded in the system.
            </p>
            <textarea
              value={rejectionReason}
              onChange={e => setRejectionReason(e.target.value)}
              placeholder="E.g., Insufficient location details and invalid evidence photo..."
              className="w-full p-3 border border-slate-300 rounded-lg h-28 focus:ring-2 focus:ring-red-500 text-sm"
              required
            ></textarea>
            <div className="flex justify-end gap-3 pt-2">
              <button
                type="button"
                onClick={() => setShowRejectModal(false)}
                className="px-4 py-2 bg-slate-100 text-slate-700 font-medium rounded-lg hover:bg-slate-200 text-sm"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleRejectComplaint}
                disabled={rejecting || !rejectionReason.trim()}
                className="px-5 py-2 bg-red-600 text-white font-bold rounded-lg hover:bg-red-700 text-sm disabled:opacity-50"
              >
                {rejecting ? 'Rejecting...' : 'Confirm Rejection'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

