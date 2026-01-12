import { get, post, put, del } from './axios'

const API_BASE = ''

// 认证相关API
export const authApi = {
  // 登录
  login: (params) => post(`${API_BASE}/auth/login`, params),

}