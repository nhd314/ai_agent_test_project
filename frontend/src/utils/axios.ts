import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000
})

// 请求拦截器 - 添加认证token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    console.log('token',token)
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器 - 处理401错误
api.interceptors.response.use(
  (response) => {
    // 只对成功响应返回 data，保留错误响应的原始结构
    if (response.status >= 200 && response.status < 300) {
      return response.data
    }
    return response
  },
  (error) => {
    if (error.response?.status === 401) {
      console.warn('收到401响应，清除token并跳转到登录页')
      // Token过期或无效，清除token并跳转到登录页
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      // 延迟跳转，确保当前请求完成
      setTimeout(() => {
        window.location.href = '/login'
      }, 100)
    }
    return Promise.reject(error)
  }
)

export default api