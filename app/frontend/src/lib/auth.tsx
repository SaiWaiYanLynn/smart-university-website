import { useQueryClient } from '@tanstack/react-query'
import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from 'react'
import { api, SIGNED_OUT, tokenStore } from './api'
import type { User } from './types'

interface AuthState {
  user: User | null
  loading: boolean
  signIn: (username: string, password: string) => Promise<User>
  signOut: () => Promise<void>
}

const AuthContext = createContext<AuthState | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(Boolean(tokenStore.get()))

  const qc = useQueryClient()

  useEffect(() => {
    const out = () => { qc.clear(); setUser(null) }
    window.addEventListener(SIGNED_OUT, out)
    return () => window.removeEventListener(SIGNED_OUT, out)
  }, [qc])

  useEffect(() => {
    if (!tokenStore.get()) return
    api<User>('/me')
      .then(setUser)
      .catch(() => tokenStore.clear())
      .finally(() => setLoading(false))
  }, [])

  const signIn = useCallback(async (username: string, password: string) => {
    const res = await api<{ token: string; user: User }>('/login', { method: 'POST', body: { username, password } })
    qc.clear() // never show the data of the account before
    tokenStore.set(res.token)
    setUser(res.user)
    return res.user
  }, [qc])

  const signOut = useCallback(async () => {
    await api('/logout', { method: 'POST' }).catch(() => undefined)
    tokenStore.clear()
    qc.clear()
    setUser(null)
  }, [qc])

  const value = useMemo(() => ({ user, loading, signIn, signOut }), [user, loading, signIn, signOut])
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth(): AuthState {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider')
  return ctx
}
