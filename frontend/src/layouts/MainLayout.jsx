import { Link, Outlet, useNavigate } from 'react-router-dom';
import {
  getAuthToken,
  getAuthRole,
  getAuthUser,
  isTokenExpired,
  clearAuthSession,
  getLoginRouteForRole,
} from '../utils/auth';

export default function MainLayout() {
  const navigate = useNavigate();
  const token = getAuthToken();
  const role = getAuthRole();
  const user = getAuthUser();
  const isAuthenticated = Boolean(token && !isTokenExpired(token) && role);

  const handleLogout = () => {
    const loginPath = getLoginRouteForRole(role);
    clearAuthSession();
    navigate(loginPath, { replace: true });
  };

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      <header className="bg-white border-b border-slate-200 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-2">
          <div className="flex items-center gap-2 shrink-0">
            <Link to="/" className="text-xl font-bold text-blue-900 tracking-tight flex items-center gap-1.5">
              <span>Civic</span><span className="text-blue-600">Resolve</span>
            </Link>
          </div>
          <nav className="flex gap-3 sm:gap-5 items-center flex-wrap justify-end">
            {/* Unauthenticated (Public Landing / Auth pages) */}
            {!isAuthenticated && (
              <>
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
                <Link to="/citizen/login" className="text-sm font-medium text-slate-600 hover:text-blue-600 transition-colors">
                  Citizen Portal
                </Link>
                <Link to="/officer/login" className="text-sm font-medium text-amber-700 hover:text-amber-900 transition-colors">
                  Officer Portal
                </Link>
                <Link
                  to="/admin/login"
                  className="text-sm font-semibold text-slate-900 hover:text-blue-600 transition-colors bg-slate-100 hover:bg-blue-50 px-3 py-1.5 rounded-lg border border-slate-200"
                >
                  Admin Portal
                </Link>
              </>
            )}

            {/* Logged in as Citizen */}
            {isAuthenticated && role === 'citizen' && (
              <>
                <Link to="/submit" className="text-sm font-medium text-slate-600 hover:text-blue-600 transition-colors">
                  Report Issue
                </Link>
                <Link
                  to="/help"
                  className="text-sm font-semibold text-blue-700 hover:text-blue-800 bg-blue-50 hover:bg-blue-100 px-3 py-1.5 rounded-lg border border-blue-200 transition-all flex items-center gap-1.5 shadow-sm"
                  title="Official Municipal Rules, Regulations & Policies"
                >
                  <span>📚</span> Get Help
                </Link>
                <Link
                  to="/citizen"
                  className="text-sm font-semibold text-blue-700 hover:text-blue-900 transition-colors"
                >
                  Citizen Dashboard
                </Link>
              </>
            )}

            {/* Logged in as Officer */}
            {isAuthenticated && role === 'officer' && (
              <Link
                to="/officer/dashboard"
                className="text-sm font-semibold text-amber-800 hover:text-amber-950 bg-amber-50 hover:bg-amber-100 px-3 py-1.5 rounded-lg border border-amber-200 transition-colors"
              >
                Officer Dashboard
              </Link>
            )}

            {/* Logged in as Admin */}
            {isAuthenticated && role === 'admin' && (
              <Link
                to="/admin"
                className="text-sm font-semibold text-slate-900 hover:text-blue-700 bg-slate-100 hover:bg-blue-50 px-3 py-1.5 rounded-lg border border-slate-200 transition-colors"
              >
                Admin Dashboard
              </Link>
            )}

            {/* User Badge & Single Logout Button */}
            {isAuthenticated && (
              <div className="flex items-center gap-2 ml-1 pl-2 border-l border-slate-200">
                <span className="hidden md:inline-block text-xs font-semibold text-slate-600 bg-slate-100 px-2.5 py-1 rounded-md">
                  {user?.name || role.toUpperCase()} ({role})
                </span>
                <button
                  type="button"
                  onClick={handleLogout}
                  className="text-xs font-semibold text-white bg-red-600 hover:bg-red-700 px-3 py-1.5 rounded-lg transition-colors shadow-xs"
                >
                  Logout
                </button>
              </div>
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
            &copy; {new Date().getFullYear()} CivicResolve Platform.
          </p>
        </div>
      </footer>
    </div>
  );
}
