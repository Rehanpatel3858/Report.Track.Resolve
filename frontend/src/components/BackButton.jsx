import { useNavigate } from 'react-router-dom';

export default function BackButton({ fallbackTo = '/', variant = 'dark', className = '' }) {
  const navigate = useNavigate();

  const handleBack = () => {
    const idx = window.history.state && typeof window.history.state.idx === 'number'
      ? window.history.state.idx
      : 0;
    if (idx > 0) {
      navigate(-1);
    } else {
      navigate(fallbackTo, { replace: true });
    }
  };

  const variantClasses =
    variant === 'light'
      ? 'bg-white text-slate-900 hover:bg-slate-100 border border-slate-200 shadow-sm'
      : 'bg-slate-900 text-white hover:bg-slate-700 border border-slate-900 shadow-sm';

  return (
    <button
      type="button"
      onClick={handleBack}
      aria-label="Back"
      className={`inline-flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-semibold transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 ${variantClasses} ${className}`}
    >
      <svg
        xmlns="http://www.w3.org/2000/svg"
        viewBox="0 0 20 20"
        fill="currentColor"
        className="w-4 h-4 shrink-0"
        aria-hidden="true"
      >
        <path
          fillRule="evenodd"
          d="M17 10a.75.75 0 01-.75.75H5.612l4.158 3.96a.75.75 0 11-1.04 1.08l-5.5-5.25a.75.75 0 010-1.08l5.5-5.25a.75.75 0 111.04 1.08L5.612 9.25H16.25A.75.75 0 0117 10z"
          clipRule="evenodd"
        />
      </svg>
      <span>Back</span>
    </button>
  );
}
