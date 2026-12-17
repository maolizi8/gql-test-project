import { createContext, useContext, useEffect, useState } from 'react'
import type { ReactNode } from 'react'

interface AuthState {
  isLoggedIn: boolean
  nickname: string
  login: (token: string, nickname: string) => void
  logout: () => void
}

const AuthContext = createContext<AuthState>({
  isLoggedIn: false,
  nickname: '',
  login: () => {},
  logout: () => {},
})

export function AuthProvider({ children }: { children: ReactNode }) {
  const [isLoggedIn, setIsLoggedIn] = useState(false)
  const [nickname, setNickname] = useState('')

  useEffect(() => {
    const token = localStorage.getItem('token')
    const nick = localStorage.getItem('nickname') || ''
    if (token) {
      setIsLoggedIn(true)
      setNickname(nick)
    }
  }, [])

  const login = (token: string, nick: string) => {
    localStorage.setItem('token', token)
    localStorage.setItem('nickname', nick)
    setIsLoggedIn(true)
    setNickname(nick)
  }

  const logout = () => {
    localStorage.removeItem('token')
    localStorage.removeItem('nickname')
    setIsLoggedIn(false)
    setNickname('')
  }

  return (
    <AuthContext.Provider value={{ isLoggedIn, nickname, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
