import { useState, useEffect } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { API_BASE_URL } from '../api/config';
import BackButton from '../components/BackButton';
import { getAuthToken, getAuthRole, isTokenExpired } from '../utils/auth';

export default function GuestReport({ isCitizen = false }) {
  const [searchParams] = useSearchParams();
  const [desc, setDesc] = useState('');
  const [category, setCategory] = useState('');
  const [status, setStatus] = useState('');

  useEffect(() => {
    const urlDesc = searchParams.get('desc');
    const urlCat = searchParams.get('category');
    if (urlDesc && !desc) {
      setDesc(urlDesc);
    }
    if (urlCat && !category) {
      setCategory(urlCat);
    }
  }, [searchParams]);

  const fromAssistant = searchParams.get('from') === 'rules-assistant' || !!searchParams.get('desc');
  const [isLoading, setIsLoading] = useState(false);
  const [duplicateRes, setDuplicateRes] = useState(null); // { result, score, distance_meters, matched_complaint, reason }
  const [submittedId, setSubmittedId] = useState(null);
  const [aiAnalysis, setAiAnalysis] = useState(null);
  const [linkedMessage, setLinkedMessage] = useState('');

  // Rules & Help Integration States
  const [showRulesModal, setShowRulesModal] = useState(false);
  const [rulesData, setRulesData] = useState(null);
  const [rulesLoading, setRulesLoading] = useState(false);
  const [viewerDoc, setViewerDoc] = useState(null);

  // New states for Location and Image
  const [location, setLocation] = useState(null);
  const [locationLoading, setLocationLoading] = useState(false);
  const [locationError, setLocationError] = useState('');

  const [imageBase64, setImageBase64] = useState(null);
  const [imageError, setImageError] = useState('');

  const handleGetLocation = () => {
    setLocationLoading(true);
    setLocationError('');
    if (!navigator.geolocation) {
      setLocationError("Geolocation is not supported by your browser");
      setLocationLoading(false);
      return;
    }

    navigator.geolocation.getCurrentPosition(
      async (position) => {
        const lat = position.coords.latitude;
        const lon = position.coords.longitude;
        try {
          const res = await fetch(`https://nominatim.openstreetmap.org/reverse?format=json&lat=${lat}&lon=${lon}`);
          if (res.ok) {
            const data = await res.json();
            setLocation({
              latitude: lat,
              longitude: lon,
              address: data.display_name || `${lat.toFixed(4)}, ${lon.toFixed(4)}`
            });
          } else {
            setLocation({ latitude: lat, longitude: lon, address: `${lat.toFixed(4)}, ${lon.toFixed(4)}` });
          }
        } catch {
          setLocation({ latitude: lat, longitude: lon, address: `${lat.toFixed(4)}, ${lon.toFixed(4)}` });
        } finally {
          setLocationLoading(false);
        }
      },
      (err) => {
        setLocationError("Could not retrieve GPS location. Please check browser permissions.");
        setLocationLoading(false);
      }
    );
  };

  const handleImageUpload = (e) => {
    const file = e.target.files[0];
    setImageError('');
    if (!file) return;

    if (!file.type.startsWith('image/')) {
      setImageError("Please select a valid image file.");
      return;
    }

    if (file.size > 5 * 1024 * 1024) {
      setImageError("Image size must be less than 5MB.");
      return;
    }

    const reader = new FileReader();
    reader.onloadend = () => {
      setImageBase64(reader.result);
    };
    reader.readAsDataURL(file);
  };

  const handleOpenRules = async (catToUse) => {
    const targetCat = catToUse || category || desc || 'General';
    setRulesLoading(true);
    setShowRulesModal(true);
    try {
      const res = await fetch(`${API_BASE_URL}/api/help/rules-for-complaint?category=${encodeURIComponent(targetCat)}`);
      if (res.ok) {
        const data = await res.json();
        setRulesData(data);
      }
    } catch (err) {
      console.error("Failed to load rules:", err);
    } finally {
      setRulesLoading(false);
    }
  };

  const fetchAiAnalysis = async () => {
    const aiRes = await fetch(`${API_BASE_URL}/api/complaints/analyze`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        description: desc,
        category: category || null,
        location: location || { latitude: null, longitude: null, address: null },
        image_url: imageBase64
      })
    });
    
    if (!aiRes.ok) throw new Error('AI Analysis failed');
    const aiData = await aiRes.json();
    setAiAnalysis(aiData);
  };

  const checkDuplicateAndSubmit = async (e) => {
    e.preventDefault();
    if (!desc.trim()) return;
    
    setIsLoading(true);
    setStatus('');
    setDuplicateRes(null);
    setLinkedMessage('');
    
    try {
      // 1. Check for duplicates using backend multi-signal algorithm
      const dupRes = await fetch(`${API_BASE_URL}/api/complaints/check-duplicate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          description: desc,
          category: category || null,
          location: location || { latitude: null, longitude: null, address: null },
          image_url: imageBase64
        })
      });
      const dupData = await dupRes.json();
      
      if (dupData && (dupData.result === 'duplicate' || dupData.result === 'possible_duplicate')) {
        setDuplicateRes(dupData);
        return;
      }
      
      // 2. If unique, fetch AI Analysis
      await fetchAiAnalysis();
      
    } catch (err) {
      setStatus('Error processing your request. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSupportExisting = async (complaintId) => {
    setIsLoading(true);
    try {
      const headers = { 'Content-Type': 'application/json' };
      const token = getAuthToken();
      if (token && !isTokenExpired(token) && (isCitizen || getAuthRole() === 'citizen')) {
        headers['Authorization'] = `Bearer ${token}`;
      }

      const res = await fetch(`${API_BASE_URL}/api/complaints/${complaintId}/support`, {
        method: 'POST',
        headers
      });

      if (!res.ok) throw new Error('Failed to support complaint');
      const data = await res.json();
      
      setLinkedMessage(data.message || `Your report has been linked to ${complaintId}.`);
      setDuplicateRes(null);
      setDesc('');
      setImageBase64(null);
      setLocation(null);
      setAiAnalysis(null);
    } catch (err) {
      alert("Failed to support complaint. Please try again.");
    } finally {
      setIsLoading(false);
    }
  };

  const handleBypassSubmitNew = async () => {
    setDuplicateRes(null);
    setIsLoading(true);
    try {
      await fetchAiAnalysis();
    } catch (err) {
      setStatus("Error preparing submission.");
    } finally {
      setIsLoading(false);
    }
  };

  const submitComplaint = async () => {
    setIsLoading(true);
    setStatus('');
    try {
      const headers = { 'Content-Type': 'application/json' };
      const token = getAuthToken();
      if (token && !isTokenExpired(token) && (isCitizen || getAuthRole() === 'citizen')) {
        headers['Authorization'] = `Bearer ${token}`;
      }

      const res = await fetch(`${API_BASE_URL}/api/complaints`, {
        method: 'POST',
        headers,
        body: JSON.stringify({
          description: desc,
          category: category || aiAnalysis?.category || null,
          location: location || { latitude: null, longitude: null, address: null },
          image_url: imageBase64,
          ai_analysis: aiAnalysis,
          bypass_duplicate_check: true
        })
      });
      
      if (!res.ok) {
        const errData = await res.json();
        if (res.status === 409 && errData.detail?.duplicate_check) {
          setDuplicateRes(errData.detail.duplicate_check);
          return;
        }
        throw new Error('Failed to submit complaint');
      }
      
      const data = await res.json();
      setSubmittedId(data.id);
      
      // clear form on success
      setDesc('');
      setCategory('');
      setImageBase64(null);
      setLocation(null);
      setAiAnalysis(null);
    } catch (err) {
      setStatus('Error submitting complaint. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  if (linkedMessage) {
    return (
      <div className="max-w-2xl mx-auto">
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden p-8 text-center">
          <div className="w-16 h-16 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center mx-auto mb-4 text-3xl">👍</div>
          <h1 className="text-2xl font-bold text-slate-900 mb-2">Report Linked to Existing Issue</h1>
          <p className="text-lg text-slate-700 bg-blue-50 border border-blue-100 p-4 rounded-lg mb-6 max-w-md mx-auto">{linkedMessage}</p>
          <div className="flex gap-4 justify-center">
            <button onClick={() => setLinkedMessage('')} className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-medium">
              File Another Report
            </button>
          </div>
        </div>
      </div>
    );
  }

  if (submittedId) {
    return (
      <div className="max-w-2xl mx-auto">
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden p-8 text-center">
          <div className="w-16 h-16 bg-green-100 text-green-600 rounded-full flex items-center justify-center mx-auto mb-4 text-3xl">✓</div>
          <h1 className="text-2xl font-bold text-slate-900 mb-2">Complaint Submitted Successfully</h1>
          <p className="text-lg font-mono bg-slate-100 p-3 rounded text-slate-800 mb-6 inline-block">Complaint ID: {submittedId}</p>
          <div className="flex gap-4 justify-center">
            <Link to={`/track/${submittedId}`} className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-medium">
              Track Your Complaint
            </Link>
            <button onClick={() => setSubmittedId(null)} className="px-6 py-2 border border-slate-300 text-slate-700 rounded-lg hover:bg-slate-50 font-medium">
              Submit Another
            </button>
          </div>
        </div>
      </div>
    );
  }

  if (duplicateRes && duplicateRes.matched_complaint) {
    const matched = duplicateRes.matched_complaint;
    const isHighConfidence = duplicateRes.result === 'duplicate';
    const scorePct = Math.round((duplicateRes.score || 0) * 100);

    return (
      <div className="max-w-2xl mx-auto">
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden p-8">
          
          {/* Header */}
          <div className="text-center mb-6">
            {isHighConfidence ? (
              <>
                <div className="inline-flex items-center gap-2 px-3 py-1 bg-red-100 text-red-700 rounded-full text-xs font-bold uppercase mb-2">
                  🔴 HIGH CONFIDENCE DUPLICATE ({scorePct}% Match)
                </div>
                <h1 className="text-2xl font-bold text-red-600 mb-2">Similar Complaint Already Exists</h1>
                <p className="text-slate-600 text-sm">
                  We found an existing active complaint at this location describing the same issue.
                </p>
              </>
            ) : (
              <>
                <div className="inline-flex items-center gap-2 px-3 py-1 bg-amber-100 text-amber-800 rounded-full text-xs font-bold uppercase mb-2">
                  🟡 POSSIBLE DUPLICATE ({scorePct}% Match)
                </div>
                <h1 className="text-2xl font-bold text-amber-700 mb-2">Similar Complaint Found</h1>
                <p className="text-slate-600 text-sm">
                  Is your report referring to this existing civic issue?
                </p>
              </>
            )}
          </div>
          
          {/* Matched Complaint Card */}
          <div className="bg-slate-50 border border-slate-200 rounded-xl p-6 mb-6 text-left space-y-4 shadow-inner">
            <div className="flex justify-between items-start border-b border-slate-200 pb-3">
              <div>
                <span className="text-xs text-slate-500 font-semibold uppercase block">Existing Complaint</span>
                <span className="text-xl font-extrabold text-slate-900 font-mono">{matched.id}</span>
              </div>
              <span className="px-3 py-1 bg-blue-100 text-blue-800 text-xs font-semibold rounded-full">
                {matched.status}
              </span>
            </div>

            <div className="grid grid-cols-2 gap-4 text-sm">
              <div>
                <span className="font-semibold text-slate-700 block text-xs">Issue</span>
                <p className="text-slate-900 font-medium">{matched.description}</p>
              </div>
              <div>
                <span className="font-semibold text-slate-700 block text-xs">Location</span>
                <p className="text-slate-900 font-medium">{matched.location?.address || 'Nearby Area'}</p>
                {duplicateRes.distance_meters !== null && (
                  <span className="text-xs text-blue-600 font-semibold">{duplicateRes.distance_meters} meters away</span>
                )}
              </div>
              <div>
                <span className="font-semibold text-slate-700 block text-xs">Department</span>
                <p className="text-slate-900">{matched.department_name || matched.category || 'Road & Transport'}</p>
              </div>
              <div>
                <span className="font-semibold text-slate-700 block text-xs">Reported Date</span>
                <p className="text-slate-900">{new Date(matched.created_at).toLocaleDateString()}</p>
              </div>
              <div>
                <span className="font-semibold text-slate-700 block text-xs">Progress</span>
                <div className="flex items-center gap-2 mt-1">
                  <div className="flex-1 bg-slate-200 rounded-full h-2">
                    <div className="bg-blue-600 h-2 rounded-full" style={{ width: `${matched.progress}%` }}></div>
                  </div>
                  <span className="text-xs font-bold text-slate-800">{matched.progress}%</span>
                </div>
              </div>
              <div>
                <span className="font-semibold text-slate-700 block text-xs">Community Support</span>
                <p className="text-slate-900 font-bold text-blue-700">👥 {matched.support_count} citizens reported/support this issue</p>
              </div>
            </div>

            {duplicateRes.reason && (
              <div className="mt-3 p-3 bg-amber-50 border border-amber-100 rounded text-xs text-amber-900">
                <strong>Match Reason:</strong> {duplicateRes.reason}
              </div>
            )}
          </div>
          
          {/* Actions */}
          <div className="space-y-3">
            {isHighConfidence ? (
              <div className="flex flex-col sm:flex-row gap-3 justify-center">
                <Link to={`/track/${matched.id}`} className="px-5 py-3 bg-blue-600 text-white font-semibold rounded-lg hover:bg-blue-700 text-center flex-1">
                  View Progress
                </Link>
                <button 
                  onClick={() => handleSupportExisting(matched.id)} 
                  disabled={isLoading}
                  className="px-5 py-3 bg-green-600 text-white font-semibold rounded-lg hover:bg-green-700 text-center flex-1 disabled:opacity-50"
                >
                  {isLoading ? 'Processing...' : 'Support Existing Complaint'}
                </button>
                <button 
                  onClick={() => setDuplicateRes(null)} 
                  className="px-4 py-3 bg-white border border-slate-300 text-slate-700 font-medium rounded-lg hover:bg-slate-50 text-center"
                >
                  Cancel
                </button>
              </div>
            ) : (
              <div className="space-y-3">
                <div className="text-center font-bold text-slate-800 text-sm mb-2">Is this the same issue?</div>
                <div className="flex flex-col sm:flex-row gap-3 justify-center">
                  <button 
                    onClick={() => handleSupportExisting(matched.id)} 
                    disabled={isLoading}
                    className="px-6 py-3 bg-green-600 text-white font-bold rounded-lg hover:bg-green-700 flex-1 disabled:opacity-50"
                  >
                    Yes, Support Existing Complaint
                  </button>
                  <button 
                    onClick={handleBypassSubmitNew} 
                    disabled={isLoading}
                    className="px-6 py-3 bg-slate-800 text-white font-bold rounded-lg hover:bg-slate-900 flex-1 disabled:opacity-50"
                  >
                    No, Submit New Complaint
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    );
  }


  if (aiAnalysis) {
    return (
      <div className="max-w-2xl mx-auto">
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden p-8">
          <div className="text-center mb-6">
            <h1 className="text-2xl font-bold text-slate-900 mb-2">AI Complaint Analysis</h1>
            <p className="text-slate-600">Please review our AI's assessment before submitting.</p>
          </div>
          
          <div className="bg-blue-50 border border-blue-100 rounded-lg p-6 mb-8 text-left">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-y-4 gap-x-6 text-sm">
              <div>
                <span className="text-blue-700 font-semibold block mb-1">Category</span>
                <span className="text-blue-900 text-base font-medium">{aiAnalysis.category}</span>
              </div>
              <div>
                <span className="text-blue-700 font-semibold block mb-1">Suggested Priority</span>
                <span className={`inline-flex items-center px-3 py-1 text-xs font-bold rounded-full border ${
                  (aiAnalysis.priority || '').toUpperCase() === 'CRITICAL' ? 'bg-red-100 text-red-800 border-red-200' :
                  (aiAnalysis.priority || '').toUpperCase() === 'HIGH' ? 'bg-orange-100 text-orange-800 border-orange-200' :
                  (aiAnalysis.priority || '').toUpperCase() === 'MEDIUM' ? 'bg-yellow-100 text-yellow-800 border-yellow-200' :
                  'bg-emerald-100 text-emerald-800 border-emerald-200'
                }`}>
                  {aiAnalysis.priority}
                </span>
              </div>
              <div className="md:col-span-2">
                <span className="text-blue-700 font-semibold block mb-1">Suggested Department</span>
                <span className="text-blue-950 text-base font-bold flex items-center gap-2">
                  <span>🏢</span> {aiAnalysis.suggested_department}
                </span>
              </div>
              <div className="md:col-span-2">
                <span className="text-blue-700 font-semibold block mb-1">AI Summary</span>
                <span className="text-blue-900 italic text-base">"{aiAnalysis.summary}"</span>
              </div>
              {aiAnalysis.reason && (
                <div className="md:col-span-2 bg-blue-100/60 p-3 rounded-lg text-xs text-blue-900 border border-blue-200">
                  <span className="font-bold block mb-1 text-blue-950">🤖 Classification Rationale</span>
                  {aiAnalysis.reason}
                </div>
              )}
            </div>
          </div>

          {/* Connected Get Help Prompt in AI Analysis Screen */}
          <div className="p-4 bg-indigo-50 border border-indigo-200 rounded-xl mb-6 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 text-left">
            <div>
              <div className="font-bold text-indigo-950 text-sm flex items-center gap-1.5">
                <span>📚</span> Need to understand the applicable rules before submitting?
              </div>
              <div className="text-xs text-indigo-700 mt-0.5">
                Review official municipal acts, regulations and circulars for {aiAnalysis.category || aiAnalysis.suggested_department}.
              </div>
            </div>
            <button
              type="button"
              onClick={() => handleOpenRules(aiAnalysis.category || aiAnalysis.suggested_department)}
              className="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white font-semibold text-xs rounded-lg transition-colors whitespace-nowrap shadow-sm"
            >
              View Related Rules →
            </button>
          </div>
          
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <button 
              onClick={submitComplaint} 
              disabled={isLoading}
              className="px-8 py-3 bg-blue-600 text-white font-bold rounded-lg hover:bg-blue-700 disabled:opacity-50"
            >
              {isLoading ? 'Submitting...' : 'Confirm & Submit'}
            </button>
            <button 
              onClick={() => setAiAnalysis(null)} 
              disabled={isLoading}
              className="px-8 py-3 bg-white border border-slate-300 text-slate-700 font-medium rounded-lg hover:bg-slate-50 disabled:opacity-50"
            >
              Go Back
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto">
      <div className="mb-4">
        <BackButton fallbackTo={isCitizen ? '/citizen' : '/'} />
      </div>
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
        <div className="px-6 py-8 sm:p-10">
          <h1 className="text-2xl font-bold text-slate-900 mb-2">Report an Issue</h1>
          <p className="text-sm text-slate-500 mb-6">
            Please provide details about the civic issue. Our AI system will route it and check for duplicates.
          </p>

          {fromAssistant && (
            <div className="mb-6 p-4 bg-teal-50 border border-teal-200 rounded-xl flex items-start gap-3">
              <span className="text-xl">✨</span>
              <div>
                <h4 className="font-bold text-teal-900 text-xs sm:text-sm">
                  Pre-filled from CivicResolve AI Rules Assistant & Diagnostic Check
                </h4>
                <p className="text-xs text-teal-800 mt-0.5">
                  Your identified civic issue and draft complaint description have been populated below. You can edit the text, attach a photo, and provide a GPS location before submission.
                </p>
              </div>
            </div>
          )}

          <form onSubmit={checkDuplicateAndSubmit} className="space-y-6">
            
            {/* Category Selection with Direct Help Integration */}
            <div>
              <label htmlFor="category" className="block text-sm font-medium text-slate-700 mb-1.5">
                Complaint Category (Optional)
              </label>
              <select
                id="category"
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="w-full px-4 py-2.5 rounded-lg border border-slate-300 focus:ring-2 focus:ring-blue-600 focus:border-blue-600 outline-none transition-colors shadow-sm bg-white text-sm text-slate-800"
              >
                <option value="">-- Choose Category (or let AI auto-classify) --</option>
                <option value="Advertisement & Hoardings">📢 Advertisement & Hoardings (Unauthorized hoardings, posters, sky signs)</option>
                <option value="Water Supply">💧 Water Supply (Leakage, contaminated water, illegal booster pumps)</option>
                <option value="Drainage & Sewerage">🚰 Drainage & Sewerage (Blocked gutters, sewage overflow, open manholes)</option>
                <option value="Solid Waste Management">🧹 Solid Waste Management (Garbage dumping, uncollected waste, littering)</option>
                <option value="Trees & Environment">🌳 Trees & Environment (Unauthorized tree cutting, dangerous trees, pollution)</option>
                <option value="Roads & Public Works">🛣️ Roads & Public Works (Potholes, damaged footpaths, broken streetlights)</option>
                <option value="Encroachment & Unauthorized Construction">⚠️ Encroachment & Unauthorized Construction (Footpath stalls, illegal structures)</option>
              </select>
            </div>

            {/* GET HELP Integration Card */}
            <div className="bg-gradient-to-r from-blue-50 to-indigo-50 border border-blue-200 rounded-xl p-4 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 shadow-xs">
              <div>
                <span className="font-bold text-slate-900 text-sm flex items-center gap-1.5">
                  <span>📖</span> Need to understand the applicable rules before submitting?
                </span>
                <p className="text-xs text-slate-600 mt-1">
                  {category 
                    ? `Review authentic MBMC regulations, policies, and circulars for ${category}.`
                    : "Check official municipal guidelines to understand what constitutes a violation."}
                </p>
              </div>
              <button
                type="button"
                onClick={() => handleOpenRules(category)}
                className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white font-semibold text-xs rounded-lg transition-colors whitespace-nowrap shadow-sm flex items-center gap-1.5 flex-shrink-0"
              >
                <span>📜</span> View Related Rules
              </button>
            </div>

            {/* Description Section */}
            <div>
              <label htmlFor="description" className="block text-sm font-medium text-slate-700 mb-2">
                Issue Description
              </label>
              <textarea 
                id="description"
                className="w-full px-4 py-3 rounded-lg border border-slate-300 focus:ring-2 focus:ring-blue-600 focus:border-blue-600 outline-none transition-colors shadow-sm resize-y" 
                value={desc} 
                onChange={e => setDesc(e.target.value)}
                placeholder="E.g., There is a large pothole on Main Street near the central park..."
                rows={4}
                required
              />
            </div>
            
            {/* Image Upload Section */}
            <div className="pt-2">
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Upload Image / Evidence
              </label>
              {!imageBase64 ? (
                <div className="border-2 border-dashed border-slate-300 rounded-lg p-6 text-center hover:bg-slate-50 transition-colors">
                  <div className="text-slate-400 mb-2">📸</div>
                  <p className="text-sm text-slate-600 mb-4">Drag & Drop Image Here or Choose Image</p>
                  <input 
                    type="file" 
                    accept="image/jpeg, image/png, image/webp"
                    className="block w-full text-sm text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100 cursor-pointer"
                    onChange={handleImageUpload}
                  />
                  <p className="text-xs text-slate-400 mt-3">Supported: JPG, JPEG, PNG, WEBP (Max: 5MB)</p>
                </div>
              ) : (
                <div className="relative border border-slate-200 rounded-lg p-2 inline-block">
                  <img src={imageBase64} alt="Evidence Preview" className="h-48 object-cover rounded" />
                  <button 
                    type="button" 
                    onClick={() => setImageBase64(null)}
                    className="absolute -top-2 -right-2 bg-red-500 text-white rounded-full w-6 h-6 flex items-center justify-center text-sm font-bold shadow-sm hover:bg-red-600"
                  >
                    ×
                  </button>
                </div>
              )}
              {imageError && <p className="text-sm text-red-600 mt-2">{imageError}</p>}
            </div>

            {/* Location Section */}
            <div className="pt-2 border-t border-slate-100">
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Location
              </label>
              
              {!location ? (
                <div className="space-y-2">
                  <button 
                    type="button" 
                    onClick={handleGetLocation}
                    disabled={locationLoading}
                    className="flex items-center gap-2 px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 font-medium rounded-lg transition-colors border border-slate-200 disabled:opacity-50"
                  >
                    📍 {locationLoading ? 'Requesting your location...' : 'Use My Current Location'}
                  </button>
                  {locationError && <p className="text-sm text-red-600">{locationError}</p>}
                </div>
              ) : (
                <div className="bg-blue-50 border border-blue-100 rounded-lg p-4 flex justify-between items-start">
                  <div className="flex gap-3">
                    <span className="text-blue-600 mt-0.5">📍</span>
                    <div className="text-sm text-blue-900">
                      <div className="font-semibold mb-1">✓ Location attached</div>
                      <div className="text-xs text-blue-700 mb-1">
                        Latitude: {location.latitude.toFixed(5)}<br />
                        Longitude: {location.longitude.toFixed(5)}
                      </div>
                      <div className="font-medium">{location.address}</div>
                    </div>
                  </div>
                  <button 
                    type="button" 
                    onClick={() => setLocation(null)}
                    className="text-xs text-blue-600 hover:text-blue-800 underline"
                  >
                    Change Location
                  </button>
                </div>
              )}
            </div>

            <button 
              type="submit" 
              disabled={isLoading || !desc.trim()}
              className="w-full flex justify-center py-3 px-4 border border-transparent rounded-lg shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-600 disabled:opacity-50 disabled:cursor-not-allowed transition-all mt-4"
            >
              {isLoading ? 'Processing...' : 'Submit Report'}
            </button>
          </form>

          {status && (
            <div className="mt-6 p-4 rounded-lg text-sm font-medium bg-red-50 text-red-800 border border-red-200">
              {status}
            </div>
          )}
        </div>
      </div>

      {/* Interactive Rules Modal — Preserves form state completely */}
      {showRulesModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/75 backdrop-blur-sm animate-in fade-in duration-200">
          <div className="bg-white rounded-2xl shadow-2xl border border-slate-200 w-full max-w-3xl max-h-[90vh] flex flex-col overflow-hidden">
            {/* Modal Header */}
            <div className="px-6 py-4 bg-slate-900 text-white flex items-center justify-between gap-3">
              <div className="flex items-center gap-2.5">
                <span className="text-2xl">
                  {rulesData?.department?.icon || '📜'}
                </span>
                <div>
                  <h3 className="font-bold text-base sm:text-lg">
                    {rulesData?.department?.name || 'Applicable Municipal Rules & Regulations'}
                  </h3>
                  <div className="text-xs text-blue-200">
                    Official Mira Bhayandar Municipal Corporation Standards
                  </div>
                </div>
              </div>

              <button
                type="button"
                onClick={() => setShowRulesModal(false)}
                className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
                title="Return to form"
              >
                ✕
              </button>
            </div>

            {/* Modal Content */}
            <div className="p-6 overflow-y-auto space-y-5 text-left">
              {rulesLoading ? (
                <div className="py-12 text-center text-slate-500 animate-pulse">
                  Loading applicable official rules and government notifications...
                </div>
              ) : (
                <>
                  {/* Citizen Guidance Summary */}
                  {rulesData?.guidance && (
                    <div className="bg-blue-50 border border-blue-200 rounded-xl p-4 text-xs sm:text-sm text-blue-900 leading-relaxed">
                      <span className="font-bold block mb-1 text-blue-950">
                        📋 What Constitutes a Violation:
                      </span>
                      {rulesData.guidance}
                    </div>
                  )}

                  {/* Important Non-blocking Logic Banner */}
                  <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 flex items-start gap-3 text-xs text-amber-900">
                    <span className="text-xl">💡</span>
                    <div>
                      <strong>Important Citizen Advisory:</strong> You do not need to prove that a violation is illegal before submitting. 
                      Citizens cannot always know if an active permit exists or has expired. You may submit suspected violations, 
                      and the designated municipal department will verify legal compliance on-site.
                    </div>
                  </div>

                  {/* Official Documents List */}
                  <div>
                    <h4 className="text-sm font-bold text-slate-900 mb-3 uppercase tracking-wider text-xs flex items-center justify-between">
                      <span>Official Regulatory Documents & Notifications</span>
                      <span className="text-[11px] text-slate-500 font-normal">
                        {rulesData?.documents?.length || 0} authentic sources found
                      </span>
                    </h4>

                    {rulesData?.documents?.length === 0 ? (
                      <p className="text-xs text-slate-500 italic">No specific documents found for this category query.</p>
                    ) : (
                      <div className="space-y-3">
                        {rulesData.documents.map((doc) => (
                          <div
                            key={doc.documentId}
                            className="p-4 bg-slate-50 border border-slate-200 rounded-xl hover:border-blue-300 transition-colors"
                          >
                            <div className="flex flex-wrap items-center justify-between gap-2 mb-1.5">
                              <span className="text-xs font-bold text-slate-900">
                                {doc.title}
                              </span>
                              <span className="text-[10px] font-mono bg-blue-100 text-blue-800 px-2 py-0.5 rounded">
                                {doc.category}
                              </span>
                            </div>

                            <p className="text-xs text-slate-600 mb-2 leading-relaxed">
                              {doc.description}
                            </p>

                            <div className="text-[11px] text-slate-500 mb-3">
                              <strong>Issuing Authority:</strong> {doc.issuingAuthority} • <strong>Type:</strong> {doc.documentType}
                            </div>

                            <div className="flex items-center gap-2">
                              <button
                                type="button"
                                onClick={() => setViewerDoc(doc)}
                                className="px-3 py-1.5 bg-blue-600 hover:bg-blue-700 text-white font-semibold text-xs rounded-lg transition-colors flex items-center gap-1"
                              >
                                <span>📄</span> View Document
                              </button>
                              <a
                                href={doc.officialUrl}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="px-3 py-1.5 bg-white border border-slate-300 hover:bg-slate-100 text-slate-700 font-semibold text-xs rounded-lg transition-colors flex items-center gap-1"
                              >
                                <span>🔗</span> Open Official Source ↗
                              </a>
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>

                  {/* FAQs preview */}
                  {rulesData?.faqs?.length > 0 && (
                    <div className="space-y-2 pt-2 border-t border-slate-200">
                      <h4 className="text-xs font-bold uppercase tracking-wider text-slate-900">
                        Common Questions
                      </h4>
                      {rulesData.faqs.slice(0, 2).map((faq) => (
                        <div key={faq.id} className="p-3 bg-white border border-slate-200 rounded-lg text-xs space-y-1">
                          <div className="font-bold text-slate-900">Q: {faq.question}</div>
                          <div className="text-slate-600 leading-relaxed">{faq.answer}</div>
                        </div>
                      ))}
                    </div>
                  )}
                </>
              )}
            </div>

            {/* Modal Footer — Return without losing form data */}
            <div className="px-6 py-4 bg-slate-50 border-t border-slate-200 flex flex-col sm:flex-row items-center justify-between gap-3">
              <Link
                to={`/help?dept=${rulesData?.department?.id || 'ALL'}`}
                target="_blank"
                className="text-xs font-semibold text-blue-600 hover:text-blue-800 underline"
              >
                Browse Full Help Centre in New Tab ↗
              </Link>
              <button
                type="button"
                onClick={() => setShowRulesModal(false)}
                className="w-full sm:w-auto px-6 py-2.5 bg-blue-600 hover:bg-blue-700 text-white font-bold text-sm rounded-lg transition-colors shadow-sm flex items-center justify-center gap-1.5"
              >
                ← Return to Complaint Form
              </button>
            </div>
          </div>
        </div>
      )}

      {/* PDF / Document Viewer Sub-modal inside Form */}
      {viewerDoc && (
        <div className="fixed inset-0 z-60 flex items-center justify-center p-4 bg-slate-900/80 backdrop-blur-sm">
          <div className="bg-white rounded-2xl shadow-2xl border border-slate-200 w-full max-w-4xl h-[80vh] flex flex-col overflow-hidden">
            <div className="px-6 py-3 bg-slate-900 text-white flex items-center justify-between gap-3">
              <div className="truncate font-bold text-sm">
                📄 {viewerDoc.title}
              </div>
              <div className="flex items-center gap-2">
                <a
                  href={viewerDoc.officialUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="px-3 py-1 bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold rounded-lg"
                >
                  Open in New Tab ↗
                </a>
                <button
                  type="button"
                  onClick={() => setViewerDoc(null)}
                  className="text-slate-400 hover:text-white px-2 py-1"
                >
                  ✕
                </button>
              </div>
            </div>
            <div className="px-4 py-2 bg-amber-50 text-amber-900 text-xs border-b border-amber-200">
              If the document is blocked by government security headers, click 'Open in New Tab' above to view the original source.
            </div>
            <div className="flex-1 bg-slate-100">
              <iframe
                src={viewerDoc.officialUrl}
                title={viewerDoc.title}
                className="w-full h-full border-0"
              />
            </div>
            <div className="px-6 py-2 bg-white border-t border-slate-200 text-right">
              <button
                type="button"
                onClick={() => setViewerDoc(null)}
                className="px-4 py-1.5 bg-slate-200 hover:bg-slate-300 text-slate-800 text-xs font-bold rounded-lg"
              >
                Close Viewer
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
