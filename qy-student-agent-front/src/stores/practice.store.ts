import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export interface PracticeProblem {
  id: number
  question: string
  type: 'choice' | 'fill' | 'solve'
  difficulty: number
  options?: string[]
  answer: string
  hints: string[]
  explanation?: string
}

export interface Flashcard {
  id: number
  front: string
  back: string
  category: string
  difficulty: number
  mastered?: boolean
}

export const usePracticeStore = defineStore('practice', () => {
  const currentProblems = ref<PracticeProblem[]>([])
  const currentIndex = ref(0)
  const answers = ref<Map<number, string>>(new Map())
  const results = ref<Map<number, any>>(new Map())
  
  const flashcards = ref<Flashcard[]>([])
  const currentCardIndex = ref(0)
  const masteredCards = ref<Set<number>>(new Set())
  
  const isPracticing = ref(false)
  const isReviewing = ref(false)

  const currentProblem = computed(() => {
    if (currentProblems.value.length === 0) return null
    return currentProblems.value[currentIndex.value]
  })

  const currentFlashcard = computed(() => {
    if (flashcards.value.length === 0) return null
    return flashcards.value[currentCardIndex.value]
  })

  const progress = computed(() => {
    if (currentProblems.value.length === 0) return 0
    return ((currentIndex.value + 1) / currentProblems.value.length) * 100
  })

  const setProblems = (problems: PracticeProblem[]) => {
    currentProblems.value = problems
    currentIndex.value = 0
    answers.value.clear()
    results.value.clear()
    isPracticing.value = true
  }

  const submitAnswer = (problemIndex: number, answer: string) => {
    answers.value.set(problemIndex, answer)
  }

  const setProblemResult = (problemIndex: number, result: any) => {
    results.value.set(problemIndex, result)
  }

  const nextProblem = () => {
    if (currentIndex.value < currentProblems.value.length - 1) {
      currentIndex.value++
    }
  }

  const prevProblem = () => {
    if (currentIndex.value > 0) {
      currentIndex.value--
    }
  }

  const setFlashcards = (cards: Flashcard[]) => {
    flashcards.value = cards
    currentCardIndex.value = 0
    masteredCards.value.clear()
    isReviewing.value = true
  }

  const markCardMastered = (cardId: number) => {
    masteredCards.value.add(cardId)
  }

  const nextCard = () => {
    if (currentCardIndex.value < flashcards.value.length - 1) {
      currentCardIndex.value++
    }
  }

  const prevCard = () => {
    if (currentCardIndex.value > 0) {
      currentCardIndex.value--
    }
  }

  const finishPractice = () => {
    isPracticing.value = false
  }

  const finishReview = () => {
    isReviewing.value = false
  }

  const reset = () => {
    currentProblems.value = []
    currentIndex.value = 0
    answers.value.clear()
    results.value.clear()
    isPracticing.value = false
    
    flashcards.value = []
    currentCardIndex.value = 0
    masteredCards.value.clear()
    isReviewing.value = false
  }

  return {
    currentProblems,
    currentIndex,
    answers,
    results,
    flashcards,
    currentCardIndex,
    masteredCards,
    isPracticing,
    isReviewing,
    currentProblem,
    currentFlashcard,
    progress,
    setProblems,
    submitAnswer,
    setProblemResult,
    nextProblem,
    prevProblem,
    setFlashcards,
    markCardMastered,
    nextCard,
    prevCard,
    finishPractice,
    finishReview,
    reset
  }
})
