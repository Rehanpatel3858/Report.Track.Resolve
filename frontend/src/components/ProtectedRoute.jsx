import { Navigate, Outlet } from 'react-router-dom';

const ProtectedRoute = ({ role }) => {
  const token = localStorage.getItem('token');
  const userRole = localStorage.getItem('role');

  if (!token) {
    return <Navigate to={role === 'ADMIN' ? '/admin/login' : '/citizen/login'} replace />;
  }

  if (role && userRole !== role) {
    // If trying to access admin without admin role, go to citizen dashboard
    // If trying to access citizen without citizen role, go to admin dashboard
    return <Navigate to={userRole === 'ADMIN' ? '/admin' : '/citizen'} replace />;
  }

  return <Outlet />;
};

export default ProtectedRoute;
