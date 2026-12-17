import { useCallback, useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Button, Card, Empty, Modal, Select, Space, Table, Tag, message } from 'antd'
import type { ColumnsType } from 'antd/es/table'
import client from '../api/client'
import { useAuth } from '../context/AuthContext'

interface OrderItem {
  id: number
  product_name: string
  price: number
  quantity: number
}

interface Order {
  id: number
  total_amount: number
  status: string
  created_at: string
  paid_at: string | null
  items: OrderItem[]
}

const STATUS_TAG: Record<string, { color: string; text: string }> = {
  UNPAID: { color: 'orange', text: '待支付' },
  PAID: { color: 'green', text: '已支付' },
  CLOSED: { color: 'default', text: '已关闭' },
}

export default function Orders() {
  const [orders, setOrders] = useState<Order[]>([])
  const [loading, setLoading] = useState(false)
  const [payModal, setPayModal] = useState<Order | null>(null)
  const [mockResult, setMockResult] = useState<string | undefined>(undefined)
  const [paying, setPaying] = useState(false)
  const navigate = useNavigate()
  const { isLoggedIn } = useAuth()

  const loadOrders = useCallback(async () => {
    if (!isLoggedIn) {
      message.warning('请先登录')
      navigate('/login')
      return
    }
    setLoading(true)
    try {
      const data = await client.get<never, Order[]>('/orders')
      setOrders(data)
    } catch (e) {
      message.error((e as Error).message)
    } finally {
      setLoading(false)
    }
  }, [isLoggedIn, navigate])

  useEffect(() => {
    loadOrders()
  }, [loadOrders])

  const doPay = async () => {
    if (!payModal) return
    setPaying(true)
    try {
      const resp = await client.post<never, Record<string, unknown>>('/payment/pay', {
        order_id: payModal.id,
        mock_result: mockResult ?? null,
      })
      const status = resp.status as string
      if (status === 'success') {
        message.success('支付成功')
      } else if (status === 'failed') {
        message.error(String(resp.detail))
      }
      setPayModal(null)
      loadOrders()
    } catch (e) {
      // timeout 走到这里（408）
      message.error((e as Error).message || '支付超时')
      setPayModal(null)
      loadOrders()
    } finally {
      setPaying(false)
    }
  }

  const expandedRow = (order: Order) => (
    <Table
      rowKey="id"
      size="small"
      pagination={false}
      dataSource={order.items}
      columns={[
        { title: '商品', dataIndex: 'product_name' },
        { title: '单价', dataIndex: 'price', render: (v: number) => `¥${v.toFixed(2)}` },
        { title: '数量', dataIndex: 'quantity' },
      ]}
    />
  )

  const columns: ColumnsType<Order> = [
    { title: '订单号', dataIndex: 'id', width: 90 },
    {
      title: '状态',
      dataIndex: 'status',
      width: 100,
      render: (s: string) => <Tag color={STATUS_TAG[s]?.color}>{STATUS_TAG[s]?.text ?? s}</Tag>,
    },
    { title: '金额', dataIndex: 'total_amount', render: (v: number) => `¥${v.toFixed(2)}` },
    { title: '创建时间', dataIndex: 'created_at' },
    { title: '支付时间', dataIndex: 'paid_at', render: (v: string | null) => v ?? '-' },
    {
      title: '操作',
      render: (_, order) =>
        order.status === 'UNPAID' ? (
          <Button type="primary" size="small" onClick={() => setPayModal(order)}>
            去支付
          </Button>
        ) : (
          <span style={{ color: '#999' }}>—</span>
        ),
    },
  ]

  return (
    <Card title="我的订单">
      <Table
        rowKey="id"
        loading={loading}
        columns={columns}
        dataSource={orders}
        pagination={false}
        expandable={{ expandedRowRender: expandedRow }}
        locale={{ emptyText: <Empty description="还没有订单，去下一单吧" /> }}
      />

      <Modal
        title={`支付订单 #${payModal?.id ?? ''}`}
        open={!!payModal}
        onCancel={() => setPayModal(null)}
        onOk={doPay}
        confirmLoading={paying}
        okText="支付"
      >
        <p>
          支付金额：<b style={{ color: '#f50' }}>¥{payModal?.total_amount.toFixed(2)}</b>
        </p>
        <Space>
          支付结果：
          <Select
            style={{ width: 180 }}
            allowClear
            placeholder="不选 = 随机结果"
            value={mockResult}
            onChange={setMockResult}
            options={[
              { value: 'success', label: '固定成功' },
              { value: 'fail', label: '固定失败' },
              { value: 'timeout', label: '固定超时（5 秒）' },
            ]}
          />
        </Space>
        <p style={{ color: '#999', marginTop: 12 }}>
          这是 Mock 支付网关：随机模式下成功 60% / 失败 30% / 超时 10%。超时会挂起 5 秒后返回 408。
        </p>
      </Modal>
    </Card>
  )
}
