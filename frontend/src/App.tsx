// Tamas Lippenyi
// 2026-05-17
// lippi@lippi.hu
//
// Root application component.
// Defines client-side routing and wraps pages in the shared layout.

import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import Layout from '@/components/Layout'
import LoginPage from '@/pages/LoginPage'
import DashboardPage from '@/pages/DashboardPage'
import LibrariesPage from '@/pages/LibrariesPage'
import CandidatesPage from '@/pages/CandidatesPage'
import RunHistoryPage from '@/pages/RunHistoryPage'
import SettingsPage from '@/pages/SettingsPage'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route element={<Layout />}>
          <Route index element={<Navigate to="/dashboard" replace />} />
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/libraries" element={<LibrariesPage />} />
          <Route path="/candidates" element={<CandidatesPage />} />
          <Route path="/runs" element={<RunHistoryPage />} />
          <Route path="/settings" element={<SettingsPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
