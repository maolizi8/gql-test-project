import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Card, Descriptions, Button, InputNumber, Space, Tag, message } from 'antd'
import client from '../api/client'
import { useAuth } from '../context/AuthContext'

interface Product {
  id: number
  name: string
  description: string
  price: number
  stock: number
}

export default function ProductDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { isLoggedIn } = useAuth()
  const [product, setProduct] = useState<Product | null>(null)
  const [qty, setQty] = useState(1)
  const [adding, setAdding] = useState(false)

  useEffect(() => {
    client
      .get<never, Product>(`/products/${id}`)
      .then(setProduct)
      .catch((e: Error) => message.error(e.message))
  }, [id])

  const addToCart = async () => {
    if (!isLoggedIn) {
      message.warning('请先登录')
      navigate('/login')
      return
    }
    setAdding(true)
    try {
      await client.post('/cart', { product_id: Number(id), quantity: qty })
      message.success('已加入购物车')
    } catch (e) {
      message.error((e as Error).message)
    } finally {
      setAdding(false)
    }
  }

  if (!product) return null

  return (
    <Card title={product.name} style={{ maxWidth: 720 }}>
      <Descriptions column={1} bordered>
        <Descriptions.Item label="价格">
          <span style={{ color: '#f50', fontSize: 20, fontWeight: 600 }}>
            ¥{product.price.toFixed(2)}
          </span>
        </Descriptions.Item>
        <Descriptions.Item label="库存">
          {product.stock > 0 ? <Tag color="green">库存 {product.stock}</Tag> : <Tag color="red">缺货</Tag>}
        </Descriptions.Item>
        <Descriptions.Item label="描述">{product.description}</Descriptions.Item>
        <Descriptions.Item label="数量">
          <Space>
            <InputNumber min={1} max={99} value={qty} onChange={(v) => setQty(v || 1)} />
            <Button type="primary" loading={adding} onClick={addToCart} disabled={product.stock < 1}>
              加入购物车
            </Button>
            <Button onClick={() => navigate('/cart')}>去购物车</Button>
          </Space>
        </Descriptions.Item>
      </Descriptions>
    </Card>
  )
}
