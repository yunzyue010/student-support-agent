import api from './index'

export interface RegisterStudentParams {
  studentId: string
  name: string
  level: string
  learningStyle?: string
}

export const studentApi = {
  // 获取所有学生
  getStudents() {
    return api.get('/students')
  },

  // 注册学生
  registerStudent(data: RegisterStudentParams) {
    return api.post('/students/register', data)
  },

  // 获取学生详情
  getStudent(studentId: string) {
    return api.get(`/students/${studentId}`)
  },

  // 记录练习结果并更新知识图谱
  recordPracticeResult(studentId: string, data: {
    conceptName: string
    mastered: boolean
    score?: number
    duration?: number
    subject?: string
  }) {
    return api.post(`/students/${studentId}/practice-result`, data)
  },
  
  // 获取已学主题（按科目分组）
  getLearnedTopics(studentId: string) {
    return api.get(`/students/${studentId}/learned-topics`)
  },
  
  // 获取薄弱概念
  getWeakConcepts(studentId: string) {
    return api.get(`/students/${studentId}/weak-concepts`)
  },
  
  // 获取待复习概念（基于遗忘曲线）
  getDueReviewConcepts(studentId: string) {
    return api.get(`/students/${studentId}/due-reviews`)
  },
  
  // 获取科目统计
  getSubjectStats(studentId: string) {
    return api.get(`/students/${studentId}/subject-stats`)
  },
  
  // ========== 学习流程管理 API ==========
  
  // 创建学习流程
  createLearningFlow(data: {
    studentId: string
    topic: string
    subject: string
  }) {
    return api.post('/learning-flows', data)
  },
  
  // 获取未完成的学习流程
  getUnfinishedFlow(studentId: string, topic: string) {
    return api.get(`/students/${studentId}/unfinished-flow`, { params: { topic } })
  },
  
  // 获取学习流程详情
  getLearningFlow(flowId: string) {
    return api.get(`/learning-flows/${flowId}`)
  },
  
  // 更新流程阶段进度
  updateFlowProgress(flowId: string, data: {
    phase: 'learn' | 'practice' | 'test'
    progress: number
    data?: any
  }) {
    return api.put(`/learning-flows/${flowId}/progress`, data)
  },
  
  // 更新流程当前阶段
  updateFlowPhase(flowId: string, data: {
    currentPhase: 'learn' | 'practice' | 'test' | 'completed'
  }) {
    return api.put(`/learning-flows/${flowId}/phase`, data)
  },
  
  // 完成流程
  completeFlow(flowId: string) {
    return api.put(`/learning-flows/${flowId}/complete`)
  },
  
  // 放弃流程
  abandonFlow(flowId: string) {
    return api.put(`/learning-flows/${flowId}/abandon`)
  },
  
  // 获取学生的所有活跃流程
  getActiveFlows(studentId: string) {
    return api.get(`/students/${studentId}/active-flows`)
  },
}
