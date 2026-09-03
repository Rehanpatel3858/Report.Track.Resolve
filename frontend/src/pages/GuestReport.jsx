import { useState } from 'react';
import { Link } from 'react-router-dom';

export default function GuestReport({ isCitizen = false }) {
  const [desc, setDesc] = useState('');
  const [status, setStatus] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [duplicate, setDuplicate] = useState(null);
  const [submittedId, setSubmittedId] = useState(null);
  const [aiAnalysis, setAiAnalysis] = useState(null);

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
          const data = await res.json();
          const address = data.display_name || "Address not found";
          setLocation({ latitude: lat, longitude: lon, address });
        } catch (err) {
          setLocation({ latitude: lat, longitude: lon, address: "Address lookup failed" });
        } finally {
          setLocationLoading(false);
        }
      },
      (error) => {
        setLocationError("Location permission denied. Please enable location access.");
        setLocationLoading(false);
      }
    );
  };

  const handleImageChange = (e) => {
    setImageError('');
    const file = e.target.files[0];
    if (!file) return;

    if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) {
      setImageError("Unsupported image format. Please use JPG, PNG, or WEBP.");
      return;
    }

    if (file.size > 5 * 1024 * 1024) {
      setImageError("Image is too large. Maximum size is 5MB.");
      return;
    }

    const reader = new FileReader();
    reader.onloadend = () => {
      setImageBase64(reader.result);
    };
    reader.readAsDataURL(file);
  };

  const checkDuplicateAndSubmit = async (e) => {
    e.preventDefault();
    if (!desc.trim()) return;
    
    setIsLoading(true);
    setStatus('');
    setDuplicate(null);
    
    try {
      // 1. Check for duplicates first
      const dupRes = await fetch('http://localhost:8000/api/complaints/check-duplicate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          description: desc,
          location: location || { latitude: null, longitude: null, address: null },
          image_url: imageBase64
        })
      });
      const dupData = await dupRes.json();
      
      if (dupData && dupData.duplicate) {
        setDuplicate(dupData.duplicate);
        return;
      }
      
      // 2. If not duplicate, fetch AI Analysis
      const aiRes = await fetch('http://localhost:8000/api/complaints/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          description: desc,
          location: location || { latitude: null, longitude: null, address: null },
          image_url: imageBase64
        })
      });
      
      if (!aiRes.ok) throw new Error('AI Analysis failed');
      const aiData = await aiRes.json();
      setAiAnalysis(aiData);
      
    } catch (err) {
      setStatus('Error processing your request. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const submitComplaint = async () => {
    setIsLoading(true);
    setStatus('');
    try {
      const headers = { 'Content-Type': 'application/json' };
      const token = localStorage.getItem('token');
      if (token && isCitizen) {
        headers['Authorization'] = `Bearer ${token}`;
      }

      const res = await fetch('http://localhost:8000/api/complaints', {
        method: 'POST',
        headers,
        body: JSON.stringify({
          description: desc,
          location: location || { latitude: null, longitude: null, address: null },
          image_url: imageBase64,
          ai_analysis: aiAnalysis
        })
      });
      
      if (!res.ok) throw new Error('Failed to submit complaint');
      
      const data = await res.json();
      setSubmittedId(data.id);
      
      // clear form on success
      setDesc('');
      setImageBase64(null);
      setLocation(null);
      setAiAnalysis(null);
    } catch (err) {
      setStatus('Error submitting complaint. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  if (submittedId) {
    return (
      <div className="max-w-2xl mx-auto">
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden p-8 text-center">
          <div className="w-16 h-16 bg-green-100 text-green-600 rounded-full flex items-center justify-center mx-auto mb-4 text-3xl">✓</div>
          <h1 className="text-2xl font-bold text-slate-900 mb-2">Complaint Submitted Successfully</h1>
          <p className="text-lg font-mono bg-slate-100 p-3 rounded text-slate-800 mb-6 inline-block">Complaint ID: {submittedId}</p>
          <div className="flex gap-4 justify-center">
            <Link to={`/track/${submittedId}`} className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700">
              Track Your Complaint
            </Link>
            <button onClick={() => setSubmittedId(null)} className="px-6 py-2 border border-slate-300 text-slate-700 rounded-lg hover:bg-slate-50">
              Submit Another
            </button>
          </div>
        </div>
      </div>
    );
  }

  if (duplicate) {
    return (
      <div className="max-w-2xl mx-auto">
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden p-8">
          <div className="text-center mb-6">
            <h1 className="text-2xl font-bold text-amber-600 mb-2">Complaint Already Registered</h1>
            <p className="text-slate-600">Our AI detected that a similar issue has already been reported nearby.</p>
          </div>
          
          <div className="bg-slate-50 border border-slate-200 rounded-lg p-5 mb-6">
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div><span className="font-semibold text-slate-700">ID:</span> {duplicate.id || duplicate.duplicate_of || 'GRV-XXXX'}</div>
              <div><span className="font-semibold text-slate-700">Status:</span> {duplicate.status || 'In Progress'}</div>
              <div><span className="font-semibold text-slate-700">Category:</span> {duplicate.category || 'Unknown'}</div>
              <div><span className="font-semibold text-slate-700">Priority:</span> {duplicate.priority || 'Medium'}</div>
              <div><span className="font-semibold text-slate-700">Department:</span> {duplicate.department_name || 'General'}</div>
              <div><span className="font-semibold text-slate-700">Progress:</span> {duplicate.progress || 0}%</div>
              {duplicate.location?.address && (
                <div className="col-span-2">
                  <span className="font-semibold text-slate-700">Location:</span> {duplicate.location.address}
                </div>
              )}
            </div>
          </div>
          
          <div className="flex flex-col sm:flex-row gap-3 justify-center">
            <Link to={`/track/${duplicate.id || duplicate.duplicate_of}`} className="px-5 py-2.5 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 text-center">
              View Progress
            </Link>
            <button 
              onClick={async () => {
                try {
                  await fetch(`http://localhost:8000/api/complaints/${duplicate.id || duplicate.duplicate_of}/support`, { method: 'POST' });
                  alert("You have supported this complaint!");
                  setDuplicate(null);
                  setDesc('');
                  setImageBase64(null);
                  setLocation(null);
                  setAiAnalysis(null);
                } catch (e) {
                  alert("Failed to support.");
                }
              }} 
              className="px-5 py-2.5 bg-white border border-slate-300 text-slate-700 font-medium rounded-lg hover:bg-slate-50 text-center"
            >
              Support Existing
            </button>
            <button onClick={() => setDuplicate(null)} className="px-5 py-2.5 bg-white border border-slate-300 text-slate-700 font-medium rounded-lg hover:bg-slate-50 text-center">
              Submit Another Issue
            </button>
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
                <span className="text-blue-900 text-base">{aiAnalysis.category}</span>
              </div>
              <div>
                <span className="text-blue-700 font-semibold block mb-1">Suggested Priority</span>
                <span className={`text-base font-bold ${aiAnalysis.priority === 'Critical' ? 'text-red-600' : 'text-amber-600'}`}>{aiAnalysis.priority}</span>
              </div>
              <div className="md:col-span-2">
                <span className="text-blue-700 font-semibold block mb-1">Suggested Department</span>
                <span className="text-blue-900 text-base">{aiAnalysis.suggested_department}</span>
              </div>
              <div className="md:col-span-2">
                <span className="text-blue-700 font-semibold block mb-1">AI Summary</span>
                <span className="text-blue-900 italic text-base">"{aiAnalysis.summary}"</span>
              </div>
            </div>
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
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
        <div className="px-6 py-8 sm:p-10">
          <h1 className="text-2xl font-bold text-slate-900 mb-2">Report an Issue</h1>
          <p className="text-sm text-slate-500 mb-8">
            Please provide details about the civic issue. Our AI system will route it and check for duplicates.
          </p>

          <form onSubmit={checkDuplicateAndSubmit} className="space-y-6">
            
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
                    onChange={handleImageChange}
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
    </div>
  );
}
