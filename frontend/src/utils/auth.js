// Centralized authentication session helpers for CivicResolve

export function getAuthToken() {
  return localStorage.getItem('token');
}

export function getAuthRole() {
  const role = localStorage.getItem('role');
  return role ? role.toLowerCase() : null;
}

export function getAuthUser() {
  try {
    const raw = localStorage.getItem('user');
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export function setAuthSession(token, role, user = null) {
  localStorage.setItem('token', token);
  localStorage.setItem('role', (role || '').toLowerCase());
  if (user) {
    localStorage.setItem('user', JSON.stringify(user));
  } else {
    localStorage.removeItem('user');
  }
  // Clean up any legacy prototype tokens
  localStorage.removeItem('officer_token');
}

export function clearAuthSession() {
  localStorage.removeItem('token');
  localStorage.removeItem('role');
  localStorage.removeItem('user');
  localStorage.removeItem('officer_token');
}

export function isTokenExpired(token) {
  if (!token || typeof token !== 'string') return true;
  const parts = token.split('.');
  if (parts.length !== 3) return true;
  try {
    const base64 = parts[1].replace(/-/g, '+').replace(/_/g, '/');
    const jsonPayload = decodeURIComponent(
      atob(base64)
        .split('')
        .map((c) => '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2))
        .join('')
    );
    const payload = JSON.parse(jsonPayload);
    if (!payload.exp) return false;
    return Date.now() >= payload.exp * 1000;
  } catch {
    return true;
  }
}

export function getLoginRouteForRole(role) {
  const r = (role || '').toLowerCase();
  if (r === 'admin') return '/admin/login';
  if (r === 'officer') return '/officer/login';
  return '/citizen/login';
}

export function getDashboardRouteForRole(role) {
  const r = (role || '').toLowerCase();
  if (r === 'admin') return '/admin';
  if (r === 'officer') return '/officer/dashboard';
  if (r === 'citizen') return '/citizen';
  return '/';
}
