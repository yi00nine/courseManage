import { get, post, put, del } from './axios'

const API_BASE = ''

// 学生相关API
export const studentAPI = {
  // 获取学生列表
  getStudents: (params) => get(`${API_BASE}/student/`, params),

  // 获取单个学生
  getStudent: (id) => get(`${API_BASE}/student/${id}`),

  // 创建学生
  createStudent: (data) => post(`${API_BASE}/student/`, data),

  // 更新学生
  updateStudent: (id, data) => put(`${API_BASE}/student/${id}`, data),

  // 删除学生
  deleteStudent: (id) => del(`${API_BASE}/student/${id}`)
}