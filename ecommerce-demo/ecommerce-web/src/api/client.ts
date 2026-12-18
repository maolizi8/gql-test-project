import type {
  AuthResponse,
  Cart,
  Order,
  PaymentResult,
  Product,
  ProductPage,
  User,
} from './types'

const TOKEN_KEY = 'ecommerce_token'
export const AUTH_EXPIRED_EVENT = 'auth:expired'

export class ApiError extends Error {
  status: number

  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY)
}

export function setToken(token: string | null): void {
  if (token) {
    localStorage.setItem(TOKEN_KEY, token)
  } else {
    localStorage.removeItem(TOKEN_KEY)
  }
}

function detailToMessage(detail: unknown): string {
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    return detail
      .map((item) => {
        if (item && typeof item === 'object' && 'msg' in item) {
          return String((item as { msg: unknown }).msg)
        }
        return String(item)
      })
      .join('；')
  }
  return '请求失败，请稍后重试'
}

async function request<T>(
  path: string,
  options: { method?: string; body?: unknown; auth?: boolean } = {},
): Promise<T> {
  const { method = 'GET', body, auth = true } = options
  const headers: Record<string, string> = {}
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  if (auth) {
    const token = getToken()
    if (token) headers.Authorization = `Bearer ${token}`
  }

  let response: Response
  try {
    response = await fetch(`/api${path}`, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
    })
  } catch {
    throw new ApiError(0, '无法连接服务端，请确认后端已启动')
  }

  const data = await response.json().catch(() => null)
  if (!response.ok) {
    if (response.status === 401 && auth) {
      setToken(null)
      window.dispatchEvent(new Event(AUTH_EXPIRED_EVENT))
    }
    throw new ApiError(response.status, detailToMessage(data?.detail))
  }
  return data as T
}

export const api = {
  register: (payload: { username: string; email: string; password: string }) =>
    request<AuthResponse>('/auth/register', {
      method: 'POST',
      body: payload,
      auth: false,
    }),

  login: (payload: { email: string; password: string }) =>
    request<AuthResponse>('/auth/login', { method: 'POST', body: payload, auth: false }),

  me: () => request<User>('/auth/me'),

  listProducts: (params: { keyword?: string; page?: number; pageSize?: number }) => {
    const query = new URLSearchParams()
    if (params.keyword) query.set('keyword', params.keyword)
    query.set('page', String(params.page ?? 1))
    query.set('page_size', String(params.pageSize ?? 8))
    return request<ProductPage>(`/products?${query.toString()}`, { auth: false })
  },

  getProduct: (id: number) => request<Product>(`/products/${id}`, { auth: false }),

  getCart: () => request<Cart>('/cart'),

  addToCart: (productId: number, quantity: number) =>
    request<Cart>('/cart', { method: 'POST', body: { product_id: productId, quantity } }),

  updateCartItem: (itemId: number, quantity: number) =>
    request<Cart>(`/cart/${itemId}`, { method: 'PATCH', body: { quantity } }),

  removeCartItem: (itemId: number) =>
    request<Cart>(`/cart/${itemId}`, { method: 'DELETE' }),

  clearCart: () => request<Cart>('/cart', { method: 'DELETE' }),

  createOrder: () => request<Order>('/orders', { method: 'POST' }),

  listOrders: () => request<Order[]>('/orders'),

  getOrder: (id: number) => request<Order>(`/orders/${id}`),

  mockPayment: (orderId: number) =>
    request<PaymentResult>('/payments/mock', {
      method: 'POST',
      body: { order_id: orderId },
    }),
}

export function formatPrice(cents: number): string {
  return `¥${(cents / 100).toFixed(2)}`
}
