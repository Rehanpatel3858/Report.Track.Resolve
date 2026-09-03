import { Link, Outlet, useLocation } from 'react-router-dom';

export default function MainLayout() {
  const location = useLocation();

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <header className="bg-white border-b border-slate-200 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Link to="/" className="text-xl font-bold text-blue-900 tracking-tight">
              Civic<span className="text-blue-600">Resolve</span>
            </Link>
          </div>
          <nav className="flex gap-6 items-center">
            <Link to="/submit" className="text-sm font-medium text-slate-600 hover:text-blue-600 transition-colors">
              Report Issue
            </Link>
            <Link to="/citizen" className="text-sm font-medium text-slate-600 hover:text-blue-600 transition-colors">
              Citizen Portal
            </Link>
            <Link to="/admin" className="text-sm font-medium text-slate-600 hover:text-blue-600 transition-colors">
              Admin Portal
            </Link>
            {localStorage.getItem('token') && (
              <button 
                onClick={() => {
                  localStorage.removeItem('token');
                  localStorage.removeItem('role');
                  window.location.href = '/';
                }}
                className="text-sm font-medium text-red-600 hover:text-red-800 transition-colors ml-4"
              >
                Logout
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
