import { useCallback, useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Button, Card, Empty, InputNumber, Table, message } from 'antd'
import type { ColumnsType } from 'antd/es/table'
import client from '../api/client'
import { useAuth } from '../context/AuthContext'

interface CartItem {
  id: number
  product_id: number
  product_name: string
  price: number
  quantity: number
  subtotal: number
}

interface CartData {
  items: CartItem[]
  total_amount: number
}

export default function Cart() {
  const [cart, setCart] = useState<CartData>({ items: [], total_amount: 0 })
  const [loading, setLoading] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const navigate = useNavigate()
  const { isLoggedIn } = useAuth()

  const loadCart = useCallback(async () => {
    if (!isLoggedIn) {
      message.warning('请先登录')
      navigate('/login')
      return
    }
    setLoading(true)
    try {
      const data = await client.get<never, CartData>('/cart')
      setCart(data)
    } catch (e) {
      message.error((e as Error).message)
    } finally {
      setLoading(false)
    }
  }, [isLoggedIn, navigate])

  useEffect(() => {
    loadCart()
  }, [loadCart])

  const updateQty = async (itemId: number, quantity: number | null) => {
    try {
      const data = await client.put<never, CartData>(`/cart/${itemId}`, { quantity: quantity || 1 })
      setCart(data)
    } catch (e) {
      message.error((e as Error).message)
      loadCart()
    }
  }

  const removeItem = async (itemId: number) => {
    try {
      const data = await client.delete<never, CartData>(`/cart/${itemId}`)
      setCart(data)
      message.success('已移除')
    } catch (e) {
      message.error((e as Error).message)
    }
  }

  const checkout = async () => {
    setSubmitting(true)
    try {
      const order = await client.post<never, { id: number }>('/orders')
      message.success(`订单 ${order.id} 创建成功`)
      navigate('/orders')
    } catch (e) {
      message.error((e as Error).message)
    } finally {
      setSubmitting(false)
    }
  }

  const columns: ColumnsType<CartItem> = [
    { title: '商品', dataIndex: 'product_name' },
    { title: '单价', dataIndex: 'price', render: (v: number) => `¥${v.toFixed(2)}` },
    {
      title: '数量',
      dataIndex: 'quantity',
      render: (v: number, record) => (
        <InputNumber
          min={1}
          max={99}
          value={v}
          onChange={(val) => updateQty(record.id, val)}
        />
      ),
    },
    { title: '小计', dataIndex: 'subtotal', render: (v: number) => `¥${v.toFixed(2)}` },
    {
      title: '操作',
      render: (_, record) => (
        <Button danger size="small" onClick={() => removeItem(record.id)}>
          删除
        </Button>
      ),
    },
  ]

  return (
    <Card title="购物车">
      <Table
        rowKey="id"
        loading={loading}
        columns={columns}
        dataSource={cart.items}
        pagination={false}
        locale={{ emptyText: <Empty description="购物车是空的，去逛逛吧" /> }}
      />
      <div style={{ marginTop: 16, textAlign: 'right' }}>
        <span style={{ fontSize: 16, marginRight: 24 }}>
          合计：<b style={{ color: '#f50', fontSize: 20 }}>¥{cart.total_amount.toFixed(2)}</b>
        </span>
        <Button
          type="primary"
          size="large"
          disabled={cart.items.length === 0}
          loading={submitting}
          onClick={checkout}
        >
          提交订单
        </Button>
      </div>
    </Card>
  )
}
