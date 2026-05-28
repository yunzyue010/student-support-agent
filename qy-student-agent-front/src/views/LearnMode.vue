<template>
  <div class="learn-mode-container">
    <a-page-header
      @back="goBack"
      :sub-title="concept ? `正在学习: ${concept}` : '请输入要学习的概念'"
    >
      <template #title>
        <span><BookOutlined style="margin-right: 8px" />概念学习</span>
      </template>
      <template #extra>
        <a-space>
          <a-tag color="blue">{{ studentLevel }}</a-tag>
          <a-progress 
            :percent="learningProgress" 
            :status="learningProgress === 100 ? 'success' : 'active'"
            style="width: 200px"
          />
        </a-space>
      </template>
    </a-page-header>

    <!-- 概念输入框 -->
    <a-card v-if="!concept && !isProcessing" style="margin-top: 24px">
      <template #title>
        <span><SearchOutlined style="margin-right: 8px" />输入概念</span>
      </template>
      
      <!-- 科目选择 -->
      <a-form layout="vertical" style="margin-bottom: 16px">
        <a-form-item label="科目分类">
          <a-radio-group v-model:value="selectedSubject" button-style="solid">
            <a-radio-button value="math">📐 数学</a-radio-button>
            <a-radio-button value="physics">⚡ 物理</a-radio-button>
            <a-radio-button value="chemistry">🧪 化学</a-radio-button>
            <a-radio-button value="english">📖 英语</a-radio-button>
            <a-radio-button value="auto">🤖 自动识别</a-radio-button>
          </a-radio-group>
        </a-form-item>
      </a-form>
      
      <a-input-search
        v-model:value="inputConcept"
        placeholder="请输入要学习的概念，例如：函数、牛顿定律..."
        enter-button="开始学习"
        size="large"
        @search="handleSearch"
        :loading="isProcessing"
      />
      
      <!-- 最近学习的概念（按科目分组） -->
      <a-divider>最近学习</a-divider>
      <a-space wrap>
        <a-tag 
          v-for="topic in recentTopics" 
          :key="topic.name"
          :color="getSubjectColor(topic.subject)"
          @click="quickLearn(topic.name)"
          style="cursor: pointer"
        >
          {{ getSubjectIcon(topic.subject) }} {{ topic.name }}
          <span v-if="topic.masteryLevel > 0">({{ topic.masteryLevel }}%)</span>
        </a-tag>
        <a-empty v-if="recentTopics.length === 0" description="还没有学习记录" :image="simpleImage" />
      </a-space>
    </a-card>

    <!-- 加载中状态面板 -->
    <AiLoadingPanel
      v-else-if="isProcessing"
      :title="`正在准备: ${concept}`"
      :steps="processingSteps"
      :current-step="currentProcessingStep"
      hint-text="AI 正在为你组织概念讲解，请稍候..."
      :is-complete="currentProcessingStep === 3"
      :show-streaming-questions="currentProcessingStep === 2 && explanationContent.length > 0"
      :generated-questions="streamingContent"
    />

    <a-row v-else-if="concept" :gutter="24" style="margin-top: 24px">
      <!-- 左侧: 概念讲解 -->
      <a-col :span="16">
        <a-card :loading="loading">
          <template #title>
            <span><ReadOutlined style="margin-right: 8px" />概念讲解</span>
          </template>
          <template #extra>
            <a-tag v-if="isFromCache" color="green">⚡ 缓存加载</a-tag>
            <a-button 
              v-if="explanationContent" 
              size="small" 
              @click="refreshExplanation"
              :loading="loading"
            >
              <ReloadOutlined style="margin-right: 4px" />重新生成
            </a-button>
          </template>
          <div v-if="explanationContent" class="explanation-content" v-html="renderedContent"></div>
          <a-empty v-else description="暂无内容">
            <template #image>
              <div style="font-size: 64px; color: #d9d9d9;">📚</div>
            </template>
            <a-button type="primary" @click="loadExplanation" :loading="loading">
              重新加载
            </a-button>
          </a-empty>
          
          <a-divider />
          
          <a-space wrap>
            <a-button @click="loadMoreExamples" :loading="loadingExamples">
              <BulbOutlined style="margin-right: 4px" />给我更多例子
            </a-button>
            <a-button @click="generateMindMap" :loading="loadingMindMap">
              <AimOutlined style="margin-right: 4px" />创建思维导图
            </a-button>
            <a-button type="primary" @click="goToPractice">
              <ExperimentOutlined style="margin-right: 4px" />我要练习
            </a-button>
          </a-space>
        </a-card>

        <a-card v-if="mindMapData" style="margin-top: 16px">
          <template #title>
            <span><AimOutlined style="margin-right: 8px" />思维导图</span>
          </template>
          <template #extra>
            <a-tag v-if="isMindMapFromCache" color="green">⚡ 缓存加载</a-tag>
          </template>
          <MindMapViewer :data="mindMapData" />
        </a-card>
      </a-col>

      <!-- 右侧: 学习辅助 -->
      <a-col :span="8">
        <a-card>
          <template #title>
            <span><AimOutlined style="margin-right: 8px" />学习信息</span>
          </template>
          <a-descriptions :column="1" size="small">
            <a-descriptions-item label="概念">{{ concept }}</a-descriptions-item>
            <a-descriptions-item label="难度">
              <a-rate :value="difficulty" disabled :count="5" />
            </a-descriptions-item>
            <a-descriptions-item label="预计时长">{{ estimatedTime }} 分钟</a-descriptions-item>
            <a-descriptions-item label="学习阶段">
              <a-tag color="green">{{ currentPhase }}</a-tag>
            </a-descriptions-item>
          </a-descriptions>
        </a-card>

        <a-card style="margin-top: 16px">
          <template #title>
            <span><MessageOutlined style="margin-right: 8px" />相关概念</span>
          </template>
          <a-tag v-for="related in relatedConcepts" :key="related" style="margin: 4px">
            {{ related }}
          </a-tag>
          <a-empty v-if="relatedConcepts.length === 0" description="暂无" :image="simpleImage" />
        </a-card>

        <LearningStatusBar :student-id="studentId" style="margin-top: 16px" />
      </a-col>
    </a-row>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import { Empty } from 'ant-design-vue'
