import { Auth } from './session'
import { useEffect, useState } from 'react'
import api from '../services/api'

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)
  useEffect(() => {
    let active = true
    api.get('/profile').then(({ data }) => {
      if (active) setUser(data)
    }).catch(() => {
      if (active) setUser(null)
    }).finally(() => {
      if (active) setLoading(false)
    })
    return () => { active = false }
  }, [])
  return <Auth.Provider value={{ user, setUser, loading }}>{children}</Auth.Provider>
}
