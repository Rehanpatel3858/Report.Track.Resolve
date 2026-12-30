import { useState, useEffect } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { API_BASE_URL } from '../api/config';
import AskAIRulesModal from '../components/AskAIRulesModal';
import ComplaintEligibilityChecker from '../components/ComplaintEligibilityChecker';
import BackButton from '../components/BackButton';

export default function DepartmentHelp() {
  const { departmentId } = useParams();
  const navigate = useNavigate();

  const [deptData, setDeptData] = useState(null);
  const [documents, setDocuments] = useState([]);
  const [faqs, setFaqs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  
  // Interactive filters & search
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedDocForViewer, setSelectedDocForViewer] = useState(null);
  const [expandedFaq, setExpandedFaq] = useState(null);
  const [lang, setLang] = useState('en'); // 'en', 'mr', 'hi'

  // Modal triggers
  const [isAskAIOpen, setIsAskAIOpen] = useState(false);
  const [isCheckerOpen, setIsCheckerOpen] = useState(false);

  useEffect(() => {
    fetchDepartmentDetails(departmentId || 'HELP-ADV');
  }, [departmentId]);

  const fetchDepartmentDetails = async (id) => {
    setLoading(true);
    setError('');
    try {
      const res = await fetch(`${API_BASE_URL}/api/help/departments/${id}`);
      if (!res.ok) throw new Error('Department not found');
      const data = await res.json();
      setDeptData(data.department);
      setDocuments(data.documents || []);
      setFaqs(data.faqs || []);
    } catch (err) {
      console.error(err);
      setError('Unable to load department guidelines. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const filteredDocs = documents.filter(doc => {
    if (!searchQuery.trim()) return true;
    const q = searchQuery.toLowerCase();
    return (
      doc.title.toLowerCase().includes(q) ||
      (doc.title_mr && doc.title_mr.toLowerCase().includes(q)) ||
      (doc.title_hi && doc.title_hi.toLowerCase().includes(q)) ||
      doc.description.toLowerCase().includes(q) ||
      (doc.relatedComplaintCategories || []).some(c => c.toLowerCase().includes(q))
    );
  });

  if (loading) {
    return (
      <div className="py-24 text-center space-y-4">
        <div className="w-10 h-10 border-4 border-blue-600 border-t-transparent rounded-full animate-spin mx-auto" />
        <p className="text-slate-600 font-semibold">Loading Department Rules & Regulations...</p>
      </div>
    );
  }

  if (error || !deptData) {
    return (
      <div className="max-w-xl mx-auto py-16 text-center space-y-4">
        <div className="text-3xl">⚠️</div>
        <h2 className="text-xl font-bold text-slate-800">Department Information Not Available</h2>
        <p className="text-sm text-slate-500">{error || 'Could not find the requested municipal department.'}</p>
        <Link to="/help" className="inline-block px-5 py-2.5 bg-blue-600 text-white font-bold rounded-xl text-xs">
          Return to Help Centre
        </Link>
      </div>
    );
  }

  const deptName = lang === 'mr' && deptData.name_mr ? deptData.name_mr : (lang === 'hi' && deptData.name_hi ? deptData.name_hi : deptData.name);
  const deptDesc = lang === 'mr' && deptData.description_mr ? deptData.description_mr : (lang === 'hi' && deptData.description_hi ? deptData.description_hi : deptData.description);
  const deptAiSummary = lang === 'mr' && deptData.aiSummary_mr ? deptData.aiSummary_mr : (lang === 'hi' && deptData.aiSummary_hi ? deptData.aiSummary_hi : deptData.aiSummary);

  return (
    <div className="space-y-8 max-w-7xl mx-auto pb-16 text-left">
      {/* Breadcrumb & Navigation */}
      <div className="flex flex-wrap items-center justify-between gap-3 text-xs text-slate-500 border-b border-slate-200 pb-3">
        <div className="flex items-center gap-3">
          <BackButton fallbackTo="/help" />
          <div className="flex items-center gap-2">
            <Link to="/help" className="hover:text-blue-600 font-semibold flex items-center gap-1">
              <span>📚 Help Centre</span>
            </Link>
            <span>/</span>
            <span className="text-slate-800 font-bold">{deptData.name}</span>
          </div>
        </div>

        {/* Language Switcher */}
        <div className="flex items-center gap-1 bg-slate-100 p-1 rounded-xl">
          <button
            onClick={() => setLang('en')}
            className={`px-2.5 py-1 rounded-lg text-xs font-bold transition-all ${
              lang === 'en' ? 'bg-white text-blue-700 shadow-xs' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            English
          </button>
          <button
            onClick={() => setLang('mr')}
            className={`px-2.5 py-1 rounded-lg text-xs font-bold transition-all ${
              lang === 'mr' ? 'bg-white text-blue-700 shadow-xs' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            मराठी
          </button>
          <button
            onClick={() => setLang('hi')}
            className={`px-2.5 py-1 rounded-lg text-xs font-bold transition-all ${
              lang === 'hi' ? 'bg-white text-blue-700 shadow-xs' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            हिंदी
          </button>
        </div>
      </div>

      {/* Department Hero Header */}
      <div className="bg-gradient-to-r from-blue-900 via-indigo-900 to-slate-900 text-white rounded-3xl p-6 sm:p-10 shadow-lg relative overflow-hidden">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
          <div className="space-y-3 max-w-2xl">
            <div className="flex items-center gap-3">
              <span className="text-4xl p-2 bg-white/10 rounded-2xl backdrop-blur-xs">
                {deptData.icon}
              </span>
              <div>
                <span className="text-[11px] font-mono uppercase px-2.5 py-0.5 rounded-full bg-blue-500/30 text-blue-200 border border-blue-400/30 font-bold">
                  {deptData.code} Department
                </span>
                <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight mt-1">
                  {deptName}
                </h1>
              </div>
            </div>

            <p className="text-blue-100/90 text-sm sm:text-base leading-relaxed">
              {deptDesc}
            </p>

            <div className="pt-2 flex flex-wrap gap-2 text-xs">
              <a
                href={deptData.officialWebsiteUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="px-3 py-1.5 bg-white/15 hover:bg-white/25 text-white rounded-lg transition-colors flex items-center gap-1 border border-white/20"
              >
                <span>🌐</span> Official MBMC Portal ↗
              </a>
              <span className="px-3 py-1.5 bg-blue-500/20 text-blue-200 rounded-lg border border-blue-400/20">
                {documents.length} Official Documents Indexed
              </span>
            </div>
          </div>

          {/* Quick Action Buttons */}
          <div className="flex flex-col gap-2.5 sm:min-w-[240px]">
            <button
              onClick={() => setIsAskAIOpen(true)}
              className="w-full py-3 px-4 bg-blue-500 hover:bg-blue-600 text-white font-extrabold text-xs sm:text-sm rounded-xl shadow-md transition-all flex items-center justify-center gap-2"
            >
              <span>🤖</span> Ask AI About Rules →
            </button>
            <button
              onClick={() => setIsCheckerOpen(true)}
              className="w-full py-2.5 px-4 bg-white/10 hover:bg-white/20 text-white font-bold text-xs rounded-xl border border-white/20 transition-all flex items-center justify-center gap-2"
            >
              <span>📋</span> Check Before You Complain
            </button>
            <button
              onClick={() => navigate(`/report?category=${encodeURIComponent(deptData.name)}`)}
              className="w-full py-2.5 px-4 bg-slate-800/80 hover:bg-slate-800 text-blue-200 font-semibold text-xs rounded-xl border border-slate-700 transition-all flex items-center justify-center gap-2"
            >
              <span>📝</span> Continue to Complaint
            </button>
          </div>
        </div>
      </div>

      {/* AI-Generated Short Summary Card */}
      {deptAiSummary && (
        <div className="bg-gradient-to-r from-blue-50 via-indigo-50 to-white border border-blue-200 rounded-2xl p-6 shadow-xs">
          <div className="flex items-center gap-2 mb-2">
            <span className="text-lg">🤖</span>
            <span className="text-xs font-extrabold uppercase tracking-wider text-blue-900">
              AI-Generated Citizen Summary (सरलीकृत सारांश):
            </span>
          </div>
          <p className="text-sm text-slate-800 font-medium leading-relaxed">
            {deptAiSummary}
          </p>
        </div>
      )}

      {/* Important Regulations, Permissions, Restrictions & Responsibilities Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Important Regulations */}
        <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-xs space-y-3">
          <h3 className="font-extrabold text-base text-slate-900 flex items-center gap-2">
            <span>📜</span> Important Regulations
          </h3>
          <ul className="space-y-2 text-xs text-slate-700">
            {deptData.importantRegulations?.map((reg, idx) => (
              <li key={idx} className="p-3 bg-slate-50 rounded-xl border border-slate-100 flex items-start gap-2">
                <span className="text-blue-600 font-bold">§</span>
                <span>{reg}</span>
              </li>
            ))}
          </ul>
        </div>

        {/* Permissions & Restrictions */}
        <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-xs space-y-4">
          <div>
            <h3 className="font-extrabold text-base text-emerald-800 flex items-center gap-2 mb-2">
              <span>✓</span> Permissible Activities
            </h3>
            <ul className="space-y-1.5 text-xs text-slate-700">
              {deptData.permissions?.map((perm, idx) => (
                <li key={idx} className="flex items-start gap-2">
                  <span className="text-emerald-600 font-bold">✓</span>
                  <span>{perm}</span>
                </li>
              ))}
            </ul>
          </div>

          <div className="pt-3 border-t border-slate-100">
            <h3 className="font-extrabold text-base text-red-800 flex items-center gap-2 mb-2">
              <span>✕</span> Strict Prohibitions & Violations
            </h3>
            <ul className="space-y-1.5 text-xs text-slate-700">
              {deptData.restrictions?.map((rest, idx) => (
                <li key={idx} className="flex items-start gap-2">
                  <span className="text-red-500 font-bold">✕</span>
                  <span>{rest}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>

        {/* Citizen Responsibilities */}
        <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-xs space-y-3">
          <h3 className="font-extrabold text-base text-indigo-900 flex items-center gap-2">
            <span>🤝</span> Citizen Responsibilities
          </h3>
          <ul className="space-y-2 text-xs text-slate-700">
            {deptData.citizenResponsibilities?.map((resp, idx) => (
              <li key={idx} className="p-2.5 bg-indigo-50/50 rounded-xl border border-indigo-100 flex items-start gap-2">
                <span className="text-indigo-600 font-bold">•</span>
                <span>{resp}</span>
              </li>
            ))}
          </ul>
        </div>

        {/* Common Violations */}
        <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-xs space-y-3">
          <h3 className="font-extrabold text-base text-amber-900 flex items-center gap-2">
            <span>⚠️</span> Common Violations Reported
          </h3>
          <ul className="space-y-2 text-xs text-slate-700">
            {deptData.commonViolations?.map((violation, idx) => (
              <li key={idx} className="p-2.5 bg-amber-50/60 rounded-xl border border-amber-200 flex items-start gap-2">
                <span className="text-amber-600 font-bold">!</span>
                <span>{violation}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* Official Documents Library */}
      <div className="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 shadow-xs space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 pb-4">
          <div>
            <h3 className="text-lg font-bold text-slate-900 flex items-center gap-2">
              <span>📑</span> Official Department Documents & Policies
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Authentic government Gazettes, notifications, and Acts for {deptData.name}.
            </p>
          </div>

          <div className="w-full sm:w-64">
            <input
              type="text"
              value={searchQuery}
              onChange={e => setSearchQuery(e.target.value)}
              placeholder="Filter department documents..."
              className="w-full px-3 py-1.5 rounded-lg border border-slate-300 text-xs bg-slate-50 focus:bg-white"
            />
          </div>
        </div>

        {filteredDocs.length === 0 ? (
          <div className="py-12 text-center text-slate-500 text-xs">
            No official documents match your search query.
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {filteredDocs.map((doc) => {
              const docTitle = lang === 'mr' && doc.title_mr ? doc.title_mr : (lang === 'hi' && doc.title_hi ? doc.title_hi : doc.title);
              return (
                <div
                  key={doc.documentId}
                  className="p-4 bg-slate-50/70 border border-slate-200 rounded-xl hover:border-blue-400 hover:shadow-xs transition-all flex flex-col justify-between"
                >
                  <div className="space-y-2">
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-[10px] font-bold bg-blue-100 text-blue-800 px-2 py-0.5 rounded">
                        {doc.category}
                      </span>
                      <span className="text-[10px] font-mono text-slate-400">
                        {doc.documentId}
                      </span>
                    </div>

                    <h4 className="font-bold text-sm text-slate-900 line-clamp-2">
                      {docTitle}
                    </h4>

                    <p className="text-xs text-slate-600 line-clamp-2">
                      {doc.description}
                    </p>

                    <div className="text-[11px] text-slate-500">
                      <strong>Authority:</strong> {doc.issuingAuthority} • <strong>Date:</strong> {doc.publicationDate || 'Official Archive'}
                    </div>
                  </div>

                  <div className="pt-3 border-t border-slate-200 mt-3 flex items-center gap-2">
                    <button
                      type="button"
                      onClick={() => setSelectedDocForViewer(doc)}
                      className="flex-1 py-1.5 px-3 bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs rounded-lg transition-colors flex items-center justify-center gap-1 shadow-xs"
                    >
                      <span>📄</span> View Original Document
                    </button>
                    <a
                      href={doc.officialUrl}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="py-1.5 px-3 bg-white border border-slate-300 hover:bg-slate-100 text-slate-700 text-xs font-semibold rounded-lg"
                    >
                      Source ↗
                    </a>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Frequently Asked Questions */}
      {faqs.length > 0 && (
        <div className="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 shadow-xs space-y-4">
          <div>
            <span className="text-[10px] font-extrabold uppercase tracking-wider text-amber-700 block">
              Frequently Asked Questions:
            </span>
            <h3 className="text-lg font-bold text-slate-900">
              Department FAQs & Practical Violation Clarifications
            </h3>
          </div>

          <div className="space-y-3">
            {faqs.map((faq) => {
              const isExpanded = expandedFaq === faq.id;
              const qText = lang === 'mr' && faq.question_mr ? faq.question_mr : (lang === 'hi' && faq.question_hi ? faq.question_hi : faq.question);
              const aText = lang === 'mr' && faq.answer_mr ? faq.answer_mr : (lang === 'hi' && faq.answer_hi ? faq.answer_hi : faq.answer);

              return (
                <div key={faq.id} className="border border-slate-200 rounded-xl overflow-hidden">
                  <button
                    onClick={() => setExpandedFaq(isExpanded ? null : faq.id)}
                    className="w-full p-4 text-left font-semibold text-slate-900 bg-slate-50/60 hover:bg-slate-100/80 flex items-center justify-between gap-4 text-xs sm:text-sm"
                  >
                    <span><strong>Q.</strong> {qText}</span>
                    <span className="text-slate-400 font-bold">{isExpanded ? '−' : '+'}</span>
                  </button>
                  {isExpanded && (
                    <div className="p-4 bg-white border-t border-slate-200 text-xs text-slate-700 space-y-2 leading-relaxed">
                      <p>{aText}</p>
                      {faq.relatedRule && (
                        <div className="text-[11px] text-blue-700 font-semibold pt-1 border-t border-slate-100">
                          📜 Provision: {faq.relatedRule}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Non-blocking Advisory Banner */}
      <div className="p-5 bg-gradient-to-r from-blue-50 to-indigo-50 border border-blue-200 rounded-2xl flex flex-col sm:flex-row items-center justify-between gap-4">
        <div className="space-y-1">
          <h4 className="font-bold text-sm text-blue-950 flex items-center gap-2">
            <span>ℹ️</span> Ready to report a suspected civic issue?
          </h4>
          <p className="text-xs text-blue-800 leading-relaxed max-w-2xl">
            You do not need to prove that an activity is illegal. Citizens cannot verify backend permits. 
            Submit your observations, and municipal field officers will inspect on-site.
          </p>
        </div>
        <button
          onClick={() => navigate(`/report?category=${encodeURIComponent(deptData.name)}`)}
          className="px-6 py-2.5 bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs rounded-xl shadow-sm transition-all whitespace-nowrap"
        >
          Proceed to Report Issue →
        </button>
      </div>

      {/* Integrated PDF Viewer Modal */}
      {selectedDocForViewer && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/80 backdrop-blur-sm">
          <div className="bg-white rounded-2xl shadow-2xl border border-slate-200 w-full max-w-4xl h-[85vh] flex flex-col overflow-hidden">
            <div className="px-6 py-3 bg-slate-900 text-white flex items-center justify-between gap-3">
              <span className="truncate font-bold text-sm">
                📄 {selectedDocForViewer.title}
              </span>
              <div className="flex items-center gap-2">
                <a
                  href={selectedDocForViewer.officialUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="px-3 py-1 bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold rounded-lg"
                >
                  Open in New Tab ↗
                </a>
                <button
                  type="button"
                  onClick={() => setSelectedDocForViewer(null)}
                  className="text-slate-400 hover:text-white px-2 py-1"
                >
                  ✕
                </button>
              </div>
            </div>
            <div className="px-4 py-2 bg-amber-50 text-amber-900 text-xs border-b border-amber-200">
              Note: If this official government file is restricted by frame security headers, click 'Open in New Tab' above to view the original source.
            </div>
            <div className="flex-1 bg-slate-100">
              <iframe
                src={selectedDocForViewer.officialUrl}
                title={selectedDocForViewer.title}
                className="w-full h-full border-0"
              />
            </div>
            <div className="px-6 py-2 bg-white border-t border-slate-200 text-right">
              <button
                type="button"
                onClick={() => setSelectedDocForViewer(null)}
                className="px-4 py-1.5 bg-slate-200 hover:bg-slate-300 text-slate-800 text-xs font-bold rounded-lg"
              >
                Close Viewer
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Ask AI Rules Modal */}
      <AskAIRulesModal
        isOpen={isAskAIOpen}
        onClose={() => setIsAskAIOpen(false)}
        initialDepartmentId={deptData.id}
        initialDepartmentName={deptData.name}
      />

      {/* Complaint Eligibility Checker Wizard */}
      <ComplaintEligibilityChecker
        isOpen={isCheckerOpen}
        onClose={() => setIsCheckerOpen(false)}
        initialDepartmentId={deptData.id}
      />
    </div>
  );
}

