import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import AppShell from './components/AppShell';
import AuthPage from './pages/AuthPage';
import Dashboard from './pages/Dashboard';
import LogActivity from './pages/LogActivity';
import Predict from './pages/Predict';
import Simulate from './pages/Simulate';
import Advisor from './pages/Advisor';
import Interview from './pages/Interview';

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<AuthPage />} />
          <Route element={<AppShell />}>
            <Route path="/dashboard"  element={<Dashboard />} />
            <Route path="/log"        element={<LogActivity />} />
            <Route path="/predict"    element={<Predict />} />
            <Route path="/simulate"   element={<Simulate />} />
            <Route path="/advisor"    element={<Advisor />} />
            <Route path="/interview"  element={<Interview />} />
          </Route>
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
