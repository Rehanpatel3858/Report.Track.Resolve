import { useState } from 'react';
import { API_BASE_URL } from '../api/config';

export default function Submit() {
  const [desc, setDesc] = useState('');
  const [status, setStatus] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!desc.trim()) return;
    
    setIsLoading(true);
    setStatus('');
    
    try {
      const res = await fetch(`${API_BASE_URL}/api/complaints`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          description: desc,
          location: { latitude: 19.0, longitude: 72.8, address: 'Test Location' }
        })
      });
      
      if (!res.ok) throw new Error('Failed to submit complaint');
      
      const data = await res.json();
      setStatus(`Success! Complaint ID: ${data.id}`);
      setDesc(''); // clear form on success
    } catch (err) {
      setStatus('Error submitting complaint. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto">
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
        <div className="px-6 py-8 sm:p-10">
          <h1 className="text-2xl font-bold text-slate-900 mb-2">Report an Issue</h1>
          <p className="text-sm text-slate-500 mb-8">
            Please provide details about the civic issue you are facing. Our AI system will automatically route it to the correct department.
          </p>

          <form onSubmit={handleSubmit} className="space-y-6">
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
                rows={5}
                required
              />
            </div>
            
            <div className="bg-blue-50 border border-blue-100 rounded-lg p-4 flex gap-3">
              <span className="text-blue-600 mt-0.5">📍</span>
              <div className="text-sm text-blue-800">
                <span className="font-medium">Location attached:</span> Test Location (19.0, 72.8)
                <div className="text-blue-600 mt-1 text-xs">Location auto-detected for prototype purposes.</div>
              </div>
            </div>

            <button 
              type="submit" 
              disabled={isLoading || !desc.trim()}
              className="w-full flex justify-center py-3 px-4 border border-transparent rounded-lg shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-600 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
            >
              {isLoading ? 'Submitting...' : 'Submit Report'}
            </button>
          </form>

          {status && (
            <div className={`mt-6 p-4 rounded-lg text-sm font-medium ${
              status.startsWith('Success') 
                ? 'bg-green-50 text-green-800 border border-green-200' 
                : 'bg-red-50 text-red-800 border border-red-200'
            }`}>
              {status}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
