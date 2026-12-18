import {
  Alert,
  App as AntdApp,
  Button,
  Card,
  Empty,
  Skeleton,
  Space,
  Tag,
  Typography,
} from 'antd'
import { CreditCardOutlined } from '@ant-design/icons'
import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api, formatPrice } from '../api/client'
import type { Order } from '../api/types'

const STATUS_META: Record<string, { color: string; label: string }> = {
  pending_payment: { color: 'gold', label: '待支付' },
  paid: { color: 'green', label: '已支付' },
  payment_failed: { color: 'red', label: '支付失败' },
  cancelled: { color: 'default', label: '已取消' },
}

function formatDateTime(value: string): string {
  const hasTimezone = value.endsWith('Z') || /[+-]\d{2}:\d{2}$/.test(value)
  return new Date(hasTimezone ? value : `${value}Z`).toLocaleString('zh-CN', {
    hour12: false,
  })
}

export function OrdersPage() {
  const { message } = AntdApp.useApp()
  const [orders, setOrders] = useState<Order[]>([])
  const [loading, setLoading] = useState(true)
  const [payingId, setPayingId] = useState<number | null>(null)

  const loadOrders = useCallback(async () => {
    try {
      const result = await api.listOrders()
      setOrders(result)
    } catch (error) {
      message.error(error instanceof Error ? error.message : '加载订单失败')
    } finally {
      setLoading(false)
    }
  }, [message])

  useEffect(() => {
    void loadOrders()
  }, [loadOrders])

  const pay = async (order: Order) => {
    setPayingId(order.id)
    try {
      const result = await api.mockPayment(order.id)
      if (result.status === 'success') {
        message.success(`支付成功，交易号 ${result.transaction_no}`)
      } else {
        message.error(result.message)
      }
    } catch (error) {
      message.warning(error instanceof Error ? error.message : '支付未完成')
    } finally {
      setPayingId(null)
      void loadOrders()
    }
  }

  return (
    <div>
      <div className="page-head">
        <div>
          <Typography.Title level={2} style={{ margin: 0 }}>
            我的订单
          </Typography.Title>
          <Typography.Text type="secondary">
            支持对待支付、支付失败的订单重新发起支付。
          </Typography.Text>
        </div>
      </div>

      <Alert
        type="info"
        showIcon
        style={{ marginBottom: 20 }}
        title="Mock 支付规则"
        description="每次支付随机返回：60% 成功、25% 失败、15% 超时（约 3 秒后返回 504）。失败或超时后订单仍可再次支付。"
      />

      {loading ? (
        <Card>
          <Skeleton active paragraph={{ rows: 6 }} />
        </Card>
      ) : orders.length === 0 ? (
        <Card>
          <Empty description="还没有订单" style={{ padding: '48px 0' }}>
            <Button type="primary">
              <Link to="/">去逛逛</Link>
            </Button>
          </Empty>
        </Card>
      ) : (
        <Space orientation="vertical" size={16} style={{ width: '100%' }}>
          {orders.map((order) => {
            const meta = STATUS_META[order.status] ?? {
              color: 'default',
              label: order.status,
            }
            const payable =
              order.status === 'pending_payment' || order.status === 'payment_failed'

            return (
              <Card key={order.id} className="order-card">
                <div className="order-head">
                  <Space size={12} wrap>
                    <Tag color={meta.color}>{meta.label}</Tag>
                    <Typography.Text strong>订单号 {order.order_no}</Typography.Text>
                    <Typography.Text type="secondary">
                      下单时间 {formatDateTime(order.created_at)}
                    </Typography.Text>
                    {order.paid_at && (
                      <Typography.Text type="secondary">
                        支付时间 {formatDateTime(order.paid_at)}
                      </Typography.Text>
                    )}
                  </Space>
                  <span className="price">{formatPrice(order.total_cents)}</span>
                </div>

                <div className="order-items">
                  {order.items.map((item) => (
                    <div className="order-item" key={item.id}>
                      <img src={item.image_url} alt={item.product_name} />
                      <div className="order-item-main">
                        <Link to={`/products/${item.product_id}`}>{item.product_name}</Link>
                        <span className="small-muted">
                          {formatPrice(item.unit_price_cents)} × {item.quantity}
                        </span>
                      </div>
                      <span className="price small">{formatPrice(item.subtotal_cents)}</span>
                    </div>
                  ))}
                </div>

                <div className="order-foot">
                  <Typography.Text type="secondary">
                    共 {order.items.reduce((sum, item) => sum + item.quantity, 0)} 件商品
                  </Typography.Text>
                  {payable ? (
                    <Button
                      type="primary"
                      icon={<CreditCardOutlined />}
                      loading={payingId === order.id}
                      onClick={() => void pay(order)}
                    >
                      去支付
                    </Button>
                  ) : (
                    <Tag color="green" variant="filled">
                      交易已完成
                    </Tag>
                  )}
                </div>
              </Card>
            )
          })}
        </Space>
      )}
    </div>
  )
}
