import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { studentApi } from '@/api/student.api'

// 默认匿名用户
const CURRENT_STUDENT_ID = 'anonymous'

export interface Concept {
  conceptName: string
  masteryLevel: number
  lastReviewed: string
  commonMistakes: string[]
  relatedConcepts: string[]
  timesPracticed: number
  timesCorrect: number
}

export interface KnowledgeGraph {
  studentId: string
  name: string
  level: string
  concepts: Record<string, Concept>
  learningHistory: any[]
  preferences: {
    preferredLearningStyle: string
    bestTimeOfDay: string
    attentionSpanMinutes: number
    motivationFactors: string[]
    preferredDifficulty: number
  }
  longTermMemory: {
    strengths: string[]
    weaknesses: string[]
    breakthroughMoments: string[]
    persistentChallenges: string[]
    achievements: string[]
  }
  statistics: {
    totalSessions: number
    totalLearningMinutes: number
    averageScore: number
    streakDays: number
    lastActiveDate: string
  }
}

export const useStudentStore = defineStore('student', () => {
  const currentStudent = ref<KnowledgeGraph | null>(null)
  const students = ref<any[]>([])
  const loading = ref(false)

  const weakConcepts = computed(() => {
    if (!currentStudent.value) return []
    return Object.values(currentStudent.value.concepts)
      .filter(c => c.masteryLevel < 50)
      .map(c => c.conceptName)
  })

  const strongConcepts = computed(() => {
    if (!currentStudent.value) return []
    return Object.values(currentStudent.value.concepts)
      .filter(c => c.masteryLevel >= 80)
      .map(c => c.conceptName)
  })

  const loadStudents = async () => {
    loading.value = true
    try {
      const response: any = await studentApi.getStudents()
      students.value = response.data || []
    } catch (error) {
      console.error('加载学生列表失败:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  // 加载当前学生（匿名用户）数据
  const loadCurrentStudent = async () => {
    return await loadStudentDetail(CURRENT_STUDENT_ID)
  }

  const loadStudentDetail = async (studentId: string) => {
    loading.value = true
    try {
      const response: any = await studentApi.getStudent(studentId)
      currentStudent.value = response.data
      return response.data
    } catch (error) {
      console.error('加载学生详情失败:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  const setCurrentStudent = (student: KnowledgeGraph) => {
    currentStudent.value = student
  }

  const clearCurrentStudent = () => {
    currentStudent.value = null
  }

  return {
    currentStudent,
    students,
    loading,
    weakConcepts,
    strongConcepts,
    loadStudents,
    loadCurrentStudent,
    loadStudentDetail,
    setCurrentStudent,
    clearCurrentStudent
  }
})
