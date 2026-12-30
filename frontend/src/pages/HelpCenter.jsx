import { useState, useEffect } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { API_BASE_URL } from '../api/config';
import AskAIRulesModal from '../components/AskAIRulesModal';
import ComplaintEligibilityChecker from '../components/ComplaintEligibilityChecker';
import BackButton from '../components/BackButton';

export default function HelpCenter() {
  const [searchParams, setSearchParams] = useSearchParams();
  const initialDept = searchParams.get('dept') || 'ALL';
  const initialQuery = searchParams.get('q') || '';

  const [lang, setLang] = useState('en'); // 'en', 'mr', 'hi'
  const [departments, setDepartments] = useState([]);
  const [documents, setDocuments] = useState([]);
  const [faqs, setFaqs] = useState([]);
  const [selectedDept, setSelectedDept] = useState(initialDept);
  const [searchQuery, setSearchQuery] = useState(initialQuery);
  const [selectedCategory, setSelectedCategory] = useState('ALL');
  const [selectedDocForViewer, setSelectedDocForViewer] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [expandedFaq, setExpandedFaq] = useState(null);

  // Modals
  const [isAskAIOpen, setIsAskAIOpen] = useState(false);
  const [isCheckerOpen, setIsCheckerOpen] = useState(false);
  const [checkerDept, setCheckerDept] = useState('HELP-ADV');
  const [presetQuestion, setPresetQuestion] = useState('');

  // Translations
  const t = {
    en: {
      badge: "Official Municipal Regulations & Policies",
      title: "Civic Help Centre & Official Rules",
      subtitle: "Review authentic government notifications, municipal circulars, and Acts before submitting your grievance.",
      searchPlaceholder: "Search civic rules, departments, keywords (e.g., hoarding, tree cutting, water leak)...",
      allDepartments: "All Departments",
      allCategories: "All Categories",
      filterByDept: "Filter by Department",
      filterByCategory: "Document Category",
      verifiedBadge: "Verified Official Source",
      viewDoc: "View Document",
      openOfficialWeb: "Open Official Source",
      officialWebsite: "Official Portal",
      noDocsFound: "No official documents match your search criteria.",
      resetFilters: "Reset Filters",
      topicsHandled: "Key Complaint Topics Handled:",
      explanatoryNote: "CivicResolve Explanatory Summary",
      authority: "Issuing Authority",
      published: "Published",
      lastVerified: "Last Verified",
      languageLabel: "Language",
      faqsTitle: "Common Civic Guidelines & Violations FAQs",
      faqsSubtitle: "Understand what is legally permissible versus what constitutes an actionable municipal violation.",
      reportSuspicionNote: "Suspected violations can always be submitted. CivicResolve routes your report to designated municipal officers for on-site permit and boundary verification.",
      fileComplaintBtn: "Proceed to Report Issue",
      pdfViewerTitle: "Official Document Viewer",
      openInNewTab: "Open in New Tab",
      closeViewer: "Close Viewer",
      iframeNotice: "Note: Some government portals restrict embedding inside third-party frames for security. If the document does not render below, click 'Open in New Tab' to view the original file directly.",
      documentDetails: "Document Details"
    },
    mr: {
      badge: "अधिकृत शासकीय नियम आणि धोरणे",
      title: "नागरी मदत केंद्र व अधिकृत नियमावली",
      subtitle: "तक्रार नोंदवण्यापूर्वी शासकीय शासन निर्णय, महापालिका परिपत्रके आणि संबंधित कायदे जाणून घ्या.",
      searchPlaceholder: "नियम, विभाग किंवा तक्रार विषय शोधा (उदा. होर्डिंग, वृक्षतोड, पाणी गळती)...",
      allDepartments: "सर्व विभाग",
      allCategories: "सर्व प्रकार",
      filterByDept: "विभाग निवडा",
      filterByCategory: "दस्तऐवज प्रकार",
      verifiedBadge: "पडताळणीकृत अधिकृत स्रोत",
      viewDoc: "दस्तऐवज पहा",
      openOfficialWeb: "अधिकृत संकेतस्थळ उघडा",
      officialWebsite: "अधिकृत पोर्टल",
      noDocsFound: "आपल्या शोध निकषांनुसार कोणतेही अधिकृत दस्तऐवज आढळले नाहीत.",
      resetFilters: "फिल्टर रीसेट करा",
      topicsHandled: "हा विभाग हाताळत असलेले तक्रार विषय:",
      explanatoryNote: "CivicResolve स्पष्टीकरणात्मक सारांश",
      authority: "जारी करणारे प्राधिकरण",
      published: "प्रसिद्ध दिनांक",
      lastVerified: "शेवटची पडताळणी",
      languageLabel: "भाषा",
      faqsTitle: "सामान्य नागरी नियम आणि उल्लंघनाबाबत प्रश्नोत्तरे",
      faqsSubtitle: "कायद्यानुसार काय अनुज्ञेय आहे आणि कशावर महापालिका कारवाई करू शकते हे जाणून घ्या.",
      reportSuspicionNote: "संशयित उल्लंघनांची तक्रार नागरिक करू शकतात. महापालिका अधिकारी जागेवर जाऊन परवान्याची आणि नियमांची खात्री करतात.",
      fileComplaintBtn: "तक्रार नोंदवा",
      pdfViewerTitle: "अधिकृत दस्तऐवज दर्शक",
      openInNewTab: "नवीन टॅबमध्ये उघडा",
      closeViewer: "बंद करा",
      iframeNotice: "टीप: काही शासकीय संकेतस्थळे सुरक्षिततेसाठी थेट फ्रेममध्ये उघडण्यास प्रतिबंध करतात. दस्तऐवज खाली न दिसल्यास 'नवीन टॅबमध्ये उघडा' बटणावर क्लिक करा.",
      documentDetails: "दस्तऐवज तपशील"
    },
    hi: {
      badge: "आधिकारिक नगर पालिका नियम एवं नीतियां",
      title: "नागरिक सहायता केंद्र एवं आधिकारिक नियमावली",
      subtitle: "शिकायत दर्ज करने से पहले सरकारी अधिसूचनाएं, नगर निगम परिपत्र और प्रासंगिक अधिनियम देखें।",
      searchPlaceholder: "नियम, विभाग या शिकायत विषय खोजें (उदा. होर्डिंग, वृक्ष कटाई, पानी रिसाव)...",
      allDepartments: "सभी विभाग",
      allCategories: "सभी श्रेणियां",
      filterByDept: "विभाग चुनें",
      filterByCategory: "दस्तावेज़ श्रेणी",
      verifiedBadge: "सत्यापित आधिकारिक स्रोत",
      viewDoc: "दस्तावेज़ देखें",
      openOfficialWeb: "आधिकारिक स्रोत खोलें",
      officialWebsite: "आधिकारिक पोर्टल",
      noDocsFound: "आपके खोज मानदंडों से मेल खाने वाला कोई आधिकारिक दस्तावेज़ नहीं मिला।",
      resetFilters: "फ़िल्टर रीसेट करें",
      topicsHandled: "इस विभाग द्वारा नियंत्रित मुख्य विषय:",
      explanatoryNote: "CivicResolve व्याख्यात्मक सारांश",
      authority: "जारीकर्ता प्राधिकरण",
      published: "प्रकाशित",
      lastVerified: "अंतिम सत्यापित",
      languageLabel: "भाषा",
      faqsTitle: "सामान्य नागरिक दिशानिर्देश एवं उल्लंघन संबंधी प्रश्नोत्तरी",
      faqsSubtitle: "कानूनी रूप से क्या अनुमेय है और क्या उल्लंघन बनता है, इसे समझें।",
      reportSuspicionNote: "संदिग्ध उल्लंघनों की शिकायत नागरिक कर सकते हैं। नगर निगम अधिकारी मौके पर जाकर अनुमति की जांच करते हैं।",
      fileComplaintBtn: "शिकायत दर्ज करें",
      pdfViewerTitle: "आधिकारिक दस्तावेज़ दर्शक",
      openInNewTab: "नए टैब में खोलें",
      closeViewer: "बंद करें",
      iframeNotice: "नोट: कुछ सरकारी पोर्टल सुरक्षा कारणों से फ्रेम में सीधे खुलने की अनुमति नहीं देते। दस्तावेज़ न दिखने पर 'नए टैब में खोलें' पर क्लिक करें।",
      documentDetails: "दस्तावेज़ विवरण"
    }
  };

  const currentT = t[lang];

  useEffect(() => {
    fetchData();
  }, []);

  useEffect(() => {
    if (initialDept && initialDept !== 'ALL') {
      setSelectedDept(initialDept);
    }
    if (initialQuery) {
      setSearchQuery(initialQuery);
    }
  }, [searchParams]);

  const fetchData = async () => {
    setLoading(true);
    setError('');
    try {
      const [deptRes, docsRes, faqsRes] = await Promise.all([
        fetch(`${API_BASE_URL}/api/help/departments`),
        fetch(`${API_BASE_URL}/api/help/documents`),
        fetch(`${API_BASE_URL}/api/help/faqs`)
      ]);

      if (!deptRes.ok || !docsRes.ok) {
        throw new Error('Failed to fetch Help Centre data');
      }

      const deptsData = await deptRes.json();
      const docsData = await docsRes.json();
      const faqsData = faqsRes.ok ? await faqsRes.json() : [];

      setDepartments(deptsData);
      setDocuments(docsData);
      setFaqs(faqsData);
    } catch (err) {
      console.error("HelpCentre Fetch Error:", err);
      setError("Unable to load Help Centre information. Please check your connection.");
    } finally {
      setLoading(false);
    }
  };

  // Filter documents
  const filteredDocuments = documents.filter(doc => {
    // Dept filter
    if (selectedDept !== 'ALL' && doc.departmentId !== selectedDept) {
      return false;
    }
    // Category filter
    if (selectedCategory !== 'ALL' && doc.category !== selectedCategory) {
      return false;
    }
    // Search query
    if (searchQuery.trim()) {
      const q = searchQuery.toLowerCase();
      const matchTitle = doc.title.toLowerCase().includes(q) || (doc.title_mr && doc.title_mr.toLowerCase().includes(q));
      const matchDesc = doc.description.toLowerCase().includes(q) || (doc.description_mr && doc.description_mr.toLowerCase().includes(q));
      const matchDept = doc.departmentName.toLowerCase().includes(q);
      const matchAuthority = doc.issuingAuthority.toLowerCase().includes(q);
      const matchCats = doc.relatedComplaintCategories?.some(c => c.toLowerCase().includes(q));
      if (!matchTitle && !matchDesc && !matchDept && !matchAuthority && !matchCats) {
        return false;
      }
    }
    return true;
  });

  // Unique document categories for filter
  const docCategories = ['ALL', ...new Set(documents.map(d => d.category))];

  const handleSelectDept = (deptId) => {
    setSelectedDept(deptId);
    setSearchParams(deptId === 'ALL' ? {} : { dept: deptId });
  };

  const handleClearFilters = () => {
    setSelectedDept('ALL');
    setSelectedCategory('ALL');
    setSearchQuery('');
    setSearchParams({});
  };

  return (
    <div className="space-y-8 max-w-7xl mx-auto pb-12">
      {/* Top Banner & Header */}
      <div className="bg-gradient-to-r from-blue-900 via-indigo-900 to-slate-900 text-white rounded-2xl p-6 sm:p-10 shadow-lg relative overflow-hidden">
        <div className="absolute right-0 top-0 translate-x-8 -translate-y-8 w-64 h-64 bg-blue-500/10 rounded-full blur-3xl pointer-events-none" />
        
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-4">
          <div className="flex items-center gap-3 flex-wrap">
            <BackButton fallbackTo="/" variant="light" />
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-500/20 text-blue-200 border border-blue-400/30 text-xs font-semibold uppercase tracking-wider">
              🏛️ {currentT.badge}
            </div>
          </div>

          {/* Language Toggle */}
          <div className="flex items-center bg-slate-800/80 p-1 rounded-xl border border-slate-700/60 self-start md:self-auto">
            <button
              onClick={() => setLang('en')}
              className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all ${
                lang === 'en' 
                  ? 'bg-blue-600 text-white shadow' 
                  : 'text-slate-300 hover:text-white'
              }`}
            >
              English
            </button>
            <button
              onClick={() => setLang('mr')}
              className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all ${
                lang === 'mr' 
                  ? 'bg-blue-600 text-white shadow' 
                  : 'text-slate-300 hover:text-white'
              }`}
            >
              मराठी (Marathi)
            </button>
            <button
              onClick={() => setLang('hi')}
              className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all ${
                lang === 'hi' 
                  ? 'bg-blue-600 text-white shadow' 
                  : 'text-slate-300 hover:text-white'
              }`}
            >
              हिंदी (Hindi)
            </button>
          </div>
        </div>

        <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight mb-3">
          {currentT.title}
        </h1>
        <p className="text-blue-100/90 text-base sm:text-lg max-w-3xl leading-relaxed mb-8">
          {currentT.subtitle}
        </p>

        {/* Real-time Search Box */}
        <div className="relative max-w-2xl">
          <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none text-slate-400 text-lg">
            🔍
          </div>
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder={currentT.searchPlaceholder}
            className="w-full pl-11 pr-10 py-3.5 rounded-xl bg-white text-slate-900 placeholder-slate-400 shadow-lg text-sm sm:text-base focus:ring-4 focus:ring-blue-400/40 focus:outline-none transition-all"
          />
          {searchQuery && (
            <button
              onClick={() => setSearchQuery('')}
              className="absolute inset-y-0 right-0 pr-3 flex items-center text-slate-400 hover:text-slate-600"
            >
              ✕
            </button>
          )}
        </div>

        {/* Action Link to Report */}
        <div className="mt-6 flex flex-wrap items-center gap-4 text-xs sm:text-sm text-blue-200">
          <span>{currentT.reportSuspicionNote}</span>
          <Link
            to="/report"
            className="inline-flex items-center gap-1.5 px-3 py-1.5 bg-blue-500 hover:bg-blue-600 text-white font-semibold rounded-lg transition-colors shadow-sm ml-auto"
          >
            {currentT.fileComplaintBtn} →
          </Link>
        </div>
      </div>

      {/* AI Rules Assistant & Pre-Complaint Diagnostic Banner */}
      <div className="bg-gradient-to-r from-emerald-950 via-teal-900 to-slate-900 text-white rounded-2xl p-6 sm:p-8 shadow-lg border border-teal-500/30">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
          <div className="space-y-2 max-w-2xl">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-teal-500/20 text-teal-300 border border-teal-400/30 text-xs font-semibold">
              ✨ {lang === 'mr' ? 'एआय-सक्षम नागरी नियमावली सहाय्यक' : lang === 'hi' ? 'एआई-संचालित नागरिक नियमावली सहायक' : 'AI-Powered Municipal Rules Assistant'}
            </div>
            <h2 className="text-2xl sm:text-3xl font-extrabold tracking-tight">
              {lang === 'mr' 
                ? 'शासकीय नियमांविषयी AI ला थेट विचारा' 
                : lang === 'hi'
                ? 'सरकारी नियमों के बारे में AI से सीधे पूछें'
                : 'Ask AI About Municipal Rules & Regulations'}
            </h2>
            <p className="text-sm sm:text-base text-teal-100/90 leading-relaxed">
              {lang === 'mr'
                ? 'लांबलचक शासकीय परिपत्रके वाचण्याची गरज नाही. होर्डिंग परवानगी, वृक्षतोड, पाणी समस्या किंवा कचरा व्यवस्थापनाबाबत प्रश्न विचारा व त्वरित अधिकृत संदर्भ मिळवा.'
                : lang === 'hi'
                ? 'लंबे सरकारी परिपत्रक पढ़ने की आवश्यकता नहीं है। होर्डिंग अनुमति, पेड़ कटाई, पानी की समस्या या कचरा प्रबंधन पर प्रश्न पूछें और तुरंत आधिकारिक संदर्भ प्राप्त करें।'
                : 'No need to read lengthy government gazettes. Ask any question in plain English, Marathi, Hindi, or Hinglish and get verified answers cited directly from authentic municipal documents.'}
            </p>
          </div>

          <div className="flex flex-col sm:flex-row gap-3 flex-shrink-0">
            <button
              onClick={() => {
                setPresetQuestion('');
                setIsAskAIOpen(true);
              }}
              className="px-5 py-3.5 bg-gradient-to-r from-teal-500 to-emerald-600 hover:from-teal-600 hover:to-emerald-700 text-white font-bold text-sm rounded-xl shadow-lg transition-all flex items-center justify-center gap-2"
            >
              <span>🤖</span>
              <span>{lang === 'mr' ? 'AI ला प्रश्न विचारा' : lang === 'hi' ? 'AI से प्रश्न पूछें' : 'Ask AI About Rules'}</span>
            </button>
            <button
              onClick={() => {
                setCheckerDept(selectedDept !== 'ALL' ? selectedDept : 'HELP-ADV');
                setIsCheckerOpen(true);
              }}
              className="px-5 py-3.5 bg-slate-800/90 hover:bg-slate-800 border border-teal-400/40 text-teal-200 font-bold text-sm rounded-xl shadow transition-all flex items-center justify-center gap-2"
            >
              <span>📋</span>
              <span>{lang === 'mr' ? 'तक्रारीची तपासणी करा' : lang === 'hi' ? 'शिकायत पात्रता जांचें' : 'Check Before You Complain'}</span>
            </button>
          </div>
        </div>

        {/* Sample Question Chips */}
        <div className="mt-5 pt-4 border-t border-teal-800/60">
          <span className="text-xs font-semibold text-teal-300 block mb-2">
            💡 {lang === 'mr' ? 'वारंवार विचारले जाणारे प्रश्न (क्लिक करून विचारा):' : lang === 'hi' ? 'अक्सर पूछे जाने वाले प्रश्न (क्लिक करके पूछें):' : 'Popular Questions (Click to Ask AI):'}
          </span>
          <div className="flex flex-wrap gap-2">
            {[
              { q: 'Does a promotional banner require permission?', dept: 'HELP-ADV' },
              { q: 'Is permission required before cutting or trimming a tree?', dept: 'HELP-TREE' },
              { q: 'What are the rules regarding unauthorized water connections?', dept: 'HELP-WATER' },
              { q: 'What are the rules regarding waste segregation and dumping?', dept: 'HELP-SWM' },
              { q: 'What happens if a shop signboard encroaches on the footpath?', dept: 'HELP-ENC' },
            ].map((item, idx) => (
              <button
                key={idx}
                onClick={() => {
                  setSelectedDept(item.dept);
                  setPresetQuestion(item.q);
                  setIsAskAIOpen(true);
                }}
                className="text-xs bg-teal-950/60 hover:bg-teal-900 text-teal-200 hover:text-white px-3 py-1.5 rounded-lg border border-teal-700/50 transition-colors flex items-center gap-1.5 text-left"
              >
                <span>💬</span> {item.q}
              </button>
            ))}
          </div>
        </div>
      </div>

      {error && (
        <div className="p-4 bg-red-50 border border-red-200 rounded-xl text-red-700 text-sm">
          {error}
        </div>
      )}

      {/* Department Cards Grid */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-xl font-bold text-slate-900 flex items-center gap-2">
            <span>🏢</span> {lang === 'en' ? 'Municipal Departments & Categories' : 'महानगरपालिका विभाग व विषय श्रेणी'}
          </h2>
          <span className="text-xs text-slate-500 font-medium">
            {departments.length} {lang === 'en' ? 'Core Departments' : 'मुख्य विभाग'}
          </span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
          {/* All Departments Button Card */}
          <button
            onClick={() => handleSelectDept('ALL')}
            className={`p-4 rounded-xl text-left transition-all border ${
              selectedDept === 'ALL'
                ? 'bg-blue-50 border-blue-600 ring-2 ring-blue-600/20 shadow-sm'
                : 'bg-white border-slate-200 hover:border-slate-300 hover:shadow-sm'
            }`}
          >
            <div className="text-2xl mb-2">📑</div>
            <div className="font-bold text-slate-900 text-base mb-1">
              {currentT.allDepartments}
            </div>
            <p className="text-xs text-slate-500 line-clamp-2">
              {lang === 'en' 
                ? 'Browse all official acts, policies, and circulars across all departments.'
                : 'सर्व विभागांचे अधिकृत कायदे, धोरणे व परिपत्रके पहा.'}
            </p>
            <div className="mt-3 text-xs font-semibold text-blue-600">
              {documents.length} {lang === 'en' ? 'Documents' : 'दस्तऐवज'}
            </div>
          </button>

          {/* Department Cards */}
          {departments.map((dept) => {
            const isSelected = selectedDept === dept.id;
            const deptDocs = documents.filter(d => d.departmentId === dept.id);
            const deptName = lang === 'mr' && dept.name_mr ? dept.name_mr : dept.name;
            const deptDesc = lang === 'mr' && dept.description_mr ? dept.description_mr : dept.description;
            const deptTopics = lang === 'mr' && dept.topics_mr?.length ? dept.topics_mr : dept.topics;

            return (
              <div
                key={dept.id}
                onClick={() => handleSelectDept(dept.id)}
                className={`p-4 rounded-xl text-left transition-all border cursor-pointer flex flex-col justify-between ${
                  isSelected
                    ? 'bg-blue-50/80 border-blue-600 ring-2 ring-blue-600/20 shadow-sm'
                    : 'bg-white border-slate-200 hover:border-blue-300 hover:shadow-md'
                }`}
              >
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-2xl p-1.5 bg-slate-50 rounded-lg border border-slate-100">
                      {dept.icon}
                    </span>
                    <span className="text-[11px] font-mono px-2 py-0.5 rounded bg-slate-100 text-slate-600 font-semibold">
                      {dept.code}
                    </span>
                  </div>

                  <h3 className="font-bold text-slate-900 text-sm sm:text-base mb-1">
                    {deptName}
                  </h3>
                  <p className="text-xs text-slate-600 line-clamp-2 mb-3">
                    {deptDesc}
                  </p>

                  {/* Sample topics */}
                  <div className="space-y-1 mb-3">
                    <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400 block">
                      {lang === 'en' ? 'Covers' : 'समाविष्ट'}:
                    </span>
                    <div className="flex flex-wrap gap-1">
                      {deptTopics.slice(0, 3).map((t, i) => (
                        <span key={i} className="text-[10px] bg-slate-100 text-slate-700 px-1.5 py-0.5 rounded">
                          {t}
                        </span>
                      ))}
                      {deptTopics.length > 3 && (
                        <span className="text-[10px] text-slate-400 px-1">
                          +{deptTopics.length - 3}
                        </span>
                      )}
                    </div>
                  </div>
                </div>

                <div className="pt-3 border-t border-slate-100 flex flex-col gap-2">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold text-blue-700">
                      {deptDocs.length} {lang === 'en' ? 'Official Docs' : lang === 'hi' ? 'दस्तावेज़' : 'अधिकृत दस्तऐवज'}
                    </span>
                    <a
                      href={dept.officialWebsiteUrl}
                      target="_blank"
                      rel="noopener noreferrer"
                      onClick={(e) => e.stopPropagation()}
                      className="text-[11px] text-slate-500 hover:text-blue-600 font-medium flex items-center gap-0.5 underline"
                      title={currentT.openOfficialWeb}
                    >
                      <span>{currentT.officialWebsite}</span> ↗
                    </a>
                  </div>

                  <div className="flex items-center gap-1.5 pt-1">
                    <Link
                      to={`/help/${dept.id}`}
                      onClick={(e) => e.stopPropagation()}
                      className="flex-1 text-center py-1.5 px-2 bg-blue-50 hover:bg-blue-100 text-blue-700 font-bold text-[11px] rounded-lg transition-colors border border-blue-200"
                    >
                      {lang === 'mr' ? 'तपशील व AI सारांश →' : lang === 'hi' ? 'विवरण एवं AI सारांश →' : 'Explore Rules & AI →'}
                    </Link>
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        setSelectedDept(dept.id);
                        setPresetQuestion('');
                        setIsAskAIOpen(true);
                      }}
                      className="p-1.5 bg-teal-50 hover:bg-teal-100 text-teal-700 border border-teal-200 rounded-lg text-xs font-semibold"
                      title={lang === 'mr' ? 'AI ला विचारा' : 'Ask AI'}
                    >
                      🤖
                    </button>
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        setCheckerDept(dept.id);
                        setIsCheckerOpen(true);
                      }}
                      className="p-1.5 bg-amber-50 hover:bg-amber-100 text-amber-800 border border-amber-200 rounded-lg text-xs font-semibold"
                      title={lang === 'mr' ? 'तक्रारीची तपासणी करा' : 'Check Eligibility'}
                    >
                      📋
                    </button>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* Selected Department Overview Banner if specific dept selected */}
      {selectedDept !== 'ALL' && (() => {
        const currentDeptObj = departments.find(d => d.id === selectedDept);
        if (!currentDeptObj) return null;
        const currentDeptName = lang === 'mr' && currentDeptObj.name_mr ? currentDeptObj.name_mr : (lang === 'hi' && currentDeptObj.name_hi ? currentDeptObj.name_hi : currentDeptObj.name);
        const currentDeptDesc = lang === 'mr' && currentDeptObj.description_mr ? currentDeptObj.description_mr : currentDeptObj.description;
        const topicsList = lang === 'mr' && currentDeptObj.topics_mr?.length ? currentDeptObj.topics_mr : currentDeptObj.topics;

        return (
          <div className="bg-slate-100/90 border border-slate-200 rounded-2xl p-6">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-4">
              <div className="flex items-center gap-3">
                <span className="text-4xl">{currentDeptObj.icon}</span>
                <div>
                  <h3 className="text-xl font-bold text-slate-900">{currentDeptName}</h3>
                  <p className="text-sm text-slate-600">{currentDeptDesc}</p>
                </div>
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <Link
                  to={`/help/${currentDeptObj.id}`}
                  className="px-3.5 py-2 bg-blue-600 hover:bg-blue-700 text-white font-semibold text-xs rounded-lg shadow-sm transition-colors flex items-center gap-1.5"
                >
                  📖 {lang === 'mr' ? 'संपूर्ण विभाग पान' : lang === 'hi' ? 'विभाग पृष्ठ' : 'Full Department Page'} →
                </Link>
                <button
                  onClick={() => {
                    setPresetQuestion('');
                    setIsAskAIOpen(true);
                  }}
                  className="px-3 py-2 bg-teal-600 hover:bg-teal-700 text-white font-semibold text-xs rounded-lg shadow-sm transition-colors flex items-center gap-1"
                >
                  🤖 Ask AI
                </button>
                <button
                  onClick={() => {
                    setCheckerDept(currentDeptObj.id);
                    setIsCheckerOpen(true);
                  }}
                  className="px-3 py-2 bg-amber-600 hover:bg-amber-700 text-white font-semibold text-xs rounded-lg shadow-sm transition-colors flex items-center gap-1"
                >
                  📋 Check Eligibility
                </button>
                <a
                  href={currentDeptObj.officialWebsiteUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="px-3 py-2 bg-white border border-slate-300 text-slate-800 font-semibold text-xs rounded-lg hover:bg-slate-50 shadow-sm transition-colors flex items-center gap-1.5"
                >
                  🌐 {currentT.openOfficialWeb} ↗
                </a>
                <button
                  onClick={handleClearFilters}
                  className="px-3 py-2 text-xs font-semibold text-slate-500 hover:text-slate-800"
                >
                  {currentT.allDepartments} ✕
                </button>
              </div>
            </div>

            <div>
              <span className="text-xs font-bold text-slate-700 block mb-2 uppercase tracking-wider">
                {currentT.topicsHandled}
              </span>
              <div className="flex flex-wrap gap-1.5">
                {topicsList.map((topic, i) => (
                  <span
                    key={i}
                    onClick={() => setSearchQuery(topic)}
                    className="cursor-pointer text-xs bg-white text-slate-700 px-2.5 py-1 rounded-md border border-slate-200 hover:border-blue-500 hover:text-blue-700 transition-colors"
                  >
                    • {topic}
                  </span>
                ))}
              </div>
            </div>
          </div>
        );
      })()}

      {/* Filter and Results Count Bar */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 pt-4 border-t border-slate-200">
        <div className="flex items-center gap-2 flex-wrap">
          <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">
            {currentT.filterByCategory}:
          </span>
          {docCategories.map(cat => (
            <button
              key={cat}
              onClick={() => setSelectedCategory(cat)}
              className={`px-3 py-1 rounded-full text-xs font-semibold transition-all ${
                selectedCategory === cat
                  ? 'bg-blue-600 text-white shadow-sm'
                  : 'bg-white border border-slate-200 text-slate-600 hover:bg-slate-50'
              }`}
            >
              {cat === 'ALL' ? currentT.allCategories : cat}
            </button>
          ))}
        </div>

        <div className="text-xs font-semibold text-slate-500">
          {lang === 'en' 
            ? `Showing ${filteredDocuments.length} of ${documents.length} official documents`
            : `${documents.length} पैकी ${filteredDocuments.length} अधिकृत दस्तऐवज दाखवत आहे`}
        </div>
      </div>

      {/* Official Documents Library Grid */}
      <section className="space-y-4">
        {loading ? (
          <div className="p-12 text-center text-slate-500 animate-pulse bg-white rounded-xl border border-slate-200">
            {lang === 'en' ? 'Loading authentic government documents...' : 'अधिकृत शासकीय दस्तऐवज लोड होत आहेत...'}
          </div>
        ) : filteredDocuments.length === 0 ? (
          <div className="p-12 text-center bg-white rounded-xl border border-slate-200">
            <div className="text-3xl mb-2">🔍</div>
            <p className="text-slate-700 font-semibold mb-2">{currentT.noDocsFound}</p>
            <button
              onClick={handleClearFilters}
              className="px-4 py-2 text-xs font-bold bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              {currentT.resetFilters}
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            {filteredDocuments.map((doc) => {
              const docTitle = lang === 'mr' && doc.title_mr ? doc.title_mr : doc.title;
              const docDesc = lang === 'mr' && doc.description_mr ? doc.description_mr : doc.description;

              return (
                <div
                  key={doc.documentId}
                  className="bg-white rounded-xl border border-slate-200 shadow-sm hover:shadow-md transition-shadow p-5 flex flex-col justify-between"
                >
                  <div>
                    {/* Header Tags */}
                    <div className="flex flex-wrap items-center justify-between gap-2 mb-2.5">
                      <div className="flex items-center gap-1.5 flex-wrap">
                        <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-blue-100 text-blue-800">
                          {doc.category}
                        </span>
                        <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-slate-100 text-slate-700">
                          {doc.documentType}
                        </span>
                        <span className="px-2 py-0.5 rounded text-[10px] font-medium bg-emerald-50 text-emerald-700 border border-emerald-200 flex items-center gap-1">
                          ✓ {currentT.verifiedBadge}
                        </span>
                      </div>
                      <span className="text-[11px] font-mono text-slate-400">
                        {doc.documentId}
                      </span>
                    </div>

                    {/* Document Title */}
                    <h4 className="text-base font-bold text-slate-900 mb-1 leading-snug">
                      {docTitle}
                    </h4>

                    {/* Issuing Authority */}
                    <div className="text-xs text-slate-500 font-medium mb-3 flex items-center gap-1">
                      <span>🏛️</span>
                      <span>{doc.issuingAuthority}</span>
                    </div>

                    {/* CivicResolve Explanatory Description */}
                    <div className="bg-slate-50 border border-slate-100 rounded-lg p-3 text-xs text-slate-700 mb-4">
                      <span className="font-bold text-slate-900 block mb-1 text-[11px] uppercase tracking-wider">
                        ℹ️ {currentT.explanatoryNote}
                      </span>
                      <p className="leading-relaxed">{docDesc}</p>
                    </div>

                    {/* Meta info */}
                    <div className="grid grid-cols-2 gap-2 text-[11px] text-slate-500 mb-4 pt-1 border-t border-slate-100">
                      <div>
                        <span className="text-slate-400 block">{currentT.published}:</span>
                        <span className="font-medium text-slate-700">{doc.publicationDate || 'Official Archive'}</span>
                      </div>
                      <div>
                        <span className="text-slate-400 block">{currentT.lastVerified}:</span>
                        <span className="font-medium text-emerald-700 font-semibold">{doc.lastVerifiedDate || 'Recent'}</span>
                      </div>
                    </div>

                    {/* Related Complaint Categories Tags */}
                    {doc.relatedComplaintCategories?.length > 0 && (
                      <div className="mb-4">
                        <div className="flex flex-wrap gap-1">
                          {doc.relatedComplaintCategories.map((rc, idx) => (
                            <span key={idx} className="text-[10px] bg-blue-50 text-blue-700 px-2 py-0.5 rounded border border-blue-100">
                              {rc}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>

                  {/* Actions */}
                  <div className="pt-3 border-t border-slate-100 flex items-center gap-2">
                    <button
                      onClick={() => setSelectedDocForViewer(doc)}
                      className="flex-1 py-2 px-3 bg-blue-600 hover:bg-blue-700 text-white font-semibold text-xs rounded-lg transition-colors flex items-center justify-center gap-1.5 shadow-sm"
                    >
                      <span>📄</span> {currentT.viewDoc}
                    </button>
                    <a
                      href={doc.officialUrl}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="py-2 px-3 bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold text-xs rounded-lg transition-colors flex items-center gap-1 border border-slate-200"
                      title={currentT.openOfficialWeb}
                    >
                      <span>🔗</span> {currentT.openOfficialWeb} ↗
                    </a>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </section>

      {/* FAQs and Practical Violations Guidance Section */}
      <section className="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 shadow-sm space-y-6">
        <div>
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-amber-50 text-amber-800 border border-amber-200 text-xs font-bold uppercase tracking-wider mb-2">
            💡 {lang === 'en' ? 'Civic Guidance' : 'नागरी मार्गदर्शक सूचना'}
          </div>
          <h3 className="text-xl sm:text-2xl font-bold text-slate-900">
            {currentT.faqsTitle}
          </h3>
          <p className="text-sm text-slate-600 mt-1">
            {currentT.faqsSubtitle}
          </p>
        </div>

        <div className="space-y-3">
          {faqs.map((faq) => {
            const isExpanded = expandedFaq === faq.id;
            const qText = lang === 'mr' ? faq.question_mr : faq.question;
            const aText = lang === 'mr' ? faq.answer_mr : faq.answer;

            return (
              <div
                key={faq.id}
                className="border border-slate-200 rounded-xl overflow-hidden transition-all"
              >
                <button
                  onClick={() => setExpandedFaq(isExpanded ? null : faq.id)}
                  className="w-full p-4 text-left font-semibold text-slate-900 bg-slate-50/50 hover:bg-slate-100 flex items-center justify-between gap-4 transition-colors text-sm sm:text-base"
                >
                  <span className="flex items-center gap-2">
                    <span className="text-blue-600 font-bold">Q.</span> {qText}
                  </span>
                  <span className="text-slate-400 font-bold text-lg">
                    {isExpanded ? '−' : '+'}
                  </span>
                </button>
                {isExpanded && (
                  <div className="p-4 bg-white border-t border-slate-200 text-sm text-slate-700 space-y-3">
                    <p className="leading-relaxed">{aText}</p>
                    {faq.relatedRule && (
                      <div className="pt-2 border-t border-slate-100 text-xs text-blue-700 font-medium flex items-center gap-1.5">
                        <span>📜</span>
                        <span>
                          <strong>{lang === 'en' ? 'Related Official Provision' : 'संबंधित अधिकृत नियम'}:</strong> {faq.relatedRule}
                        </span>
                      </div>
                    )}
                  </div>
                )}
              </div>
            );
          })}
        </div>

        {/* Disclaimer / Non-blocking note */}
        <div className="p-4 bg-blue-50 border border-blue-200 rounded-xl flex items-start gap-3">
          <span className="text-xl text-blue-600 mt-0.5">ℹ️</span>
          <div className="text-xs sm:text-sm text-blue-900 leading-relaxed">
            <strong>{lang === 'en' ? 'Citizen Advisory:' : 'नागरिकांसाठी महत्त्वाची सूचना:'}</strong>{' '}
            {currentT.reportSuspicionNote}
          </div>
        </div>
      </section>

      {/* Integrated PDF / Document Viewer Modal */}
      {selectedDocForViewer && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/80 backdrop-blur-sm">
          <div className="bg-white rounded-2xl shadow-2xl border border-slate-200 w-full max-w-5xl h-[88vh] flex flex-col overflow-hidden animate-in fade-in zoom-in-95 duration-200">
            {/* Modal Header */}
            <div className="px-6 py-4 bg-slate-900 text-white flex items-center justify-between gap-4">
              <div className="flex items-center gap-3 min-w-0">
                <span className="text-2xl">{selectedDocForViewer.documentType === 'PDF' ? '📕' : '🌐'}</span>
                <div className="min-w-0">
                  <h3 className="font-bold text-base sm:text-lg truncate">
                    {lang === 'mr' && selectedDocForViewer.title_mr ? selectedDocForViewer.title_mr : selectedDocForViewer.title}
                  </h3>
                  <div className="text-xs text-slate-300 truncate">
                    {selectedDocForViewer.issuingAuthority} • {selectedDocForViewer.documentId}
                  </div>
                </div>
              </div>

              <div className="flex items-center gap-2 flex-shrink-0">
                <a
                  href={selectedDocForViewer.officialUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="px-3 py-1.5 bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold rounded-lg transition-colors flex items-center gap-1 shadow"
                >
                  {currentT.openInNewTab} ↗
                </a>
                <button
                  onClick={() => setSelectedDocForViewer(null)}
                  className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
                >
                  ✕
                </button>
              </div>
            </div>

            {/* Notification banner on frame restrictions */}
            <div className="px-6 py-2 bg-amber-50 border-b border-amber-200 text-amber-900 text-xs flex items-center justify-between gap-2">
              <span>{currentT.iframeNotice}</span>
              <a
                href={selectedDocForViewer.officialUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="font-bold underline flex-shrink-0"
              >
                {currentT.openInNewTab} ↗
              </a>
            </div>

            {/* Document Viewer Frame */}
            <div className="flex-1 bg-slate-100 relative">
              <iframe
                src={selectedDocForViewer.officialUrl}
                title={selectedDocForViewer.title}
                className="w-full h-full border-0"
                sandbox="allow-scripts allow-same-origin allow-popups allow-forms"
              />
            </div>

            {/* Modal Footer with details */}
            <div className="px-6 py-3 bg-white border-t border-slate-200 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 text-xs text-slate-600">
              <div className="truncate">
                <strong>{currentT.authority}:</strong> {selectedDocForViewer.issuingAuthority} |{' '}
                <strong>{currentT.lastVerified}:</strong> {selectedDocForViewer.lastVerifiedDate}
              </div>
              <div className="flex items-center gap-3">
                <a
                  href={selectedDocForViewer.officialUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-blue-600 hover:text-blue-800 font-semibold underline truncate max-w-xs"
                >
                  {selectedDocForViewer.officialUrl}
                </a>
                <button
                  onClick={() => setSelectedDocForViewer(null)}
                  className="px-4 py-1.5 bg-slate-200 hover:bg-slate-300 text-slate-800 font-semibold rounded-lg"
                >
                  {currentT.closeViewer}
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
      {/* Ask AI Rules Assistant Modal */}
      <AskAIRulesModal
        isOpen={isAskAIOpen}
        onClose={() => setIsAskAIOpen(false)}
        defaultDepartment={selectedDept !== 'ALL' ? selectedDept : 'HELP-ADV'}
        initialQuestion={presetQuestion}
      />

      {/* Complaint Eligibility Checker Modal */}
      <ComplaintEligibilityChecker
        isOpen={isCheckerOpen}
        onClose={() => setIsCheckerOpen(false)}
        departmentId={checkerDept}
      />
    </div>
  );
}

