import api from './index'

export const teachingApi = {
  // 发送教学请求
  teach(studentId: string, request: string) {
    return api.post('/teach', { studentId, request })
  },

  // 获取会话信息
  getSession(sessionId: string) {
    return api.get(`/sessions/${sessionId}`)
  },

  // 关闭会话
  closeSession(sessionId: string) {
    return api.post(`/sessions/${sessionId}/close`)
  },
}
