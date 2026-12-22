import { BrowserRouter, Navigate, Route, Routes, useLocation } from 'react-router-dom'
import AppShell from './components/AppShell'
import { getProtectedRouteNotice, isAuthenticated } from './auth'
import LandingPage from './pages/LandingPage'
import AuthPage from './pages/AuthPage'
import DashboardPage from './pages/DashboardPage'
import ScannerPage from './pages/ScannerPage'
import QrScannerPage from './pages/QrScannerPage'
import ScanHistoryPage from './pages/ScanHistoryPage'
import ScanDetailPage from './pages/ScanDetailPage'
import ReportsPage from './pages/ReportsPage'
import SettingsPage from './pages/SettingsPage'

function ProtectedRoute({ children }) {
  const location = useLocation()
  if (isAuthenticated()) return children

  return (
    <Navigate
      to="/login"
      replace
      state={{ notice: getProtectedRouteNotice(location.pathname) }}
    />
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/login" element={<AuthPage mode="login" />} />
        <Route path="/register" element={<AuthPage mode="register" />} />
        <Route
          element={
            <ProtectedRoute>
              <AppShell />
            </ProtectedRoute>
          }
        >
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/scan" element={<ScannerPage />} />
          <Route path="/scan/:id" element={<ScanDetailPage />} />
          <Route path="/history" element={<ScanHistoryPage />} />
          <Route path="/qr" element={<QrScannerPage />} />
          <Route path="/reports" element={<ReportsPage />} />
          <Route path="/settings" element={<SettingsPage />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  )
}
