import axios from 'axios'
import { message } from 'antd'

const client = axios.create({
  baseURL: '/api',
  timeout: 15000,
})

client.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

client.interceptors.response.use(
  (resp) => resp.data,
  (error) => {
    const detail = error.response?.data?.detail
    const status = error.response?.status
    if (status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('nickname')
      if (!window.location.hash.includes('/login')) {
        message.warning('登录已过期，请重新登录')
        window.location.hash = '#/login'
      }
    }
    return Promise.reject(new Error(typeof detail === 'string' ? detail : '请求失败'))
  },
)

export default client
