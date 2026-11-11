import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { API_BASE_URL } from '../api/config';

export default function AskAIRulesModal({ isOpen, onClose, initialDepartmentId = null, initialDepartmentName = '' }) {
  const navigate = useNavigate();
  const [question, setQuestion] = useState('');
  const [selectedDept, setSelectedDept] = useState(initialDepartmentId || '');
  const [language, setLanguage] = useState('auto'); // auto, en, mr, hi, hinglish
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState(null);
  const [error, setError] = useState('');
  const [copied, setCopied] = useState(false);

  if (!isOpen) return null;

  const sampleQuestions = {
    'HELP-ADV': [
      "Does a promotional banner require permission?",
      "What are the rules for roadside hoardings?",
      "What happens if a hoarding has expired permission?",
      "Who is responsible for unauthorized advertisements?"
    ],
    'HELP-WATER': [
      "What should I do if water supply is interrupted?",
      "Where can I report contaminated water?",
      "What are the rules regarding unauthorized water connections?"
    ],
    'HELP-DRAIN': [
      "Who handles sewage overflow?",
      "How can I report an open manhole?",
      "What should I do about blocked drainage?"
    ],
    'HELP-SWM': [
      "What are the rules regarding garbage dumping?",
      "What are the waste segregation requirements?",
      "Where can I report illegal garbage disposal?"
    ],
    'HELP-TREE': [
      "Is permission required before cutting a tree?",
      "How can I report unauthorized tree cutting?",
      "What should I do if a tree is dangerous?"
    ],
    'HELP-ROADS': [
      "What are the repair timelines for deep potholes?",
      "Who is responsible for damaged footpaths and trenches?",
      "Where can I report non-functioning streetlights?"
    ],
    'HELP-ENC': [
      "Are hawkers allowed within 150m of railway stations?",
      "Can shopkeepers extend counters onto public footpaths?",
      "How are unauthorized stalls removed?"
    ]
  };

  const activeSamples = (selectedDept && sampleQuestions[selectedDept]) 
    ? sampleQuestions[selectedDept] 
    : [
        "Does a promotional banner require permission?",
        "Is permission required before cutting a tree in private property?",
        "What are the rules regarding open manhole safety?",
        "Are street vendors allowed near railway stations?"
      ];

  const handleAskQuestion = async (queryText = null) => {
    const q = queryText || question;
    if (!q || !q.trim()) return;

    setLoading(true);
    setError('');
    setResponse(null);
    setCopied(false);

    try {
      const res = await fetch(`${API_BASE_URL}/api/help/ask-ai`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          question: q,
          departmentId: selectedDept || null,
          language: language
        })
      });

      if (!res.ok) {
        throw new Error('Failed to retrieve response from AI Rules Assistant.');
      }

      const data = await res.json();
      setResponse(data);
    } catch (err) {
      console.error(err);
      setError('Unable to reach the AI Rules Assistant. Please check your internet connection.');
    } finally {
      setLoading(false);
    }
  };

  const handleCopy = () => {
    if (!response) return;
    const textToCopy = `CIVICRESOLVE AI RULES ASSISTANT\n\n` +
      `SHORT ANSWER:\n${response.shortAnswer}\n\n` +
      `APPLICABLE RULE:\n${response.applicableRule}\n\n` +
      `CONDITIONS:\n${response.importantConditions.map(c => '• ' + c).join('\n')}\n\n` +
      `WHAT CITIZENS SHOULD DO:\n${response.whatCitizensShouldDo}\n\n` +
      (response.officialReference ? `OFFICIAL REFERENCE:\n${response.officialReference.documentName} (${response.officialReference.sectionNumber || ''}, Page ${response.officialReference.pageNumber || 'N/A'})\nSource: ${response.officialReference.officialUrl}` : '');

    navigator.clipboard.writeText(textToCopy);
    setCopied(true);
    setTimeout(() => setCopied(false), 2500);
  };

  const handleFileComplaint = () => {
    onClose();
    const cat = response?.suggestedComplaintCategory || 'General';
    navigate(`/report?category=${encodeURIComponent(cat)}`);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/80 backdrop-blur-sm animate-in fade-in duration-200">
      <div className="bg-white rounded-2xl shadow-2xl border border-slate-200 w-full max-w-3xl max-h-[92vh] flex flex-col overflow-hidden">
        {/* Header */}
        <div className="px-6 py-4 bg-gradient-to-r from-blue-900 via-indigo-900 to-slate-900 text-white flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <span className="text-2xl p-1 bg-blue-500/20 rounded-lg">🤖</span>
            <div>
              <h3 className="font-extrabold text-base sm:text-lg flex items-center gap-2">
                Ask AI About Civic Rules
                <span className="text-[10px] font-semibold bg-blue-500/30 text-blue-200 px-2 py-0.5 rounded-full border border-blue-400/30">
                  RAG-Verified
                </span>
              </h3>
              <p className="text-xs text-blue-200">
                Ground-truth answers sourced directly from authentic government circulars, Gazette rules, and Acts.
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
          {/* Controls: Department & Language Selectors */}
          <div className="flex flex-wrap items-center justify-between gap-3 text-xs bg-slate-50 p-3 rounded-xl border border-slate-200">
            <div className="flex items-center gap-2 flex-wrap">
              <span className="font-semibold text-slate-600">Department Scope:</span>
              <select
                value={selectedDept}
                onChange={e => setSelectedDept(e.target.value)}
                className="p-1.5 bg-white border border-slate-300 rounded-lg font-medium text-slate-800"
              >
                <option value="">All Departments (Auto-Detect)</option>
                <option value="HELP-ADV">📢 Advertisement & Hoardings</option>
                <option value="HELP-WATER">💧 Water Supply</option>
                <option value="HELP-DRAIN">🚰 Drainage & Sewerage</option>
                <option value="HELP-SWM">🧹 Solid Waste Management</option>
                <option value="HELP-TREE">🌳 Trees & Environment</option>
                <option value="HELP-ROADS">🛣️ Roads & Public Works</option>
                <option value="HELP-ENC">⚠️ Encroachment & Non-Hawking</option>
              </select>
            </div>

            <div className="flex items-center gap-2">
              <span className="font-semibold text-slate-600">Response Language:</span>
              <select
                value={language}
                onChange={e => setLanguage(e.target.value)}
                className="p-1.5 bg-white border border-slate-300 rounded-lg font-medium text-slate-800"
              >
                <option value="auto">Auto-Detect Question Language</option>
                <option value="en">English</option>
                <option value="mr">मराठी (Marathi)</option>
                <option value="hi">हिंदी (Hindi)</option>
                <option value="hinglish">Hinglish</option>
              </select>
            </div>
          </div>

          {/* Question Input Box */}
          <div className="space-y-2">
            <label className="block text-xs font-bold uppercase tracking-wider text-slate-700">
              Type Your Question (English, मराठी, हिंदी, or Hinglish):
            </label>
            <div className="flex gap-2">
              <input
                type="text"
                value={question}
                onChange={e => setQuestion(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && handleAskQuestion()}
                placeholder="E.g., Does a roadside promotional banner require permission? / फलक लावण्यासाठी परवानगी आवश्यक आहे का?"
                className="flex-1 px-4 py-2.5 rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-600 focus:border-blue-600 outline-none text-sm transition-all shadow-xs"
              />
              <button
                type="button"
                onClick={() => handleAskQuestion()}
                disabled={loading || !question.trim()}
                className="px-5 py-2.5 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white font-bold text-xs rounded-xl shadow-sm transition-all flex items-center gap-1.5 whitespace-nowrap"
              >
                {loading ? 'Consulting Rules...' : 'Ask AI →'}
              </button>
            </div>
          </div>

          {/* Suggested Sample Questions */}
          {!response && !loading && (
            <div className="space-y-2 pt-1">
              <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400 block">
                Suggested Questions You Can Ask:
              </span>
              <div className="flex flex-wrap gap-1.5">
                {activeSamples.map((sample, idx) => (
                  <button
                    key={idx}
                    type="button"
                    onClick={() => {
                      setQuestion(sample);
                      handleAskQuestion(sample);
                    }}
                    className="text-xs text-left bg-blue-50/70 hover:bg-blue-100/90 text-blue-900 border border-blue-200/80 px-3 py-1.5 rounded-lg transition-colors flex items-center gap-1"
                  >
                    <span>💬</span> {sample}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Loading Indicator */}
          {loading && (
            <div className="py-12 text-center space-y-3 bg-slate-50 rounded-2xl border border-slate-200">
              <div className="w-8 h-8 border-3 border-blue-600 border-t-transparent rounded-full animate-spin mx-auto" />
              <p className="text-sm font-semibold text-slate-700">
                Searching official government gazettes, municipal acts, and circulars...
              </p>
              <p className="text-xs text-slate-400">
                Retrieving relevant sections & synthesizing grounded answer...
              </p>
            </div>
          )}

          {/* Error Message */}
          {error && (
            <div className="p-4 bg-red-50 border border-red-200 text-red-700 text-xs rounded-xl">
              {error}
            </div>
          )}

          {/* Verified Response Section (matching Section 6 format) */}
          {response && (
            <div className="space-y-4 border border-blue-100 bg-white rounded-2xl p-5 shadow-sm">
              {/* Confidence Badge & Actions */}
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3">
                <div className="flex items-center gap-2">
                  <span className={`px-2.5 py-0.5 rounded-full text-[10px] font-extrabold uppercase tracking-wider flex items-center gap-1 ${
                    response.confidenceStatus === 'Exact Retrieved Source'
                      ? 'bg-emerald-100 text-emerald-800 border border-emerald-200'
                      : response.confidenceStatus === 'Partially Supported'
                      ? 'bg-amber-100 text-amber-800 border border-amber-200'
                      : 'bg-slate-100 text-slate-700 border border-slate-200'
                  }`}>
                    {response.confidenceStatus === 'Exact Retrieved Source' ? '✓ ' : 'ℹ️ '}
                    {response.confidenceStatus}
                  </span>
                  <span className="text-[11px] text-slate-500 font-medium">
                    Language: <strong className="uppercase">{response.detectedLanguage}</strong>
                  </span>
                </div>

                <div className="flex items-center gap-2">
                  <button
                    onClick={handleCopy}
                    className="text-xs font-semibold px-2.5 py-1 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-md transition-colors flex items-center gap-1"
                  >
                    {copied ? '✓ Copied' : '📋 Copy Answer'}
                  </button>
                  <button
                    onClick={() => {
                      setQuestion('');
                      setResponse(null);
                    }}
                    className="text-xs font-semibold px-2.5 py-1 text-slate-500 hover:text-slate-800"
                  >
                    Ask Another
                  </button>
                </div>
              </div>

              {/* 1. SHORT ANSWER */}
              <div className="bg-blue-50/60 border border-blue-100 rounded-xl p-4">
                <span className="text-[11px] font-extrabold uppercase tracking-wider text-blue-900 block mb-1">
                  1. Short Answer:
                </span>
                <p className="text-sm font-semibold text-slate-900 leading-relaxed">
                  {response.shortAnswer}
                </p>
              </div>

              {/* 2. APPLICABLE RULE */}
              <div className="space-y-1">
                <span className="text-[11px] font-extrabold uppercase tracking-wider text-slate-500 block">
                  2. Applicable Legal Provision:
                </span>
                <p className="text-xs text-slate-800 leading-relaxed bg-slate-50 p-3 rounded-lg border border-slate-100">
                  {response.applicableRule}
                </p>
              </div>

              {/* 3. IMPORTANT CONDITIONS */}
              {response.importantConditions?.length > 0 && (
                <div className="space-y-1.5">
                  <span className="text-[11px] font-extrabold uppercase tracking-wider text-slate-500 block">
                    3. Important Permissions & Conditions:
                  </span>
                  <ul className="space-y-1 text-xs text-slate-700">
                    {response.importantConditions.map((cond, i) => (
                      <li key={i} className="flex items-start gap-2 bg-slate-50/80 p-2 rounded-lg border border-slate-100">
                        <span className="text-blue-600 font-bold">•</span>
                        <span>{cond}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {/* 4. WHAT CITIZENS SHOULD DO */}
              <div className="space-y-1">
                <span className="text-[11px] font-extrabold uppercase tracking-wider text-slate-500 block">
                  4. What Citizens Should Do:
                </span>
                <p className="text-xs text-slate-800 leading-relaxed bg-amber-50/50 border border-amber-100 p-3 rounded-lg">
                  {response.whatCitizensShouldDo}
                </p>
              </div>

              {/* 5. OFFICIAL REFERENCE */}
              {response.officialReference && (
                <div className="p-3.5 bg-slate-100/80 border border-slate-200 rounded-xl space-y-1.5">
                  <span className="text-[10px] font-extrabold uppercase tracking-wider text-slate-600 block flex items-center gap-1">
                    <span>📜</span> 5. Authentic Government Reference:
                  </span>
                  <div className="text-xs font-bold text-slate-900">
                    {response.officialReference.documentName}
                  </div>
                  <div className="flex flex-wrap gap-x-4 gap-y-1 text-[11px] text-slate-600">
                    <span><strong>Section / Rule:</strong> {response.officialReference.sectionNumber || 'Statutory Provision'}</span>
                    <span><strong>Page Number:</strong> {response.officialReference.pageNumber || 'N/A'}</span>
                    <span><strong>Authority:</strong> {response.officialReference.issuingAuthority}</span>
                  </div>
                  <div className="pt-1">
                    <a
                      href={response.officialReference.officialUrl}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-1 text-xs font-bold text-blue-600 hover:text-blue-800 underline"
                    >
                      <span>🔗 View Original Government Source Document</span> ↗
                    </a>
                  </div>
                </div>
              )}

              {/* Action Banner to Proceed with Complaint */}
              <div className="p-3 bg-gradient-to-r from-blue-50 to-indigo-50 border border-blue-200 rounded-xl flex flex-col sm:flex-row items-center justify-between gap-3">
                <div className="text-xs text-slate-700">
                  <span className="font-bold text-slate-900 block">Suspect a violation based on these rules?</span>
                  File a grievance for official on-site inspection.
                </div>
                <button
                  type="button"
                  onClick={handleFileComplaint}
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs rounded-lg transition-colors whitespace-nowrap shadow-sm"
                >
                  Proceed to Report Issue →
                </button>
              </div>

              {/* Non-hallucination disclaimer */}
              <div className="text-[10px] text-slate-400 italic text-center">
                {response.disclaimer}
              </div>
            </div>
          )}
        </div>

        {/* Modal Footer */}
        <div className="px-6 py-3 bg-slate-50 border-t border-slate-200 flex justify-between items-center text-xs text-slate-500">
          <span>Official Mira Bhayandar Municipal Corporation Rules Archive</span>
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

