import { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';

export default function AdminLogin() {
  const navigate = useNavigate();

  useEffect(() => {
    // Admin login password requirement removed for prototype.
    // Automatically grant admin session and redirect to Admin Dashboard.
    localStorage.setItem('token', 'admin-token');
    localStorage.setItem('role', 'ADMIN');
    navigate('/admin', { replace: true });
  }, [navigate]);

  return (
    <div className="flex items-center justify-center min-h-[60vh]">
      <div className="p-8 text-center text-slate-500 animate-pulse font-medium">
        Opening Admin Portal...
      </div>
    </div>
  );
}
