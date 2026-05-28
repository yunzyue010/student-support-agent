import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { message } from 'ant-design-vue'
import { studentApi } from '@/api/student.api'

export interface PhaseProgress {
  completed: boolean
  progress: number
  lastAccessedAt: string
  data?: any // 存储各阶段的特定数据
}

export interface LearningFlow {
  flowId: string
  studentId: string
  topic: string
  subject: string
  currentPhase: 'learn' | 'practice' | 'test' | 'completed'
  phaseProgress: {
    learn: PhaseProgress
    practice: PhaseProgress
    test: PhaseProgress
  }
  startedAt: string
  lastAccessedAt: string
  completedAt?: string
}

export const useLearningFlowStore = defineStore('learningFlow', () => {
  const activeFlows = ref<LearningFlow[]>([])
  const currentFlow = ref<LearningFlow | null>(null)
  const loading = ref(false)

  // 计算未完成流程
  const unfinishedFlows = computed(() => {
    return activeFlows.value.filter(f => f.currentPhase !== 'completed')
  })

  // 计算整体进度
  const overallProgress = computed(() => {
    if (!currentFlow.value) return 0
    const { learn, practice, test } = currentFlow.value.phaseProgress
    return Math.round((learn.progress + practice.progress + test.progress) / 3)
  })

  // 获取当前阶段标签
  const currentPhaseLabel = computed(() => {
    if (!currentFlow.value) return ''
    const labels = {
      learn: '概念学习',
      practice: '练习',
      test: '测试',
      completed: '已完成'
    }
    return labels[currentFlow.value.currentPhase]
  })

  // 创建或恢复流程
  const startOrResumeFlow = async (studentId: string, topic: string, subject: string) => {
    loading.value = true
    try {
      // 先尝试从后端获取未完成流程
      const response: any = await studentApi.getUnfinishedFlow(studentId, topic)
      
      if (response.success && response.data) {
        // 恢复已有流程
        const existingFlow = response.data
        currentFlow.value = existingFlow
        
        // 更新本地缓存
        const localIndex = activeFlows.value.findIndex(f => f.flowId === existingFlow.flowId)
        if (localIndex >= 0) {
          activeFlows.value[localIndex] = existingFlow
        } else {
          activeFlows.value.push(existingFlow)
        }
        
        message.info(`📚 恢复学习流程：${topic}（${currentPhaseLabel.value}）`)
        return existingFlow
      }
      
      // 创建新流程
      const newFlowResponse: any = await studentApi.createLearningFlow({
        studentId,
        topic,
        subject
      })
      
      if (newFlowResponse.success) {
        const newFlow = newFlowResponse.data
        currentFlow.value = newFlow
        activeFlows.value.push(newFlow)
        message.success(`✨ 开始新的学习流程：${topic}`)
        return newFlow
      }
      
      throw new Error('创建流程失败')
    } catch (error: any) {
      console.error('创建/恢复流程失败:', error)
      message.error('流程初始化失败')
      throw error
    } finally {
      loading.value = false
    }
  }

  // 从 flowId 恢复流程
  const restoreFlow = async (flowId: string) => {
    loading.value = true
    try {
      const response: any = await studentApi.getLearningFlow(flowId)
      
      if (response.success && response.data) {
        currentFlow.value = response.data
        
        const localIndex = activeFlows.value.findIndex(f => f.flowId === flowId)
        if (localIndex >= 0) {
          activeFlows.value[localIndex] = response.data
        } else {
          activeFlows.value.push(response.data)
        }
        
        return response.data
      }
      
      throw new Error('流程不存在')
    } catch (error: any) {
      console.error('恢复流程失败:', error)
      message.error('流程恢复失败')
      throw error
    } finally {
      loading.value = false
    }
  }

  // 更新阶段进度
  const updatePhaseProgress = async (phase: 'learn' | 'practice' | 'test', progress: number, data?: any) => {
    if (!currentFlow.value) return
    
    currentFlow.value.phaseProgress[phase] = {
      completed: progress >= 100,
      progress,
      lastAccessedAt: new Date().toISOString(),
      data: data || currentFlow.value.phaseProgress[phase].data
    }
    
    currentFlow.value.lastAccessedAt = new Date().toISOString()
    
    // 同步到后端
    try {
      await studentApi.updateFlowProgress(currentFlow.value.flowId, {
        phase,
        progress,
        data
      })
    } catch (error) {
      console.error('同步进度失败:', error)
    }
  }

  // 进入下一阶段
  const advanceToNextPhase = async () => {
    if (!currentFlow.value) return
    
    // 已完成流程不能再前进
    if (currentFlow.value.currentPhase === 'completed') {
      message.info('该学习流程已完成')
      return
    }
    
    const phases: Array<'learn' | 'practice' | 'test'> = ['learn', 'practice', 'test']
    const currentIndex = phases.indexOf(currentFlow.value.currentPhase)
    
    if (currentIndex < phases.length - 1) {
      currentFlow.value.currentPhase = phases[currentIndex + 1]
      currentFlow.value.lastAccessedAt = new Date().toISOString()
      
      // 同步到后端
      try {
        await studentApi.updateFlowPhase(currentFlow.value.flowId, {
          currentPhase: currentFlow.value.currentPhase
        })
      } catch (error) {
        console.error('同步阶段失败:', error)
      }
      
      const labels = { learn: '概念学习', practice: '练习', test: '测试' }
      message.success(`🎯 进入下一阶段：${labels[currentFlow.value.currentPhase]}`)
    } else {
      currentFlow.value.currentPhase = 'completed'
      currentFlow.value.completedAt = new Date().toISOString()
      
      // 同步到后端
      try {
        await studentApi.completeFlow(currentFlow.value.flowId)
        message.success('🎉 恭喜！已完成完整学习流程')
      } catch (error) {
        console.error('完成流程同步失败:', error)
      }
    }
  }

  // 跳转到指定阶段
  const jumpToPhase = async (phase: 'learn' | 'practice' | 'test') => {
    if (!currentFlow.value) return
    
    currentFlow.value.currentPhase = phase
    currentFlow.value.lastAccessedAt = new Date().toISOString()
    
    try {
      await studentApi.updateFlowPhase(currentFlow.value.flowId, {
        currentPhase: phase
      })
    } catch (error) {
      console.error('跳转阶段失败:', error)
    }
  }

  // 放弃流程
  const abandonFlow = async (flowId: string) => {
    try {
      await studentApi.abandonFlow(flowId)
      
      const index = activeFlows.value.findIndex(f => f.flowId === flowId)
      if (index >= 0) {
        activeFlows.value.splice(index, 1)
      }
      
      if (currentFlow.value?.flowId === flowId) {
        currentFlow.value = null
      }
      
      message.success('已放弃该学习流程')
    } catch (error: any) {
      console.error('放弃流程失败:', error)
      message.error('操作失败')
    }
  }

  // 加载学生的所有活跃流程
  const loadActiveFlows = async (studentId: string) => {
    loading.value = true
    try {
      const response: any = await studentApi.getActiveFlows(studentId)
      
      if (response.success) {
        activeFlows.value = response.data || []
      }
    } catch (error) {
      console.error('加载活跃流程失败:', error)
    } finally {
      loading.value = false
    }
  }

  // 清除当前流程
  const clearCurrentFlow = () => {
    currentFlow.value = null
  }

  return {
    activeFlows,
    currentFlow,
    loading,
    unfinishedFlows,
    overallProgress,
    currentPhaseLabel,
    startOrResumeFlow,
    restoreFlow,
    updatePhaseProgress,
    advanceToNextPhase,
    jumpToPhase,
    abandonFlow,
    loadActiveFlows,
    clearCurrentFlow
  }
})
