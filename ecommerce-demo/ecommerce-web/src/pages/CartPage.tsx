import {
  App as AntdApp,
  Button,
  Card,
  Empty,
  InputNumber,
  Popconfirm,
  Space,
  Table,
  Typography,
} from 'antd'
import type { TableProps } from 'antd'
import { DeleteOutlined } from '@ant-design/icons'
import { useCallback, useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api, formatPrice } from '../api/client'
import type { Cart, CartItem } from '../api/types'
import { useCart } from '../cart/CartContext'

export function CartPage() {
  const { message } = AntdApp.useApp()
  const { applyCart, clear } = useCart()
  const navigate = useNavigate()

  const [cart, setCart] = useState<Cart | null>(null)
  const [loading, setLoading] = useState(true)
  const [updatingId, setUpdatingId] = useState<number | null>(null)
  const [creating, setCreating] = useState(false)

  const loadCart = useCallback(async () => {
    setLoading(true)
    try {
      const result = await api.getCart()
      setCart(result)
      applyCart(result)
    } catch (error) {
      message.error(error instanceof Error ? error.message : '加载购物车失败')
    } finally {
      setLoading(false)
    }
  }, [message, applyCart])

  useEffect(() => {
    void loadCart()
  }, [loadCart])

  const updateQuantity = async (item: CartItem, value: number | null) => {
    if (!value || value === item.quantity) return
    setUpdatingId(item.id)
    try {
      const next = await api.updateCartItem(item.id, value)
      setCart(next)
      applyCart(next)
    } catch (error) {
      message.error(error instanceof Error ? error.message : '修改数量失败')
    } finally {
      setUpdatingId(null)
    }
  }

  const removeItem = async (item: CartItem) => {
    setUpdatingId(item.id)
    try {
      const next = await api.removeCartItem(item.id)
      setCart(next)
      applyCart(next)
      message.success('已移出购物车')
    } catch (error) {
      message.error(error instanceof Error ? error.message : '删除失败')
    } finally {
      setUpdatingId(null)
    }
  }

  const clearAll = async () => {
    try {
      const next = await api.clearCart()
      setCart(next)
      applyCart(next)
      message.success('购物车已清空')
    } catch (error) {
      message.error(error instanceof Error ? error.message : '清空失败')
    }
  }

  const checkout = async () => {
    setCreating(true)
    try {
      await api.createOrder()
      clear()
      message.success('订单已创建，请完成支付')
      navigate('/orders')
    } catch (error) {
      message.error(error instanceof Error ? error.message : '创建订单失败')
    } finally {
      setCreating(false)
    }
  }

  const columns: TableProps<CartItem>['columns'] = [
    {
      title: '商品',
      dataIndex: 'product',
      render: (_, item) => (
        <Space size={12}>
          <img src={item.product.image_url} alt={item.product.name} className="cart-thumb" />
          <div>
            <Link to={`/products/${item.product.id}`}>{item.product.name}</Link>
            <div className="small-muted">{item.product.category}</div>
          </div>
        </Space>
      ),
    },
    {
      title: '单价',
      width: 120,
      render: (_, item) => formatPrice(item.product.price_cents),
    },
    {
      title: '数量',
      width: 140,
      render: (_, item) => (
        <InputNumber
          min={1}
          max={Math.min(item.product.stock, 99)}
          value={item.quantity}
          disabled={updatingId === item.id}
          onChange={(value) => void updateQuantity(item, value)}
        />
      ),
    },
    {
      title: '小计',
      width: 120,
      render: (_, item) => (
        <span className="price small">{formatPrice(item.subtotal_cents)}</span>
      ),
    },
    {
      title: '',
      width: 64,
      render: (_, item) => (
        <Popconfirm title="移出购物车？" onConfirm={() => void removeItem(item)}>
          <Button type="text" danger icon={<DeleteOutlined />} />
        </Popconfirm>
      ),
    },
  ]

  const isEmpty = !cart || cart.items.length === 0

  return (
    <div>
      <div className="page-head">
        <div>
          <Typography.Title level={2} style={{ margin: 0 }}>
            购物车
          </Typography.Title>
          <Typography.Text type="secondary">
            调整数量后会自动保存，结算时生成待支付订单。
          </Typography.Text>
        </div>
        {!isEmpty && (
          <Popconfirm title="清空购物车？" onConfirm={() => void clearAll()}>
            <Button>清空购物车</Button>
          </Popconfirm>
        )}
      </div>

      <Card className="cart-card" loading={loading}>
        {isEmpty ? (
          <Empty description="购物车还是空的" style={{ padding: '48px 0' }}>
            <Button type="primary" onClick={() => navigate('/')}>
              去挑选商品
            </Button>
          </Empty>
        ) : (
          <>
            <Table
              rowKey="id"
              columns={columns}
              dataSource={cart.items}
              pagination={false}
            />
            <div className="cart-summary">
              <Space size={24} wrap>
                <span>
                  共 <strong>{cart.total_quantity}</strong> 件
                </span>
                <span className="cart-total">
                  合计 <span className="price">{formatPrice(cart.total_cents)}</span>
                </span>
              </Space>
              <Space>
                <Button onClick={() => navigate('/')}>继续购物</Button>
                <Button type="primary" size="large" loading={creating} onClick={() => void checkout()}>
                  提交订单
                </Button>
              </Space>
            </div>
          </>
        )}
      </Card>
    </div>
  )
}
