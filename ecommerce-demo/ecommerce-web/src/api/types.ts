export interface User {
  id: number
  username: string
  email: string
  created_at: string
}

export interface AuthResponse {
  access_token: string
  token_type: string
  user: User
}

export interface Product {
  id: number
  name: string
  description: string
  price_cents: number
  image_url: string
  category: string
  stock: number
}

export interface ProductPage {
  items: Product[]
  total: number
  page: number
  page_size: number
}

export interface CartItem {
  id: number
  quantity: number
  product: Product
  subtotal_cents: number
}

export interface Cart {
  items: CartItem[]
  total_quantity: number
  total_cents: number
}

export interface OrderItem {
  id: number
  product_id: number
  product_name: string
  image_url: string
  unit_price_cents: number
  quantity: number
  subtotal_cents: number
}

export interface Order {
  id: number
  order_no: string
  total_cents: number
  status: string
  created_at: string
  paid_at: string | null
  items: OrderItem[]
}

export interface PaymentResult {
  payment_id: number
  order_id: number
  order_no: string
  status: 'success' | 'failure'
  transaction_no: string
  message: string
  order_status: string
}
