import { defineStore } from 'pinia'
import { ref } from 'vue'

export interface AffectiveState {
  frustration: number
  confidence: number
  motivation: number
  engagement: number
}

export interface LearningSession {
  sessionId: string
  studentId: string
  topic: string
  currentPhase: string
  progress: {
    conceptsCovered: string[]
    problemsCompleted: number
    accuracy: number
    timeSpent: number
    engagement: number
  }
  affectiveState: AffectiveState
  messages: any[]
  startedAt: string
  lastActivityAt: string
  completedAt?: string
}

export const useLearningStore = defineStore('learning', () => {
  const currentSession = ref<LearningSession | null>(null)
  const todayLearningMinutes = ref(0)
  const isLearning = ref(false)

  const updateAffectiveState = (state: Partial<AffectiveState>) => {
    if (currentSession.value) {
      currentSession.value.affectiveState = {
        ...currentSession.value.affectiveState,
        ...state
      }
    }
  }

  const updateProgress = (progress: Partial<LearningSession['progress']>) => {
    if (currentSession.value) {
      currentSession.value.progress = {
        ...currentSession.value.progress,
        ...progress
      }
    }
  }

  const startSession = (session: LearningSession) => {
    currentSession.value = session
    isLearning.value = true
  }

  const endSession = () => {
    if (currentSession.value) {
      currentSession.value.completedAt = new Date().toISOString()
    }
    isLearning.value = false
  }

  const setTodayLearningMinutes = (minutes: number) => {
    todayLearningMinutes.value = minutes
  }

  const clearSession = () => {
    currentSession.value = null
    isLearning.value = false
  }

  return {
    currentSession,
    todayLearningMinutes,
    isLearning,
    updateAffectiveState,
    updateProgress,
    startSession,
    endSession,
    setTodayLearningMinutes,
    clearSession
  }
})
