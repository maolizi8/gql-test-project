import {
  App as AntdApp,
  Button,
  Card,
  Col,
  Empty,
  Input,
  Pagination,
  Row,
  Skeleton,
  Tag,
  Typography,
} from 'antd'
import { ArrowRightOutlined } from '@ant-design/icons'
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api, formatPrice } from '../api/client'
import type { Product } from '../api/types'

const PAGE_SIZE = 8

export function ProductListPage() {
  const { message } = AntdApp.useApp()
  const [products, setProducts] = useState<Product[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [keyword, setKeyword] = useState('')
  const [searchInput, setSearchInput] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let active = true
    setLoading(true)
    api
      .listProducts({ keyword, page, pageSize: PAGE_SIZE })
      .then((result) => {
        if (!active) return
        setProducts(result.items)
        setTotal(result.total)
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
  }, [keyword, page, message])

  return (
    <div>
      <section className="hero">
        <div>
          <Typography.Text className="hero-kicker">DEMO STORE · 2026</Typography.Text>
          <Typography.Title level={1} className="hero-title">
            挑一件顺手的工具
          </Typography.Title>
          <Typography.Paragraph className="hero-desc">
            一个用于练习与测试的电商 Demo：注册登录、加购下单、mock 支付全链路。
          </Typography.Paragraph>
        </div>
        <div className="hero-search">
          <Input.Search
            value={searchInput}
            onChange={(event) => setSearchInput(event.target.value)}
            onSearch={(value) => {
              setKeyword(value.trim())
              setPage(1)
            }}
            placeholder="搜索商品名称或描述"
            size="large"
            enterButton="搜索"
            allowClear
          />
          <Typography.Text type="secondary">
            共 {total} 件商品，每页 {PAGE_SIZE} 件
          </Typography.Text>
        </div>
      </section>

      {loading ? (
        <Row gutter={[24, 24]}>
          {Array.from({ length: 8 }).map((_, index) => (
            <Col xs={24} sm={12} lg={6} key={index}>
              <Card className="product-card">
                <Skeleton.Image active style={{ width: '100%', height: 180 }} />
                <Skeleton active paragraph={{ rows: 2 }} style={{ marginTop: 16 }} />
              </Card>
            </Col>
          ))}
        </Row>
      ) : products.length === 0 ? (
        <Empty description="没有找到相关商品" style={{ padding: '80px 0' }}>
          <Button
            onClick={() => {
              setKeyword('')
              setSearchInput('')
              setPage(1)
            }}
          >
            清空搜索
          </Button>
        </Empty>
      ) : (
        <>
          <Row gutter={[24, 24]}>
            {products.map((product) => (
              <Col xs={24} sm={12} lg={6} key={product.id}>
                <Card
                  className="product-card"
                  cover={
                    <Link to={`/products/${product.id}`} className="product-cover">
                      <img src={product.image_url} alt={product.name} loading="lazy" />
                    </Link>
                  }
                >
                  <Tag color="volcano" variant="filled">
                    {product.category}
                  </Tag>
                  <Typography.Title level={4} className="product-name">
                    <Link to={`/products/${product.id}`}>{product.name}</Link>
                  </Typography.Title>
                  <Typography.Paragraph className="product-desc" ellipsis={{ rows: 2 }}>
                    {product.description}
                  </Typography.Paragraph>
                  <div className="product-footer">
                    <span className="price">{formatPrice(product.price_cents)}</span>
                    <Link to={`/products/${product.id}`}>
                      <Button type="link" size="small">
                        查看详情 <ArrowRightOutlined />
                      </Button>
                    </Link>
                  </div>
                </Card>
              </Col>
            ))}
          </Row>

          <div className="pagination-wrap">
            <Pagination
              current={page}
              total={total}
              pageSize={PAGE_SIZE}
              showSizeChanger={false}
              onChange={setPage}
            />
          </div>
        </>
      )}
    </div>
  )
}
