import { Link } from 'react-router-dom';

export default function Landing() {
  return (
    <div className="flex flex-col items-center justify-center min-h-[70vh]">
      <div className="text-center max-w-3xl">
        <h1 className="text-5xl font-extrabold text-slate-900 tracking-tight sm:text-6xl mb-6">
          REPORT. <span className="text-blue-600">TRACK.</span> RESOLVE.
        </h1>
        <p className="mt-4 text-xl text-slate-600 leading-relaxed mb-10">
          An intelligent civic grievance management platform. 
          Bridge the gap between citizens and authorities to build a better community, faster.
        </p>
        
        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          <Link 
            to="/report" 
            className="inline-flex items-center justify-center px-8 py-3.5 text-base font-semibold text-white bg-blue-600 rounded-lg shadow-sm hover:bg-blue-700 hover:shadow-md focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-600 transition-all duration-200"
          >
            Report an Issue
          </Link>
          <Link 
            to="/help" 
            className="inline-flex items-center justify-center px-8 py-3.5 text-base font-semibold text-blue-700 bg-blue-50 border border-blue-200 rounded-lg shadow-sm hover:bg-blue-100 hover:text-blue-900 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-600 transition-all duration-200"
          >
            📚 Get Help & Rules
          </Link>
          <Link 
            to="/track" 
            className="inline-flex items-center justify-center px-8 py-3.5 text-base font-semibold text-slate-700 bg-white border border-slate-300 rounded-lg shadow-sm hover:bg-slate-50 hover:text-blue-600 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-600 transition-all duration-200"
          >
            Track Complaint
          </Link>
        </div>
        <p className="mt-4 text-sm text-slate-500">
          No registration required to report or track issues.
        </p>

        <div className="flex flex-wrap gap-4 justify-center mt-6 items-center">
          <Link 
            to="/citizen/register" 
            className="text-sm font-semibold text-emerald-700 hover:text-emerald-800 transition-colors"
          >
            Citizen Sign Up
          </Link>
          <span className="hidden sm:inline text-slate-300">|</span>
          <Link 
            to="/citizen/login" 
            className="text-sm font-medium text-slate-600 hover:text-blue-600 transition-colors"
          >
            Citizen Login
          </Link>
          <span className="hidden sm:inline text-slate-300">|</span>
          <Link 
            to="/officer/login" 
            className="text-sm font-medium text-slate-600 hover:text-amber-700 transition-colors"
          >
            Officer Login
          </Link>
          <span className="hidden sm:inline text-slate-300">|</span>
          <Link 
            to="/admin/login" 
            className="text-sm font-medium text-slate-600 hover:text-slate-900 transition-colors"
          >
            Admin Login
          </Link>
        </div>
      </div>
      
      <div className="mt-16 grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4 w-full">
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
          <div className="w-12 h-12 bg-blue-100 text-blue-600 rounded-lg flex items-center justify-center mb-4 text-xl">📝</div>
          <h3 className="text-lg font-semibold text-slate-900 mb-2">Easy Reporting</h3>
          <p className="text-slate-600 text-sm">Submit issues quickly with location tracking and smart AI categorization.</p>
        </div>
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
          <div className="w-12 h-12 bg-indigo-100 text-indigo-600 rounded-lg flex items-center justify-center mb-4 text-xl">📚</div>
          <h3 className="text-lg font-semibold text-slate-900 mb-2">Official Rules & Help</h3>
          <p className="text-slate-600 text-sm">Review government acts, circulars, and policies before or during filing.</p>
        </div>
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
          <div className="w-12 h-12 bg-green-100 text-green-600 rounded-lg flex items-center justify-center mb-4 text-xl">🔍</div>
          <h3 className="text-lg font-semibold text-slate-900 mb-2">Real-time Tracking</h3>
          <p className="text-slate-600 text-sm">Monitor the progress of your complaints with transparent status updates.</p>
        </div>
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
          <div className="w-12 h-12 bg-orange-100 text-orange-600 rounded-lg flex items-center justify-center mb-4 text-xl">⚡</div>
          <h3 className="text-lg font-semibold text-slate-900 mb-2">Swift Resolution</h3>
          <p className="text-slate-600 text-sm">Authorities receive prioritized alerts to resolve critical community issues faster.</p>
        </div>
      </div>
    </div>
  );
}
