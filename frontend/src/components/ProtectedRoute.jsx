import { Navigate, Outlet } from 'react-router-dom';
import {
  getAuthToken,
  getAuthRole,
  clearAuthSession,
  isTokenExpired,
  getLoginRouteForRole,
  getDashboardRouteForRole,
} from '../utils/auth';

const ProtectedRoute = ({ role }) => {
  const token = getAuthToken();
  const userRole = getAuthRole();
  const requiredRole = (role || '').toLowerCase();

  if (!token || isTokenExpired(token)) {
    clearAuthSession();
    return <Navigate to={getLoginRouteForRole(requiredRole)} replace />;
  }

  if (requiredRole && userRole !== requiredRole) {
    return <Navigate to={getDashboardRouteForRole(userRole)} replace />;
  }

  return <Outlet />;
};

export default ProtectedRoute;
