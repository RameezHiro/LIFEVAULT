import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import { api, setAuthToken } from '../api/client'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  const refresh = useCallback(async () => {
    const t = localStorage.getItem('lifevault_token')
    if (!t) {
      setUser(null)
      setLoading(false)
      return
    }
    setAuthToken(t)
    try {
      const { data } = await api.get('/api/me')
      setUser(data)
    } catch {
      setAuthToken(null)
      setUser(null)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    refresh()
  }, [refresh])

  const login = useCallback(
    async (email, password) => {
      const { data } = await api.post('/api/login', { email, password })
      setAuthToken(data.access_token)
      await refresh()
    },
    [refresh],
  )

  const register = useCallback(
    async (payload) => {
      const { data } = await api.post('/api/register', payload)
      setAuthToken(data.access_token)
      await refresh()
    },
    [refresh],
  )

  const logout = useCallback(() => {
    setAuthToken(null)
    setUser(null)
  }, [])

  const value = useMemo(
    () => ({ user, loading, login, register, logout, refresh }),
    [user, loading, login, register, logout, refresh],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth outside provider')
  return ctx
}
