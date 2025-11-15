import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Add Authorization header
api.interceptors.request.use(config => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

/**
 * 獲取為自由工作者推薦的項目
 * 
 * @param {Object} params - 查詢參數
 * @param {number} params.limit - 限制返回數量 (默認: 10)
 * @param {number} params.offset - 偏移量 (默認: 0)
 * @returns {Promise} 推薦項目列表
 */
export const getRecommendedJobs = (params = {}) => {
  const { limit = 10, offset = 0 } = params
  return api.get('/recommendations/jobs', {
    params: {
      limit,
      offset
    }
  }).then(r => r.data)
}

/**
 * 獲取為僱主推薦的自由工作者
 * 
 * @param {Object} params - 查詢參數
 * @param {number} params.project_id - 可選的項目ID，用於特定項目的推薦
 * @param {number} params.limit - 限制返回數量 (默認: 10)
 * @param {number} params.offset - 偏移量 (默認: 0)
 * @returns {Promise} 推薦自由工作者列表
 */
export const getRecommendedFreelancers = (params = {}) => {
  const { project_id, limit = 10, offset = 0 } = params
  return api.get('/recommendations/freelancers', {
    params: {
      ...(project_id && { project_id }),
      limit,
      offset
    }
  }).then(r => r.data)
}

/**
 * 獲取當前用戶的項目列表（用於僱主推薦頁面的項目過濾）
 * 
 * @returns {Promise} 項目列表
 */
export const getMyProjects = () => {
  return api.get('/projects/my').then(r => r.data)
}

export default api
