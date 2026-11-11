import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { API_BASE_URL } from '../api/config';

export default function ComplaintEligibilityChecker({
  isOpen,
  onClose,
  initialDepartmentId = 'HELP-ADV',
  onProceedToReport = null
}) {
  const navigate = useNavigate();
  const [selectedDept, setSelectedDept] = useState(initialDepartmentId);
  const [diagnosticData, setDiagnosticData] = useState(null);
  const [answers, setAnswers] = useState({});
  const [evaluating, setEvaluating] = useState(false);
  const [result, setResult] = useState(null);
  const [loadingSchema, setLoadingSchema] = useState(true);
  const [error, setError] = useState('');

  if (!isOpen) return null;

  useEffect(() => {
    fetchDiagnostics(selectedDept);
  }, [selectedDept]);

  const fetchDiagnostics = async (deptId) => {
    setLoadingSchema(true);
    setError('');
    setResult(null);
    setAnswers({});
    try {
      const res = await fetch(`${API_BASE_URL}/api/help/departments/${deptId}/diagnostics`);
      if (!res.ok) throw new Error('Failed to load department diagnostic questions');
      const data = await res.json();
      setDiagnosticData(data);
      // Pre-select first options
      const initialAnswers = {};
      if (data?.diagnostic?.questions) {
        data.diagnostic.questions.forEach(q => {
          if (q.options?.length > 0) {
            initialAnswers[q.id] = q.options[0].value;
          }
        });
      }
      setAnswers(initialAnswers);
    } catch (err) {
      console.error(err);
      setError('Unable to load diagnostic questions.');
    } finally {
      setLoadingSchema(false);
    }
  };

  const handleOptionChange = (questionId, value) => {
    setAnswers(prev => ({ ...prev, [questionId]: value }));
  };

  const handleEvaluate = async (e) => {
    e.preventDefault();
    setEvaluating(true);
    setError('');
    try {
      const res = await fetch(`${API_BASE_URL}/api/help/check-eligibility`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          departmentId: selectedDept,
          answers: answers
        })
      });

      if (!res.ok) throw new Error('Evaluation request failed');
      const data = await res.json();
      setResult(data);
    } catch (err) {
      console.error(err);
      setError('Unable to evaluate eligibility. Please check connection.');
    } finally {
      setEvaluating(false);
    }
  };

  const handleContinueToReport = () => {
    onClose();
    if (onProceedToReport && result) {
      onProceedToReport(result);
    } else {
      const cat = encodeURIComponent(result?.suggestedCategory || 'General');
      const desc = encodeURIComponent(result?.draftDescription || '');
      navigate(`/report?category=${cat}&desc=${desc}`);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/80 backdrop-blur-sm animate-in fade-in duration-200">
      <div className="bg-white rounded-2xl shadow-2xl border border-slate-200 w-full max-w-2xl max-h-[92vh] flex flex-col overflow-hidden">
        {/* Header */}
        <div className="px-6 py-4 bg-gradient-to-r from-blue-900 via-indigo-900 to-slate-900 text-white flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <span className="text-2xl p-1 bg-blue-500/20 rounded-lg">📋</span>
            <div>
              <h3 className="font-extrabold text-base sm:text-lg">
                Check Before You Complain
              </h3>
              <p className="text-xs text-blue-200">
                Preliminary civic assessment & evidence preparation wizard.
              </p>
            </div>
          </div>

          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-300 hover:text-white hover:bg-white/10 transition-colors"
          >
            ✕
          </button>
        </div>

        {/* Content Body */}
        <div className="p-6 overflow-y-auto space-y-5 text-left flex-1">
          {/* Department Selector */}
          <div className="flex items-center justify-between gap-3 text-xs bg-slate-50 p-3 rounded-xl border border-slate-200">
            <span className="font-semibold text-slate-700">Choose Civic Department:</span>
            <select
              value={selectedDept}
              onChange={e => setSelectedDept(e.target.value)}
              className="p-1.5 bg-white border border-slate-300 rounded-lg font-medium text-slate-800 text-xs"
            >
              <option value="HELP-ADV">📢 Advertisement & Hoardings</option>
              <option value="HELP-WATER">💧 Water Supply</option>
              <option value="HELP-DRAIN">🚰 Drainage & Sewerage</option>
              <option value="HELP-SWM">🧹 Solid Waste Management</option>
              <option value="HELP-TREE">🌳 Trees & Environment</option>
              <option value="HELP-ROADS">🛣️ Roads & Public Works</option>
              <option value="HELP-ENC">⚠️ Encroachment & Non-Hawking</option>
            </select>
          </div>

          {error && (
            <div className="p-3 bg-red-50 border border-red-200 text-red-700 text-xs rounded-xl">
              {error}
            </div>
          )}

          {loadingSchema ? (
            <div className="py-12 text-center text-slate-500 animate-pulse">
              Loading diagnostic guidelines for {selectedDept}...
            </div>
          ) : !result ? (
            /* Diagnostic Questionnaire Form */
            <form onSubmit={handleEvaluate} className="space-y-5">
              <div>
                <h4 className="font-bold text-sm text-slate-900 mb-1">
                  {diagnosticData?.diagnostic?.title}
                </h4>
                <p className="text-xs text-slate-500">
                  {diagnosticData?.diagnostic?.description}
                </p>
              </div>

              <div className="space-y-4">
                {diagnosticData?.diagnostic?.questions?.map((q, qIdx) => (
                  <div key={q.id} className="p-4 bg-slate-50/80 border border-slate-200 rounded-xl space-y-2">
                    <label className="block text-xs font-bold text-slate-800">
                      {qIdx + 1}. {q.label}
                    </label>
                    <div className="space-y-1.5">
                      {q.options?.map((opt) => (
                        <label
                          key={opt.value}
                          className={`flex items-start gap-2.5 p-2 rounded-lg border text-xs cursor-pointer transition-all ${
                            answers[q.id] === opt.value
                              ? 'bg-blue-50 border-blue-500 font-semibold text-blue-900 shadow-xs'
                              : 'bg-white border-slate-200 text-slate-700 hover:bg-slate-50'
                          }`}
                        >
                          <input
                            type="radio"
                            name={q.id}
                            value={opt.value}
                            checked={answers[q.id] === opt.value}
                            onChange={() => handleOptionChange(q.id, opt.value)}
                            className="mt-0.5 text-blue-600 focus:ring-blue-500"
                          />
                          <span>{opt.label}</span>
                        </label>
                      ))}
                    </div>
                  </div>
                ))}
              </div>

              {/* Submit Diagnosis Button */}
              <button
                type="submit"
                disabled={evaluating}
                className="w-full py-3 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white font-bold text-sm rounded-xl shadow-sm transition-all flex items-center justify-center gap-2"
              >
                {evaluating ? 'Analyzing Regulations...' : 'Evaluate Complaint Eligibility →'}
              </button>
            </form>
          ) : (
            /* Assessment Result View */
            <div className="space-y-5">
              {/* Identified Issue Card */}
              <div className="bg-blue-50/80 border border-blue-200 rounded-2xl p-5 space-y-1.5">
                <span className="text-[10px] font-extrabold uppercase tracking-wider text-blue-700 block">
                  Identified Potential Issue:
                </span>
                <h4 className="text-base font-extrabold text-blue-950">
                  {result.identifiedIssue}
                </h4>
                <div className="text-xs text-blue-800 font-medium pt-1">
                  Suggested Category: <strong>{result.suggestedCategory}</strong>
                </div>
              </div>

              {/* Relevant Rules */}
              <div className="space-y-2">
                <span className="text-xs font-extrabold uppercase tracking-wider text-slate-700 block">
                  Applicable Municipal Rules:
                </span>
                <div className="space-y-1.5 text-xs text-slate-800">
                  {result.applicableRules?.map((rule, idx) => (
                    <div key={idx} className="p-2.5 bg-slate-50 rounded-xl border border-slate-200 flex items-start gap-2">
                      <span className="text-blue-600 font-bold">📜</span>
                      <span>{rule}</span>
                    </div>
                  ))}
                </div>
              </div>

              {/* Required Evidence */}
              <div className="space-y-2">
                <span className="text-xs font-extrabold uppercase tracking-wider text-amber-800 block">
                  Recommended Supporting Evidence:
                </span>
                <div className="space-y-1.5 text-xs text-slate-800">
                  {result.requiredEvidence?.map((ev, idx) => (
                    <div key={idx} className="p-2.5 bg-amber-50/60 rounded-xl border border-amber-200 flex items-start gap-2">
                      <span className="text-amber-600 font-bold">📸</span>
                      <span>{ev}</span>
                    </div>
                  ))}
                </div>
              </div>

              {/* Suggested Next Steps */}
              <div className="space-y-1.5 text-xs text-slate-700">
                <span className="font-bold text-slate-900 block uppercase tracking-wider text-[11px]">
                  Suggested Next Steps:
                </span>
                <ul className="list-disc pl-5 space-y-1">
                  {result.suggestedNextSteps?.map((ns, idx) => (
                    <li key={idx}>{ns}</li>
                  ))}
                </ul>
              </div>

              {/* Non-blocking Disclaimer */}
              <div className="p-3 bg-slate-100 border border-slate-200 rounded-xl text-[11px] text-slate-600 leading-relaxed">
                <strong>Important Policy Note:</strong> {result.disclaimer}
              </div>

              {/* Actions */}
              <div className="pt-2 flex flex-col sm:flex-row gap-3">
                <button
                  type="button"
                  onClick={handleContinueToReport}
                  className="flex-1 py-3 px-4 bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs sm:text-sm rounded-xl transition-colors shadow-sm flex items-center justify-center gap-2"
                >
                  Continue to Complaint Registration →
                </button>
                <button
                  type="button"
                  onClick={() => setResult(null)}
                  className="py-3 px-4 bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold text-xs rounded-xl transition-colors"
                >
                  Re-evaluate
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Modal Footer */}
        <div className="px-6 py-3 bg-slate-50 border-t border-slate-200 flex justify-between items-center text-xs text-slate-500">
          <span>Complaints are verified by municipal authorities on-site.</span>
          <button
            onClick={onClose}
            className="px-4 py-1.5 bg-slate-200 hover:bg-slate-300 text-slate-800 font-bold rounded-lg transition-colors"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
}

