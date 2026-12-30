import { lazy, Suspense, useLayoutEffect } from 'react'
import { AuthProvider } from './context/Auth'
import { Boundary, Busy } from './components/common/Async'
import Workspace from './routes/Workspace'
import { Account, Profile } from './pages/Account'
import { Job, Upload } from './pages/Analyze'
import './styles/workspace.css'
import { BrowserRouter, Route, Routes, useLocation } from 'react-router-dom'
import Layout from './components/layout/Layout'
import Home from './pages/Home'
import NotFound from './pages/NotFound'

const Overview = lazy(() => import('./pages/Reports').then(m => ({ default: m.Overview })))
const Report = lazy(() => import('./pages/Reports').then(m => ({ default: m.Report })))

function ScrollToPage() {
  const { pathname, hash } = useLocation()
  useLayoutEffect(() => {
    if (!hash) window.scrollTo(0, 0)
    else document.getElementById(hash.slice(1))?.scrollIntoView()
  }, [pathname, hash])
  return null
}

export default function App() {
  return (
    <BrowserRouter>
      <ScrollToPage />
      <Boundary><AuthProvider><Layout><Suspense fallback={<Busy />}>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/login" element={<Account key="login" />} />
          <Route path="/register" element={<Account key="register" register />} />
          <Route element={<Workspace />}>
            <Route path="/dashboard" element={<Overview />} />
            <Route path="/upload" element={<Upload />} />
            <Route path="/job/:id" element={<Job />} />
            <Route path="/results/:id" element={<Report />} />
            <Route path="/recommendations/:id" element={<Report advice />} />
            <Route path="/history" element={<Overview history />} />
            <Route path="/profile" element={<Profile />} />
          </Route>
          <Route path="*" element={<NotFound />} />
        </Routes>
      </Suspense></Layout></AuthProvider></Boundary>
    </BrowserRouter>
  )
}