import { marked } from 'marked'
import { toolsApi, studentApi } from '@/api/tools.api'
import { useStudentStore } from '@/stores/student.store'
import { useLearningFlowStore } from '@/stores/learning-flow.store'
import LearningStatusBar from '@/components/LearningStatusBar.vue'
import MindMapViewer from '@/components/MindMapViewer.vue'
import AiLoadingPanel from '@/components/AiLoadingPanel.vue'
import { 
  BookOutlined, 
  ReadOutlined, 
  BulbOutlined, 
  ExperimentOutlined,
  AimOutlined,
  MessageOutlined,
  SearchOutlined,
  ReloadOutlined
} from '@ant-design/icons-vue'

const route = useRoute()
const router = useRouter()
const studentStore = useStudentStore()
const learningFlowStore = useLearningFlowStore()

// 默认匿名用户
const CURRENT_STUDENT_ID = 'anonymous'
const studentId = CURRENT_STUDENT_ID
const concept = ref(route.query.concept as string || '')
const inputConcept = ref('')
const studentLevel = ref('高中')
const selectedSubject = ref('auto')  // 默认自动识别

const loading = ref(false)
const loadingExamples = ref(false)
const loadingMindMap = ref(false)

// 处理中状态（从输入到内容加载完成的全流程）
const isProcessing = ref(false)
const currentProcessingStep = ref(0)
const processingSteps = [
  '识别科目分类...',
  '创建学习流程...',
  'AI 正在生成概念讲解...',
  '整理学习内容...',
]

// 流式展示的内容
const streamingContent = ref<any[]>([])

const explanationContent = ref('')
const mindMapData = ref(null)
const isFromCache = ref(false)
const isMindMapFromCache = ref(false)

const recentTopics = ref<any[]>([])

const difficulty = computed(() => {
  return studentStore.currentStudent?.preferences?.preferredDifficulty || 3
})

const estimatedTime = computed(() => {
  return studentStore.currentStudent?.preferences?.attentionSpanMinutes || 25
})

const currentPhase = ref('概念引入')
const learningProgress = ref(0)

const relatedConcepts = computed(() => {
  if (!studentStore.currentStudent?.concepts) return []
  const conceptData = studentStore.currentStudent.concepts[concept.value]
  return conceptData?.relatedConcepts || []
})

const renderedContent = computed(() => {
  return marked(explanationContent.value)
})

const simpleImage = Empty.PRESENTED_IMAGE_SIMPLE

