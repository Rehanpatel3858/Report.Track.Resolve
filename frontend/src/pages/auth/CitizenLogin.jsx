import { useState, useEffect } from 'react';
import { useNavigate, useLocation, Link } from 'react-router-dom';
import { API_BASE_URL } from '../../api/config';
import BackButton from '../../components/BackButton';
import PasswordInput from '../../components/PasswordInput';
import { setAuthSession, getAuthToken, getAuthRole, isTokenExpired, getDashboardRouteForRole } from '../../utils/auth';

export default function CitizenLogin() {
  const location = useLocation();
  const navigate = useNavigate();

  const [identifier, setIdentifier] = useState(location.state?.prefillIdentifier || '');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [successMessage, setSuccessMessage] = useState(location.state?.successMessage || '');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const token = getAuthToken();
    const role = getAuthRole();
    if (token && !isTokenExpired(token) && role) {
      navigate(getDashboardRouteForRole(role), { replace: true });
    }
  }, [navigate]);

  const handleLogin = async (e) => {
    e.preventDefault();
    setError('');
    setSuccessMessage('');
    setLoading(true);
    try {
      const response = await fetch(`${API_BASE_URL}/api/auth/citizen/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          identifier: identifier.trim(),
          password,
        }),
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'Login failed');
      }

      setAuthSession(data.access_token, data.role || 'citizen', data.user);
      navigate('/citizen', { replace: true });
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-md mx-auto py-6">
      <div className="mb-4">
        <BackButton fallbackTo="/" />
      </div>

      <div className="w-full bg-white p-8 rounded-2xl shadow-sm border border-slate-200">
        <div className="text-center mb-6">
          <div className="w-12 h-12 bg-blue-100 text-blue-700 rounded-2xl flex items-center justify-center mx-auto mb-3 text-2xl shadow-xs">
            👤
          </div>
          <h2 className="text-2xl font-bold text-slate-900">Citizen Log In</h2>
          <p className="text-sm text-slate-500 mt-1">
            Access your personal grievance submission and tracking dashboard.
          </p>
        </div>

        {/* Mode toggle tabs */}
        <div className="grid grid-cols-2 gap-1 p-1 bg-slate-100 rounded-xl mb-6">
          <span className="text-center py-2 text-sm font-bold bg-white text-blue-700 rounded-lg shadow-xs">
            Log In
          </span>
          <Link
            to="/citizen/register"
            className="text-center py-2 text-sm font-semibold text-slate-600 hover:text-slate-900 rounded-lg transition-colors"
          >
            Sign Up
          </Link>
        </div>

        {successMessage && (
          <div className="mb-4 p-3 bg-emerald-50 border border-emerald-200 text-emerald-800 rounded-lg text-sm font-medium">
            {successMessage}
          </div>
        )}

        {error && (
          <div className="mb-4 p-3 bg-red-50 border border-red-200 text-red-700 rounded-lg text-sm font-medium">
            {error}
          </div>
        )}

        <form onSubmit={handleLogin} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              Email or Phone Number
            </label>
            <input
              type="text"
              className="w-full px-4 py-2.5 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-600 focus:border-blue-600 outline-none text-sm"
              value={identifier}
              onChange={(e) => setIdentifier(e.target.value)}
              placeholder="citizen@example.com or phone number"
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Password</label>
            <PasswordInput
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter your password"
              autoComplete="current-password"
              required
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="w-full py-2.5 px-4 bg-blue-600 text-white rounded-lg font-semibold hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-600 disabled:opacity-50 transition-colors"
          >
            {loading ? 'Logging in...' : 'Log In'}
          </button>
        </form>

        <p className="mt-5 text-center text-sm text-slate-600">
          New to CivicResolve?{' '}
          <Link to="/citizen/register" className="text-blue-600 font-semibold hover:underline">
            Sign Up
          </Link>
        </p>
      </div>
    </div>
  );
}
