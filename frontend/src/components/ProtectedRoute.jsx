import { Navigate, Outlet } from 'react-router-dom';

const ProtectedRoute = ({ role }) => {
  let token = localStorage.getItem('token');
  let userRole = localStorage.getItem('role');

  if (role === 'ADMIN') {
    // Admin login password requirement removed for prototype: auto-set admin token & role
    if (!token || userRole !== 'ADMIN') {
      localStorage.setItem('token', 'admin-token');
      localStorage.setItem('role', 'ADMIN');
      token = 'admin-token';
      userRole = 'ADMIN';
    }
  }

  if (!token) {
    return <Navigate to={role === 'OFFICER' ? '/officer/login' : '/citizen/login'} replace />;
  }

  if (role && userRole !== role) {
    return <Navigate to={userRole === 'ADMIN' ? '/admin' : userRole === 'OFFICER' ? '/officer/dashboard' : '/citizen'} replace />;
  }

  return <Outlet />;
};

export default ProtectedRoute;
