import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import MainLayout from './layouts/MainLayout';
import Landing from './pages/Landing';
import GuestReport from './pages/GuestReport';
import Track from './pages/Track';
import HelpCenter from './pages/HelpCenter';
import DepartmentHelp from './pages/DepartmentHelp';
import CitizenDashboard from './pages/CitizenDashboard';
import AdminDashboard from './pages/AdminDashboard';
import AdminReview from './pages/AdminReview';
import AdminLogin from './pages/auth/AdminLogin';
import CitizenLogin from './pages/auth/CitizenLogin';
import CitizenRegister from './pages/auth/CitizenRegister';
import OfficerLogin from './pages/auth/OfficerLogin';
import OfficerDashboard from './pages/OfficerDashboard';
import ProtectedRoute from './components/ProtectedRoute';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<MainLayout />}>
          {/* Public Routes */}
          <Route path="/" element={<Landing />} />
          <Route path="/report" element={<GuestReport />} />
          <Route path="/track" element={<Track />} />
          <Route path="/track/:id" element={<Track />} />
          <Route path="/help" element={<HelpCenter />} />
          <Route path="/help/:departmentId" element={<DepartmentHelp />} />
          <Route path="/rules" element={<HelpCenter />} />
          
          {/* Auth Routes */}
          <Route path="/login" element={<CitizenLogin />} />
          <Route path="/admin/login" element={<AdminLogin />} />
          <Route path="/citizen/login" element={<CitizenLogin />} />
          <Route path="/citizen/register" element={<CitizenRegister />} />
          <Route path="/officer/login" element={<OfficerLogin />} />

          {/* Protected Citizen Routes */}
          <Route element={<ProtectedRoute role="CITIZEN" />}>
            <Route path="/citizen" element={<CitizenDashboard />} />
            {/* Submit route for citizen */}
            <Route path="/submit" element={<GuestReport isCitizen={true} />} />
          </Route>

          {/* Protected Admin Routes */}
          <Route element={<ProtectedRoute role="ADMIN" />}>
            <Route path="/admin" element={<AdminDashboard />} />
            <Route path="/admin/complaints/:id/review" element={<AdminReview />} />
          </Route>

          {/* Protected Officer Routes */}
          <Route element={<ProtectedRoute role="OFFICER" />}>
            <Route path="/officer" element={<Navigate to="/officer/dashboard" replace />} />
            <Route path="/officer/dashboard" element={<OfficerDashboard />} />
          </Route>
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
