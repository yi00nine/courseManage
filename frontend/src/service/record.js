import { get, post, put, del } from './axios'

const API_BASE = ''

// 上课记录相关API
export const recordAPI = {
  // 获取上课记录列表
  getRecords: (params) => get(`${API_BASE}/class_record/`, params),

  // 获取单个上课记录
  getRecord: (id) => get(`${API_BASE}/class_record/${id}`),

  // 创建上课记录
  createRecord: (data) => post(`${API_BASE}/class_record/`, data),

  // 更新上课记录
  updateRecord: (id, data) => put(`${API_BASE}/class_record/${id}`, data),

  // 删除上课记录
  deleteRecord: (id) => del(`${API_BASE}/class_record/${id}`),

  // 统计每个月的金额
  getMonthlyStats: () => get(`${API_BASE}/class_record/monthly-amounts/`),

  // 统计每个学生的金额
  getStudentStats: () => get(`${API_BASE}/class_record/student-amounts/`)
}