onMounted(async () => {
  await studentStore.loadStudentDetail(studentId)
  if (studentStore.currentStudent) {
    studentLevel.value = studentStore.currentStudent.level
  }
  
  // 加载最近学习的主题
  await loadRecentTopics()
  
  // 加载未完成的学习流程
  await learningFlowStore.loadActiveFlows(studentId)
  
  if (concept.value) {
    // 如果有流程ID，尝试恢复
    const flowId = route.query.flowId as string
    if (flowId) {
      await learningFlowStore.restoreFlow(flowId)
    }
    await loadExplanation()
  }
})

const loadRecentTopics = async () => {
  try {
    const response: any = await studentApi.getLearnedTopics(studentId)
    if (response.success) {
      recentTopics.value = response.data || []
    }
  } catch (error) {
    console.error('加载最近主题失败:', error)
  }
}

const getSubjectColor = (subject: string): string => {
  const colors: Record<string, string> = {
    math: 'blue',
    physics: 'green',
    chemistry: 'orange',
    english: 'purple',
    general: 'default'
  }
  return colors[subject] || 'default'
}

const getSubjectIcon = (subject: string): string => {
  const icons: Record<string, string> = {
    math: '📐',
    physics: '⚡',
    chemistry: '🧪',
    english: '📖',
    general: '📚'
  }
  return icons[subject] || '📚'
}

const getSubjectName = (subject: string): string => {
  const names: Record<string, string> = {
    math: '数学',
    physics: '物理',
    chemistry: '化学',
    english: '英语',
    general: '综合'
  }
  return names[subject] || '综合'
}

const quickLearn = (topicName: string) => {
  inputConcept.value = topicName
  handleSearch(topicName)
}

const handleSearch = async (value: string) => {
  if (!value.trim()) {
    message.warning('请输入要学习的概念')
    return
  }
  
  concept.value = value.trim()
  inputConcept.value = ''
  
  // 进入加载状态
  isProcessing.value = true
  currentProcessingStep.value = 0
  
  try {
    let subject = selectedSubject.value
    
    // 步骤1: 科目识别
    currentProcessingStep.value = 0
    if (subject === 'auto') {
      try {
        const detectResponse: any = await toolsApi.detectSubject(value.trim())
        if (detectResponse.success) {
          subject = detectResponse.data.subject || 'general'
          message.info(`自动识别科目: ${getSubjectName(subject)}`)
        }
      } catch (error) {
        console.warn('科目识别失败，使用默认值:', error)
        subject = 'general'
      }
    }
    
    // 步骤2: 创建学习流程
    currentProcessingStep.value = 1
    await learningFlowStore.startOrResumeFlow(studentId, value.trim(), subject)
    
    // 步骤3: 加载概念讲解（AI 生成中）
    currentProcessingStep.value = 2
    await loadExplanation(subject)
    
    // 步骤4: 整理完成
    currentProcessingStep.value = 3
    // 短暂延迟让用户看到完成状态
    await new Promise(resolve => setTimeout(resolve, 500))
  } catch (error) {
    message.error('加载失败，请重试')
  } finally {
    isProcessing.value = false
    // 清空流式展示的内容
    streamingContent.value = []
  }
  
  // 更新URL
  router.replace({
    query: { ...route.query, concept: concept.value, flowId: learningFlowStore.currentFlow?.flowId }
  })
}

const loadExplanation = async (subject?: string, forceRefresh = false) => {
  if (!concept.value) {
    message.warning('请先输入要学习的概念')
    return
  }
  
  loading.value = true
  try {
    console.log('开始加载概念讲解:', concept.value, '学生级别:', studentLevel.value, '科目:', subject, '强制刷新:', forceRefresh)
    const response: any = await toolsApi.explainConcept(concept.value, studentLevel.value, forceRefresh)
    console.log('API响应:', response)
    
    if (response.success) {
      const data = response.data
      console.log('概念数据:', data, '缓存命中:', response.cached)
      
      // 流式展示讲解内容
      streamingContent.value = []
      explanationContent.value = formatExplanation(data)
      
      // 逐段显示内容
      const sections = explanationContent.value.split('\n\n')
      for (let i = 0; i < sections.length; i++) {
        streamingContent.value.push({
          id: i,
          question: sections[i].substring(0, 100) + (sections[i].length > 100 ? '...' : ''),
          type: 'concept'
        })
        // 每段间隔 200ms 显示
        await new Promise(resolve => setTimeout(resolve, 200))
      }
      
      isFromCache.value = response.cached === true
      learningProgress.value = 30 // 更新学习进度
      
      // 更新流程进度
      if (learningFlowStore.currentFlow) {
        learningFlowStore.updatePhaseProgress('learn', 30, {
          explanationLoaded: true
        })
      }
      
      if (response.cached) {
        message.success('从缓存加载概念讲解')
      } else {
        message.success('概念讲解加载成功')
      }
    } else {
      message.error('加载概念讲解失败：' + (response.error || '未知错误'))
    }
  } catch (error: any) {
    console.error('加载概念讲解失败:', error)
    message.error('加载概念讲解失败：' + (error.message || '网络错误'))
  } finally {
    loading.value = false
  }
}

