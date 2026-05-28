import api from './index'

export const toolsApi = {
  // 概念讲解
  explainConcept(concept: string, level: string, forceRefresh?: boolean) {
    return api.post('/tools/explain', { concept, level, forceRefresh })
  },
  
  // 科目识别
  detectSubject(concept: string) {
    return api.post('/tools/detect-subject', { concept })
  },
  
  // 保存学习记录
  saveLearningRecord(data: {
    studentId: string;
    topic: string;
    subject?: string;
    duration?: number;
    phase?: string;
    score?: number;
    notes?: string;
  }) {
    return api.post('/tools/learning-record', data)
  },
  
  // 生成练习题
  generatePractice(topic: string, difficulty: number, count: number, forceRefresh?: boolean) {
    return api.post('/tools/practice', { topic, difficulty, count, forceRefresh })
  },
  
  // 生成测试
  generateTest(topics: string[], difficulty: number, count: number, subjects?: string[]) {
    return api.post('/tools/test', { topics, difficulty, count, subjects })
  },
  
  // 批改作业
  gradeAssignment(question: string, studentAnswer: string, correctAnswer: string, questionType?: string) {
    return api.post('/tools/grade', { question, studentAnswer, correctAnswer, questionType })
  },
  
  // 提供提示
  provideHint(problem: string, hintLevel: number) {
    return api.post('/tools/hint', { problem, hintLevel })
  },
  
  // 创建思维导图
  createMindMap(topic: string, depth: number, forceRefresh?: boolean) {
    return api.post('/tools/mindmap', { topic, depth, forceRefresh })
  },
  
  // 创建抽认卡
  createFlashcards(topic: string, count: number, forceRefresh?: boolean) {
    return api.post('/tools/flashcards', { topic, count, forceRefresh })
  },
  
  // 推荐学习路径
  recommendPath(studentId: string, goal: string, timeFrame: string, options?: {
    focusSubjects?: string[];
    weakConcepts?: any[];
    autoGenerate?: boolean;
    forceRefresh?: boolean;
  }) {
    return api.post('/tools/recommend', { studentId, goal, timeFrame, ...options })
  },

  // 提交答题记录
  submitTestAnswers(data: {
    studentId: string;
    testType?: string;
    topic: string;
    answers: Array<{
      question: string;
      questionType?: string;
      studentAnswer: string;
      correctAnswer: string;
      isCorrect: boolean;
      score?: number;
      maxScore?: number;
      difficulty?: number;
      timeSpent?: number;
    }>;
  }) {
    return api.post('/tools/submit-test-answers', data)
  }
}

// 学生相关 API（科目相关）
export const studentApi = {
  // 获取已学主题
  getLearnedTopics(studentId: string) {
    return api.get(`/students/${studentId}/learned-topics`)
  },
  
  // 获取薄弱概念
  getWeakConcepts(studentId: string) {
    return api.get(`/students/${studentId}/weak-concepts`)
  },
  
  // 获取待复习概念
  getDueReviewConcepts(studentId: string) {
    return api.get(`/students/${studentId}/due-reviews`)
  },
  
  // 获取科目统计
  getSubjectStats(studentId: string) {
    return api.get(`/students/${studentId}/subject-stats`)
  },

  // 获取答题统计
  getTestStats(studentId: string) {
    return api.get(`/students/${studentId}/test-stats`)
  }
}

