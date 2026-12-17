import { Layout, Menu, Button, Space } from 'antd'
import { Outlet, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

const { Header, Content, Footer } = Layout

const ITEMS = [
  { key: '/', label: '商品列表' },
  { key: '/cart', label: '购物车' },
  { key: '/orders', label: '我的订单' },
]

export default function AppLayout() {
  const navigate = useNavigate()
  const location = useLocation()
  const { isLoggedIn, nickname, logout } = useAuth()

  const selected =
    ITEMS.find((it) => it.key !== '/' && location.pathname.startsWith(it.key))?.key ??
    '/'

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header style={{ display: 'flex', alignItems: 'center' }}>
        <div
          style={{ color: '#fff', fontSize: 18, fontWeight: 600, marginRight: 40, cursor: 'pointer' }}
          onClick={() => navigate('/')}
        >
          测试靶场商城
        </div>
        <Menu
          theme="dark"
          mode="horizontal"
          selectedKeys={[selected]}
          items={ITEMS}
          onClick={({ key }) => navigate(key)}
          style={{ flex: 1, minWidth: 0 }}
        />
        <Space>
          {isLoggedIn ? (
            <>
              <span style={{ color: '#fff' }}>你好，{nickname}</span>
              <Button
                size="small"
                onClick={() => {
                  logout()
                  navigate('/login')
                }}
              >
                退出
              </Button>
            </>
          ) : (
            <Button type="primary" size="small" onClick={() => navigate('/login')}>
              登录 / 注册
            </Button>
          )}
        </Space>
      </Header>
      <Content style={{ padding: '24px 48px' }}>
        <Outlet />
      </Content>
      <Footer style={{ textAlign: 'center', color: '#999' }}>
        AI 测试练手靶场 · 仅用于测试练习，支付为 Mock 接口
      </Footer>
    </Layout>
  )
}
