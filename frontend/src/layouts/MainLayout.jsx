import { Link, Outlet } from 'react-router-dom';

export default function MainLayout() {
  const token = localStorage.getItem('token');
  const role = localStorage.getItem('role');

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <header className="bg-white border-b border-slate-200 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Link to="/" className="text-xl font-bold text-blue-900 tracking-tight flex items-center gap-1.5">
              <span>Civic</span><span className="text-blue-600">Resolve</span>
            </Link>
          </div>
          <nav className="flex gap-4 sm:gap-6 items-center flex-wrap">
            <Link to="/report" className="text-sm font-medium text-slate-600 hover:text-blue-600 transition-colors">
              Report Issue
            </Link>
            <Link 
              to="/help" 
              className="text-sm font-semibold text-blue-700 hover:text-blue-800 bg-blue-50 hover:bg-blue-100 px-3 py-1.5 rounded-lg border border-blue-200 transition-all flex items-center gap-1.5 shadow-sm"
              title="Official Municipal Rules, Regulations & Policies"
            >
              <span>📚</span> Get Help
            </Link>
            <Link to="/citizen" className="text-sm font-medium text-slate-600 hover:text-blue-600 transition-colors">
              Citizen Portal
            </Link>
            <Link to="/officer/login" className="text-sm font-medium text-amber-700 hover:text-amber-900 transition-colors">
              Officer Portal
            </Link>
            <Link to="/admin" className="text-sm font-semibold text-slate-900 hover:text-blue-600 transition-colors bg-slate-100 hover:bg-blue-50 px-3 py-1.5 rounded-lg border border-slate-200">
              Admin Portal
            </Link>
            {token && (
              <button 
                onClick={() => {
                  localStorage.removeItem('token');
                  localStorage.removeItem('role');
                  window.location.href = '/';
                }}
                className="text-xs font-semibold text-red-600 hover:text-red-800 bg-red-50 hover:bg-red-100 px-2.5 py-1.5 rounded-lg transition-colors ml-2"
              >
                Reset Session
              </button>
            )}
          </nav>
        </div>
      </header>
      
      <main className="flex-1 max-w-7xl w-full mx-auto p-4 sm:px-6 lg:px-8 py-8">
        <Outlet />
      </main>

      <footer className="bg-white border-t border-slate-200 mt-auto">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-center">
          <p className="text-sm text-slate-500">
            &copy; {new Date().getFullYear()} CivicResolve Platform. Prototype Application.
          </p>
        </div>
      </footer>
    </div>
  );
}
