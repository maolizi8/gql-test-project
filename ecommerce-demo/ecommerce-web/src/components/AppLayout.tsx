import {
  Badge,
  Button,
  Dropdown,
  Layout,
  Menu,
  Space,
  Typography,
} from 'antd'
import { DownOutlined, ShoppingOutlined, UserOutlined } from '@ant-design/icons'
import { Link, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'
import { useCart } from '../cart/CartContext'

const { Header, Content, Footer } = Layout

export function AppLayout() {
  const { user, logout } = useAuth()
  const { count, clear } = useCart()
  const location = useLocation()
  const navigate = useNavigate()

  const selectedKey = location.pathname.startsWith('/cart')
    ? '/cart'
    : location.pathname.startsWith('/orders')
      ? '/orders'
      : '/'

  const menuItems = [
    { key: '/', label: <Link to="/">商品</Link> },
    {
      key: '/cart',
      label: (
        <Link to="/cart">
          <Badge count={count} size="small" offset={[10, -2]}>
            <span style={{ paddingRight: 2 }}>购物车</span>
          </Badge>
        </Link>
      ),
    },
    { key: '/orders', label: <Link to="/orders">我的订单</Link> },
  ]

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header className="site-header">
        <div className="header-inner">
          <Link to="/" className="brand">
            <span className="brand-mark">
              <ShoppingOutlined />
            </span>
            <span>
              <strong>Demo Store</strong>
              <small>轻量电商示例</small>
            </span>
          </Link>

          <Menu
            mode="horizontal"
            selectedKeys={[selectedKey]}
            items={menuItems}
            className="main-menu"
          />

          <div className="header-actions">
            {user ? (
              <Dropdown
                menu={{
                  items: [{ key: 'logout', label: '退出登录' }],
                  onClick: ({ key }) => {
                    if (key === 'logout') {
                      logout()
                      clear()
                      navigate('/')
                    }
                  },
                }}
              >
                <Button type="text">
                  <Space size={6}>
                    <UserOutlined />
                    {user.username}
                    <DownOutlined style={{ fontSize: 10 }} />
                  </Space>
                </Button>
              </Dropdown>
            ) : (
              <Space>
                <Button type="text" onClick={() => navigate('/login')}>
                  登录
                </Button>
                <Button type="primary" onClick={() => navigate('/register')}>
                  注册
                </Button>
              </Space>
            )}
          </div>
        </div>
      </Header>

      <Content className="site-content">
        <div className="content-inner">
          <Outlet />
        </div>
      </Content>

      <Footer className="site-footer">
        <Typography.Text type="secondary">
          Ecommerce Demo · FastAPI + React + Ant Design · 仅用于演示与测试
        </Typography.Text>
      </Footer>
    </Layout>
  )
}
