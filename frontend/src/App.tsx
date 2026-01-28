import { BrowserRouter, Routes, Route, NavLink } from 'react-router-dom';
import { Calendar, Settings, BarChart3 } from 'lucide-react';
import ParametersPage from './pages/ParametersPage';
import TimetablePage from './pages/TimetablePage';
import DataPage from './pages/DataPage';

function Navigation() {
  const linkClass = ({ isActive }: { isActive: boolean }) =>
    `flex items-center gap-2 px-4 py-2 rounded-md transition-colors ${
      isActive
        ? 'bg-primary-600 text-white'
        : 'text-gray-700 hover:bg-gray-100'
    }`;

  return (
    <nav className="bg-white shadow-sm border-b">
      <div className="max-w-7xl mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          <div className="flex items-center gap-2">
            <Calendar className="w-8 h-8 text-primary-600" />
            <span className="text-xl font-bold text-gray-900">ShavtsApp</span>
          </div>
          <div className="flex items-center gap-2">
            <NavLink to="/" className={linkClass}>
              <Settings className="w-4 h-4" />
              Parameters
            </NavLink>
            <NavLink to="/timetable" className={linkClass}>
              <Calendar className="w-4 h-4" />
              Timetable
            </NavLink>
            <NavLink to="/data" className={linkClass}>
              <BarChart3 className="w-4 h-4" />
              Data
            </NavLink>
          </div>
        </div>
      </div>
    </nav>
  );
}

function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-gray-50">
        <Navigation />
        <main className="max-w-7xl mx-auto px-4 py-6">
          <Routes>
            <Route path="/" element={<ParametersPage />} />
            <Route path="/timetable" element={<TimetablePage />} />
            <Route path="/data" element={<DataPage />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}

export default App;
