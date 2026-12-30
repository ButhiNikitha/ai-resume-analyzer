import { NavLink, Navigate, Outlet } from 'react-router-dom'
import { useAuth } from '../context/session'
import { Busy, Form } from '../components/common/Async'
import api from '../services/api'

export default function Workspace() {
  const { user, setUser, loading } = useAuth()
  if (loading) return <Busy />
  if (!user) return <Navigate to="/login" replace />
  return <div className="workspace">
    <nav aria-label="Workspace">
      {['Dashboard','Upload','History','Profile'].map(label =>
        <NavLink key={label} to={'/' + label.toLowerCase()}>{label}</NavLink>)}
      <Form action="Log out" save={async () => {
        await api.post('/logout')
        setUser(null)
      }} />
    </nav>
    <section className="panel"><Outlet /></section>
  </div>
}
