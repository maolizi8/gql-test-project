import { useEffect, useState } from 'react'
import { Card, Col, Row, Tag, Typography, message } from 'antd'
import { useNavigate } from 'react-router-dom'
import client from '../api/client'

const { Meta } = Card

interface Product {
  id: number
  name: string
  description: string
  price: number
  stock: number
  cover: string
}

const EMOJI = ['⌨️', '🖱️', '🖥️', '🔌', '🎧', '🪜', '🧮', '🛠️']

export default function Products() {
  const [products, setProducts] = useState<Product[]>([])
  const navigate = useNavigate()

  useEffect(() => {
    client
      .get<never, Product[]>('/products')
      .then(setProducts)
      .catch((e: Error) => message.error(e.message))
  }, [])

  return (
    <Row gutter={[16, 16]}>
      {products.map((p, idx) => (
        <Col key={p.id} xs={24} sm={12} md={8} lg={6}>
          <Card
            hoverable
            onClick={() => navigate(`/products/${p.id}`)}
            cover={
              <div
                style={{
                  height: 140,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontSize: 56,
                  background: '#fafafa',
                }}
              >
                {EMOJI[idx % EMOJI.length]}
              </div>
            }
          >
            <Meta title={p.name} description={`¥${p.price.toFixed(2)}`} />
            <div style={{ marginTop: 8 }}>
              {p.stock > 0 ? (
                <Tag color="green">库存 {p.stock}</Tag>
              ) : (
                <Tag color="red">缺货</Tag>
              )}
            </div>
          </Card>
        </Col>
      ))}
      {products.length === 0 && (
        <Typography.Text type="secondary">加载中…（请确认服务端已启动）</Typography.Text>
      )}
    </Row>
  )
}