const refreshExplanation = async () => {
  message.info('正在重新生成讲解内容...')
  await loadExplanation(undefined, true)
}

const formatExplanation = (data: any): string => {
  let content = ''
  if (data.explanation) {
    content += `## 解释\n\n${data.explanation}\n\n`
  }
  if (data.analogy) {
    content += `### 💡 类比\n\n${data.analogy}\n\n`
  }
  if (data.examples && data.examples.length > 0) {
    content += `### 📝 例子\n\n`
    data.examples.forEach((ex: string, i: number) => {
      content += `${i + 1}. ${ex}\n`
    })
    content += '\n'
  }
  if (data.keyPoints && data.keyPoints.length > 0) {
    content += `### 🔑 要点\n\n`
    data.keyPoints.forEach((point: string) => {
      content += `- ${point}\n`
    })
    content += '\n'
  }
  if (data.checkQuestion) {
    content += `### ❓ 思考题\n\n${data.checkQuestion}\n`
  }
  return content
}

const loadMoreExamples = async () => {
  if (!concept.value) {
    message.warning('请先输入要学习的概念')
    return
  }
  
  loadingExamples.value = true
  try {
    console.log('加载更多例子:', concept.value)
    const response: any = await toolsApi.explainConcept(concept.value, studentLevel.value)
    if (response.success) {
      const additionalContent = '\n\n### 💡 更多例子\n\n' + response.data.examples?.join('\n\n') || response.data.explanation
      explanationContent.value += additionalContent
      message.success('已加载更多例子')
      learningProgress.value = Math.min(learningProgress.value + 10, 100)
    } else {
      message.error('加载失败：' + (response.error || '未知错误'))
    }
  } catch (error: any) {
    console.error('加载例子失败:', error)
    message.error('加载失败：' + (error.message || '网络错误'))
  } finally {
    loadingExamples.value = false
  }
}

const generateMindMap = async () => {
  if (!concept.value) {
    message.warning('请先输入要学习的概念')
    return
  }
  
  loadingMindMap.value = true
  try {
    console.log('生成思维导图:', concept.value)
    const response: any = await toolsApi.createMindMap(concept.value, 3)
    if (response.success) {
      mindMapData.value = response.data.mindMap
      isMindMapFromCache.value = response.cached === true
      message.success(response.cached ? '思维导图从缓存加载' : '思维导图已生成')
      learningProgress.value = Math.min(learningProgress.value + 15, 100)
    } else {
      message.error('生成失败：' + (response.error || '未知错误'))
    }
  } catch (error: any) {
    console.error('生成思维导图失败:', error)
    message.error('生成失败：' + (error.message || '网络错误'))
  } finally {
    loadingMindMap.value = false
  }
}

const goToPractice = () => {
  if (!learningFlowStore.currentFlow) {
    message.warning('请先开始学习流程')
    return
  }
  
  // 标记学习阶段完成
  learningFlowStore.updatePhaseProgress('learn', 100, {
    explanationContent: explanationContent.value,
    mindMapData: mindMapData.value
  })
  learningFlowStore.advanceToNextPhase()
  
  router.push(`/practice?topic=${concept.value}&flowId=${learningFlowStore.currentFlow.flowId}&subject=${learningFlowStore.currentFlow.subject}`)
}

const goBack = () => {
  router.back()
}
</script>

<style scoped>
.learn-mode-container {
  padding: 0;
  margin: 0;
  background: #fafafa;
  min-height: 100vh;
}

.explanation-content {
  line-height: 1.8;
  font-size: 16px;
}

.explanation-content :deep(h3) {
  margin-top: 24px;
  margin-bottom: 12px;
  color: #1890ff;
}

.explanation-content :deep(ul) {
  padding-left: 24px;
}
</style>