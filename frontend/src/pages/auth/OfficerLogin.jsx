import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { API_BASE_URL } from '../../api/config';
import BackButton from '../../components/BackButton';
import PasswordInput from '../../components/PasswordInput';
import { setAuthSession, getAuthToken, getAuthRole, isTokenExpired, getDashboardRouteForRole } from '../../utils/auth';

export default function OfficerLogin() {
  const [identifier, setIdentifier] = useState('');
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
      const response = await fetch(`${API_BASE_URL}/api/auth/officer/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          identifier: identifier.trim(),
          password,
        }),
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'Officer authentication failed');
      }

      setAuthSession(data.access_token, data.role || 'officer', data.user);
      navigate('/officer/dashboard', { replace: true });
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
          <div className="w-12 h-12 bg-amber-100 text-amber-800 rounded-2xl flex items-center justify-center mx-auto mb-3 text-2xl shadow-xs">
            👮
          </div>
          <h2 className="text-2xl font-bold text-slate-900">Department Officer Login</h2>
          <p className="text-sm text-slate-500 mt-1">
            Sign in with your assigned Officer ID or official email to manage department grievances.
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
              Officer ID or Email
            </label>
            <input
              type="text"
              className="w-full px-4 py-2.5 border border-slate-300 rounded-lg focus:ring-2 focus:ring-amber-600 focus:border-amber-600 outline-none text-sm"
              value={identifier}
              onChange={(e) => setIdentifier(e.target.value)}
              placeholder="e.g. O1 or rahul@example.com"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Password</label>
            <PasswordInput
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter your officer password"
              focusRingClass="focus:ring-amber-600 focus:border-amber-600"
              autoComplete="current-password"
              required
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full py-2.5 px-4 bg-amber-600 text-white rounded-lg font-semibold hover:bg-amber-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-amber-600 disabled:opacity-50 transition-colors"
          >
            {loading ? 'Signing in...' : 'Log In to Officer Portal'}
          </button>
        </form>

        <div className="mt-6 p-3.5 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-600 leading-relaxed">
          <span className="font-semibold text-slate-800 block mb-0.5">Authorized Personnel Only</span>
          Officer accounts are provisioned department-wise by the Municipal Administrator. Public registration is disabled.
        </div>
      </div>
    </div>
  );
}
