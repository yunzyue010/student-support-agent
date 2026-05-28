import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export interface TestQuestion {
  id: number
  question: string
  type: 'choice' | 'fill' | 'solve'
  difficulty: number
  options?: string[]
  answer: string
  explanation?: string
}

export const useTestStore = defineStore('test', () => {
  const currentQuestions = ref<TestQuestion[]>([])
  const currentIndex = ref(0)
  const answers = ref<Map<number, string>>(new Map())
  const results = ref<Map<number, any>>(new Map())
  
  const isTesting = ref(false)

  const currentQuestion = computed(() => {
    if (currentQuestions.value.length === 0) return null
    return currentQuestions.value[currentIndex.value]
  })

  const progress = computed(() => {
    if (currentQuestions.value.length === 0) return 0
    return ((currentIndex.value + 1) / currentQuestions.value.length) * 100
  })

  const setQuestions = (questions: TestQuestion[]) => {
    currentQuestions.value = questions
    currentIndex.value = 0
    answers.value.clear()
    results.value.clear()
    isTesting.value = true
  }

  const submitAnswer = (questionIndex: number, answer: string) => {
    answers.value.set(questionIndex, answer)
  }

  const setQuestionResult = (questionIndex: number, result: any) => {
    results.value.set(questionIndex, result)
  }

  const nextQuestion = () => {
    if (currentIndex.value < currentQuestions.value.length - 1) {
      currentIndex.value++
    }
  }

  const prevQuestion = () => {
    if (currentIndex.value > 0) {
      currentIndex.value--
    }
  }

  const finishTest = () => {
    isTesting.value = false
  }

  const reset = () => {
    currentQuestions.value = []
    currentIndex.value = 0
    answers.value.clear()
    results.value.clear()
    isTesting.value = false
  }

  return {
    currentQuestions,
    currentIndex,
    answers,
    results,
    isTesting,
    currentQuestion,
    progress,
    setQuestions,
    submitAnswer,
    setQuestionResult,
    nextQuestion,
    prevQuestion,
    finishTest,
    reset
  }
})