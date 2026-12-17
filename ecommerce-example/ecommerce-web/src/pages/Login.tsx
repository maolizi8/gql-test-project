import { useState } from 'react'
import { Card, Tabs, Form, Input, Button, message } from 'antd'
import { useNavigate } from 'react-router-dom'
import client from '../api/client'
import { useAuth } from '../context/AuthContext'

interface TokenResp {
  access_token: string
  nickname: string
}

export default function Login() {
  const navigate = useNavigate()
  const { login } = useAuth()
  const [loading, setLoading] = useState(false)

  const handleLogin = async (values: { username: string; password: string }) => {
    setLoading(true)
    try {
      const resp = await client.post<never, TokenResp>('/auth/login', values)
      login(resp.access_token, resp.nickname)
      message.success('登录成功')
      navigate('/')
    } catch (e) {
      message.error((e as Error).message)
    } finally {
      setLoading(false)
    }
  }

  const handleRegister = async (values: {
    username: string
    password: string
    nickname?: string
  }) => {
    setLoading(true)
    try {
      await client.post('/auth/register', values)
      message.success('注册成功，已自动登录')
      const resp = await client.post<never, TokenResp>('/auth/login', {
        username: values.username,
        password: values.password,
      })
      login(resp.access_token, resp.nickname)
      navigate('/')
    } catch (e) {
      message.error((e as Error).message)
    } finally {
      setLoading(false)
    }
  }

  const loginForm = (
    <Form id="login-form" onFinish={handleLogin} labelCol={{ span: 5 }}>
      <Form.Item name="username" label="用户名" rules={[{ required: true, message: '请输入用户名' }]}>
        <Input placeholder="用户名" />
      </Form.Item>
      <Form.Item name="password" label="密码" rules={[{ required: true, message: '请输入密码' }]}>
        <Input.Password placeholder="密码" />
      </Form.Item>
      <Button type="primary" htmlType="submit" block loading={loading}>
        登录
      </Button>
    </Form>
  )

  const registerForm = (
    <Form id="register-form" onFinish={handleRegister} labelCol={{ span: 5 }}>
      <Form.Item
        name="username"
        label="用户名"
        rules={[
          { required: true, message: '请输入用户名' },
          { min: 3, message: '至少 3 个字符' },
        ]}
      >
        <Input placeholder="用户名（3-50 字符）" />
      </Form.Item>
      <Form.Item
        name="password"
        label="密码"
        rules={[
          { required: true, message: '请输入密码' },
          { min: 6, message: '至少 6 个字符' },
        ]}
      >
        <Input.Password placeholder="密码（6-64 字符）" />
      </Form.Item>
      <Form.Item name="nickname" label="昵称">
        <Input placeholder="昵称（选填）" />
      </Form.Item>
      <Button type="primary" htmlType="submit" block loading={loading}>
        注册并登录
      </Button>
    </Form>
  )

  return (
    <div
      style={{
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: '#f5f5f5',
      }}
    >
      <Card title="测试靶场商城 · 用户中心" style={{ width: 420 }}>
        <Tabs
          centered
          items={[
            { key: 'login', label: '登录', children: loginForm },
            { key: 'register', label: '注册', children: registerForm },
          ]}
        />
      </Card>
    </div>
  )
}
