import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import type { ReactNode } from 'react'
import { api } from '../api/client'
import type { Cart } from '../api/types'
import { useAuth } from '../auth/AuthContext'

interface CartContextValue {
  count: number
  refresh: () => Promise<void>
  applyCart: (cart: Cart) => void
  clear: () => void
}

const CartContext = createContext<CartContextValue | null>(null)

export function CartProvider({ children }: { children: ReactNode }) {
  const { user } = useAuth()
  const [count, setCount] = useState(0)

  const refresh = useCallback(async () => {
    if (!user) {
      setCount(0)
      return
    }
    try {
      const cart = await api.getCart()
      setCount(cart.total_quantity)
    } catch {
      setCount(0)
    }
  }, [user])

  useEffect(() => {
    void refresh()
  }, [refresh])

  const applyCart = useCallback((cart: Cart) => setCount(cart.total_quantity), [])
  const clear = useCallback(() => setCount(0), [])

  const value = useMemo(
    () => ({ count, refresh, applyCart, clear }),
    [count, refresh, applyCart, clear],
  )

  return <CartContext.Provider value={value}>{children}</CartContext.Provider>
}

export function useCart(): CartContextValue {
  const context = useContext(CartContext)
  if (!context) throw new Error('useCart 必须在 CartProvider 内使用')
  return context
}
