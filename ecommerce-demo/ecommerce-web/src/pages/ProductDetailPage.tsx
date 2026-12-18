import {
  App as AntdApp,
  Breadcrumb,
  Button,
  Card,
  Col,
  Divider,
  InputNumber,
  Row,
  Skeleton,
  Space,
  Tag,
  Typography,
} from 'antd'
import { ShoppingCartOutlined } from '@ant-design/icons'
import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { api, formatPrice } from '../api/client'
import type { Product } from '../api/types'
import { useAuth } from '../auth/AuthContext'
import { useCart } from '../cart/CartContext'

export function ProductDetailPage() {
  const { id } = useParams()
  const productId = Number(id)
  const { message } = AntdApp.useApp()
  const { user } = useAuth()
  const { applyCart } = useCart()
  const navigate = useNavigate()

  const [product, setProduct] = useState<Product | null>(null)
  const [quantity, setQuantity] = useState(1)
  const [loading, setLoading] = useState(true)
  const [adding, setAdding] = useState(false)

  useEffect(() => {
    let active = true
    setLoading(true)
    api
      .getProduct(productId)
      .then((result) => {
        if (active) setProduct(result)
      })
      .catch((error) => {
        if (active) message.error(error instanceof Error ? error.message : '加载商品失败')
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [productId, message])

  const addToCart = async () => {
    if (!product) return
    if (!user) {
      message.info('请先登录后再加购')
      navigate('/login', { state: { from: `/products/${product.id}` } })
      return
    }
    setAdding(true)
    try {
      const cart = await api.addToCart(product.id, quantity)
      applyCart(cart)
      message.success(`已加入购物车：${product.name} × ${quantity}`)
    } catch (error) {
      message.error(error instanceof Error ? error.message : '加入购物车失败')
    } finally {
      setAdding(false)
    }
  }

  if (loading) {
    return (
      <Card>
        <Skeleton active avatar paragraph={{ rows: 6 }} />
      </Card>
    )
  }

  if (!product) {
    return (
      <Card>
        <Typography.Title level={4}>商品不存在</Typography.Title>
        <Link to="/">返回商品列表</Link>
      </Card>
    )
  }

  return (
    <div>
      <Breadcrumb
        style={{ marginBottom: 24 }}
        items={[
          { title: <Link to="/">商品</Link> },
          { title: product.category },
          { title: product.name },
        ]}
      />

      <Card className="detail-card">
        <Row gutter={[40, 32]}>
          <Col xs={24} md={11}>
            <div className="detail-cover">
              <img src={product.image_url} alt={product.name} />
            </div>
          </Col>
          <Col xs={24} md={13}>
            <Space size={8} wrap>
              <Tag color="volcano">{product.category}</Tag>
              <Tag color={product.stock > 0 ? 'green' : 'default'}>
                {product.stock > 0 ? `库存 ${product.stock} 件` : '暂时缺货'}
              </Tag>
            </Space>
            <Typography.Title level={2} style={{ marginTop: 16 }}>
              {product.name}
            </Typography.Title>
            <Typography.Paragraph type="secondary" style={{ fontSize: 15 }}>
              {product.description}
            </Typography.Paragraph>

            <div className="detail-price">{formatPrice(product.price_cents)}</div>
            <Divider />
            <Space align="center" size={16} wrap>
              <Typography.Text>数量</Typography.Text>
              <InputNumber
                min={1}
                max={Math.max(product.stock, 1)}
                value={quantity}
                onChange={(value) => setQuantity(value ?? 1)}
                disabled={product.stock === 0}
              />
              <Typography.Text type="secondary">每单最多 99 件</Typography.Text>
            </Space>
            <div style={{ marginTop: 28 }}>
              <Space size={12} wrap>
                <Button
                  type="primary"
                  size="large"
                  icon={<ShoppingCartOutlined />}
                  loading={adding}
                  disabled={product.stock === 0}
                  onClick={addToCart}
                >
                  加入购物车
                </Button>
                <Button size="large" onClick={() => navigate('/cart')}>
                  去购物车
                </Button>
              </Space>
            </div>

            <div className="detail-notes">
              <Typography.Text type="secondary">
                演示商品 · 下单后可调用 mock 支付，随机返回成功、失败或超时
              </Typography.Text>
            </div>
          </Col>
        </Row>
      </Card>
    </div>
  )
}
