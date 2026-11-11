import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { API_BASE_URL } from '../../api/config';

export default function OfficerLogin() {
  const [departments, setDepartments] = useState([]);
  const [selectedDept, setSelectedDept] = useState(null);
  const [officers, setOfficers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [loadingOfficers, setLoadingOfficers] = useState(false);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  const fetchDepartments = async () => {
    setLoading(true);
    setError('');
    try {
      const res = await fetch(`${API_BASE_URL}/api/departments`);
      if (!res.ok) {
        throw new Error(`Failed to load departments (HTTP ${res.status}: ${res.statusText})`);
      }
      const data = await res.json();
      if (!Array.isArray(data) || data.length === 0) {
        throw new Error('Received empty department directory from server.');
      }
      setDepartments(data);
    } catch (err) {
      console.error("[OfficerLogin Error] Department fetch failed:", err);
      setError(`Unable to connect to municipal department server. (${err.message})`);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDepartments();
  }, []);

  const handleSelectDepartment = async (dept) => {
    setSelectedDept(dept);
    setLoadingOfficers(true);
    setError('');
    try {
      const res = await fetch(`${API_BASE_URL}/api/officers?department_id=${dept.id}`);
      if (!res.ok) {
        throw new Error(`Failed to fetch officers (HTTP ${res.status})`);
      }
      const data = await res.json();
      setOfficers(data);
    } catch (err) {
      console.error("[OfficerLogin Error] Officer fetch failed:", err);
      setError(`Failed to load officer list for ${dept.name}. (${err.message})`);
    } finally {
      setLoadingOfficers(false);
    }
  };

  const handleOpenOfficerPortal = (officer) => {
    localStorage.setItem('token', officer.id);
    localStorage.setItem('role', 'OFFICER');
    navigate('/officer/dashboard');
  };

  return (
    <div className="max-w-6xl mx-auto min-h-[70vh] py-6 font-sans">
      <div className="bg-white rounded-2xl shadow-sm border border-slate-200 overflow-hidden">
        
        {/* Header */}
        <div className="px-6 py-8 border-b border-slate-100 bg-gradient-to-b from-blue-50/50 to-white text-center">
          <div className="w-12 h-12 bg-blue-100 text-blue-700 rounded-2xl flex items-center justify-center mx-auto mb-3 text-2xl shadow-sm">
            👮
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
            Officer Portal
          </h1>
          <p className="text-sm text-slate-500 mt-1 max-w-md mx-auto">
            {selectedDept 
              ? `Select an inspecting officer from ${selectedDept.name} to open assigned workspace.`
              : 'Select a municipal department to view assigned inspecting officers.'}
          </p>
        </div>

        {/* Content */}
        <div className="p-6 sm:p-8">
          {/* Loading State */}
          {loading && (
            <div className="py-16 text-center space-y-3">
              <div className="w-10 h-10 border-4 border-blue-600 border-t-transparent rounded-full animate-spin mx-auto"></div>
              <p className="text-slate-600 font-semibold text-base">Loading Municipal Departments...</p>
              <p className="text-xs text-slate-400 font-mono">Fetching 10 Official Departments from API ({API_BASE_URL})</p>
            </div>
          )}

          {/* Error State with Retry Button */}
          {error && !loading && (
            <div className="p-6 bg-red-50 border border-red-200 text-red-800 rounded-2xl mb-6 space-y-3 text-center">
              <div className="text-xl">⚠️</div>
              <h3 className="font-bold text-base text-red-900">API Connection Issue</h3>
              <p className="text-xs font-mono text-red-700">{error}</p>
              <button
                onClick={() => selectedDept ? handleSelectDepartment(selectedDept) : fetchDepartments()}
                className="px-5 py-2.5 bg-red-600 hover:bg-red-700 text-white font-bold text-xs rounded-xl transition-all shadow-sm flex items-center gap-2 mx-auto"
              >
                🔄 Retry Loading
              </button>
            </div>
          )}

          {/* STEP 1: Department Selection Grid */}
          {!loading && !selectedDept && (
            <div className="space-y-6">
              <div className="flex items-center justify-between">
                <h2 className="text-xs font-bold uppercase tracking-wider text-slate-400">
                  SELECT A MUNICIPAL DEPARTMENT
                </h2>
                <span className="text-xs text-slate-500 font-medium">{departments.length} Official Departments</span>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
                {departments.map((dept) => (
                  <div
                    key={dept.id}
                    onClick={() => handleSelectDepartment(dept)}
                    className="group bg-slate-50 hover:bg-blue-50/60 border border-slate-200 hover:border-blue-300 rounded-xl p-6 cursor-pointer transition-all duration-200 shadow-sm hover:shadow-md flex flex-col justify-between"
                  >
                    <div>
                      <div className="flex items-center justify-between mb-3">
                        <span className="text-2xl">{dept.icon || '🏢'}</span>
                        <span className="text-xs font-mono font-bold text-blue-800 bg-blue-100 px-2.5 py-0.5 rounded-md">
                          {dept.id}
                        </span>
                      </div>
                      <h3 className="text-base font-bold text-slate-900 group-hover:text-blue-700 transition-colors">
                        {dept.name}
                      </h3>
                      <p className="text-xs text-slate-500 mt-2 leading-relaxed">
                        {dept.description || 'Handles municipal complaints for this sector.'}
                      </p>
                    </div>

                    <div className="mt-5 pt-3 border-t border-slate-200/80 flex items-center justify-between">
                      <span className="text-xs font-semibold text-slate-500">Department Directory</span>
                      <button className="px-3 py-1.5 bg-white border border-slate-300 group-hover:border-blue-400 text-blue-600 font-bold text-xs rounded-lg shadow-sm group-hover:bg-blue-600 group-hover:text-white transition-all">
                        View Officers &rarr;
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* STEP 2: Officer List for Selected Department */}
          {!loading && selectedDept && (
            <div className="space-y-6">
              {/* Back Button & Department Title */}
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-100 pb-5">
                <div className="flex items-center gap-3">
                  <button
                    onClick={() => { setSelectedDept(null); setOfficers([]); setError(''); }}
                    className="px-3.5 py-1.5 bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-bold rounded-lg transition-colors flex items-center gap-1"
                  >
                    &larr; Back to Departments
                  </button>
                  <div>
                    <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                      <span>{selectedDept.icon || '🏢'}</span> {selectedDept.name}
                    </h2>
                    <p className="text-xs text-slate-500">Department ID: {selectedDept.id} | Filtered Directory</p>
                  </div>
                </div>
              </div>

              {loadingOfficers ? (
                <div className="py-12 text-center space-y-3">
                  <div className="w-8 h-8 border-3 border-blue-600 border-t-transparent rounded-full animate-spin mx-auto"></div>
                  <p className="text-slate-600 font-semibold text-sm">Fetching inspecting officers for {selectedDept.name}...</p>
                </div>
              ) : officers.length === 0 ? (
                <div className="p-10 text-center text-slate-500 bg-slate-50 rounded-xl border border-dashed border-slate-200 font-medium">
                  No active officers currently listed for this department.
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
                  {officers.map((officer) => (
                    <div
                      key={officer.id}
                      className="bg-slate-50 border border-slate-200 hover:border-blue-300 rounded-xl p-6 shadow-sm hover:shadow-md transition-all flex flex-col justify-between"
                    >
                      <div>
                        <div className="flex items-center justify-between mb-3">
                          <span className="text-xs font-mono font-bold text-blue-800 bg-blue-100 px-2.5 py-0.5 rounded-md">
                            Officer ID: {officer.id}
                          </span>
                          <span className="text-xs px-2.5 py-0.5 rounded-full font-bold bg-emerald-100 text-emerald-800">
                            Active
                          </span>
                        </div>

                        <h3 className="text-lg font-bold text-slate-900 mb-1">
                          {officer.name}
                        </h3>
                        <p className="text-xs text-slate-500 font-medium">{officer.email}</p>

                        <div className="grid grid-cols-2 gap-3 mt-4 pt-3 border-t border-slate-200 text-center">
                          <div className="bg-white p-2.5 rounded-lg border border-slate-200">
                            <span className="text-xs font-semibold text-slate-500 block">Active Complaints</span>
                            <span className="text-base font-extrabold text-blue-600">{officer.active_complaints || 0}</span>
                          </div>
                          <div className="bg-white p-2.5 rounded-lg border border-slate-200">
                            <span className="text-xs font-semibold text-slate-500 block">Completed</span>
                            <span className="text-base font-extrabold text-emerald-600">{officer.completed_complaints || 0}</span>
                          </div>
                        </div>
                      </div>

                      <button
                        onClick={() => handleOpenOfficerPortal(officer)}
                        className="w-full mt-5 py-2.5 bg-blue-600 hover:bg-blue-700 text-white font-bold text-sm rounded-xl transition-colors shadow-sm"
                      >
                        Open Portal &rarr;
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

        </div>
      </div>
    </div>
  );
}
