import { App as AntdApp, Button, Card, Form, Input, Typography } from 'antd'
import { LockOutlined, MailOutlined, UserOutlined } from '@ant-design/icons'
import { Link, useNavigate } from 'react-router-dom'
import { useState } from 'react'
import { useAuth } from '../auth/AuthContext'

interface RegisterForm {
  username: string
  email: string
  password: string
  confirm: string
}

export function RegisterPage() {
  const { register } = useAuth()
  const { message } = AntdApp.useApp()
  const navigate = useNavigate()
  const [submitting, setSubmitting] = useState(false)

  const onFinish = async (values: RegisterForm) => {
    setSubmitting(true)
    try {
      await register(values.username, values.email, values.password)
      message.success('注册成功，已自动登录')
      navigate('/', { replace: true })
    } catch (error) {
      message.error(error instanceof Error ? error.message : '注册失败')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="auth-wrap">
      <Card className="auth-card">
        <Typography.Title level={3} style={{ marginTop: 0 }}>
          注册
        </Typography.Title>
        <Typography.Paragraph type="secondary">
          创建一个演示账号，数据保存在本地 SQLite。
        </Typography.Paragraph>
        <Form layout="vertical" onFinish={onFinish} requiredMark={false}>
          <Form.Item
            label="昵称"
            name="username"
            rules={[{ required: true, min: 2, message: '昵称至少 2 个字符' }]}
          >
            <Input prefix={<UserOutlined />} placeholder="怎么称呼你" size="large" />
          </Form.Item>
          <Form.Item
            label="邮箱"
            name="email"
            rules={[
              { required: true, message: '请输入邮箱' },
              { type: 'email', message: '邮箱格式不正确' },
            ]}
          >
            <Input prefix={<MailOutlined />} placeholder="you@example.com" size="large" />
          </Form.Item>
          <Form.Item
            label="密码"
            name="password"
            rules={[{ required: true, min: 6, message: '密码至少 6 位' }]}
          >
            <Input.Password prefix={<LockOutlined />} placeholder="至少 6 位" size="large" />
          </Form.Item>
          <Form.Item
            label="确认密码"
            name="confirm"
            dependencies={['password']}
            rules={[
              { required: true, message: '请再次输入密码' },
              ({ getFieldValue }) => ({
                validator(_, value) {
                  if (!value || getFieldValue('password') === value) return Promise.resolve()
                  return Promise.reject(new Error('两次输入的密码不一致'))
                },
              }),
            ]}
          >
            <Input.Password prefix={<LockOutlined />} placeholder="再次输入密码" size="large" />
          </Form.Item>
          <Button type="primary" htmlType="submit" block size="large" loading={submitting}>
            注册并登录
          </Button>
        </Form>
        <div className="auth-switch">
          已有账号？<Link to="/login">去登录</Link>
        </div>
      </Card>
    </div>
  )
}
