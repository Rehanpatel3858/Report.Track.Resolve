import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { API_BASE_URL } from '../../api/config';
import BackButton from '../../components/BackButton';
import PasswordInput from '../../components/PasswordInput';
import { setAuthSession, getAuthToken, getAuthRole, isTokenExpired, getDashboardRouteForRole } from '../../utils/auth';

export default function AdminLogin() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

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
    setLoading(true);
    try {
      const response = await fetch(`${API_BASE_URL}/api/auth/admin/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          username: username.trim(),
          password,
        }),
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'Admin authentication failed');
      }

      setAuthSession(data.access_token, data.role || 'admin', data.user);
      navigate('/admin', { replace: true });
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
          <div className="w-12 h-12 bg-slate-900 text-white rounded-2xl flex items-center justify-center mx-auto mb-3 text-2xl shadow-xs">
            🛡️
          </div>
          <h2 className="text-2xl font-bold text-slate-900">Administrator Login</h2>
          <p className="text-sm text-slate-500 mt-1">
            Restricted municipal control center for grievance verification, routing, and Help Centre management.
          </p>
        </div>

        {error && (
          <div className="mb-4 p-3 bg-red-50 border border-red-200 text-red-700 rounded-lg text-sm font-medium">
            {error}
          </div>
        )}

        <form onSubmit={handleLogin} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              Admin Username or Email
            </label>
            <input
              type="text"
              className="w-full px-4 py-2.5 border border-slate-300 rounded-lg focus:ring-2 focus:ring-slate-900 focus:border-slate-900 outline-none text-sm"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="e.g. Ennter admin mail"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Password</label>
            <PasswordInput
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter password"
              focusRingClass="focus:ring-slate-900 focus:border-slate-900"
              autoComplete="current-password"
              required
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full py-2.5 px-4 bg-slate-900 text-white rounded-lg font-semibold hover:bg-slate-800 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-slate-900 disabled:opacity-50 transition-colors"
          >
            {loading ? 'Verifying Credentials...' : 'Log In to Admin Portal'}
          </button>
        </form>

        <div className="mt-6 p-3.5 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-600 leading-relaxed">
          <span className="font-semibold text-slate-800 block mb-0.5">Restricted Access</span>
          Administrative credentials are centrally managed. Public signup is not available for Admin accounts.
        </div>
      </div>
    </div>
  );
}
