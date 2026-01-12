import { get, post, put, del } from './axios'


const API_BASE = ''

export const rechargeAPI = {
  // 获取充值记录列表
  getRechargeRecords: (params) => get(`${API_BASE}/recharge/`),

  // 创建充值记录
  createRechargeRecord: (data) => post(`${API_BASE}/recharge/`, data),
  // 删除充值记录
  deleteRechargeRecord: (id) => del(`${API_BASE}/recharge/${id}`),
}