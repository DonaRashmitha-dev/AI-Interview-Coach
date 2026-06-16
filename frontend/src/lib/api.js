import axios from 'axios'
const api = axios.create({ baseURL: 'http://localhost:8000' })
export const questionsApi = { list: (p) => api.get('/api/v1/questions', { params: p }), get: (id) => api.get(`/api/v1/questions/${id}`), random: () => api.get('/api/v1/questions/random') }
export const reviewApi = { submit: (d) => api.post('/api/v1/review', d), history: (id) => api.get(`/api/v1/review/history/${id}`) }
export const progressApi = { stats: () => api.get('/api/v1/progress/stats'), patterns: () => api.get('/api/v1/progress/patterns') }
export const mockApi = { start: (d) => api.post('/api/v1/mock/start', d), answer: (d) => api.post('/api/v1/mock/answer', d), end: (d) => api.post('/api/v1/mock/end', d) }
export default api
