<template>
  <div class="test-mode-container">
    <a-page-header
      @back="goBack"
      :sub-title="topic ? `主题: ${topic}` : '暂无主题记录'"
    >
      <template #title>
        <span><FileTextOutlined style="margin-right: 8px" />测试模式</span>
      </template>
      <template #extra>
        <a-space>
          <a-tag color="blue">难度: <a-rate :value="difficulty" disabled :count="5" style="font-size: 12px" /></a-tag>
          <a-progress 
            :percent="progress" 
            :status="isCompleted ? 'success' : 'active'"
            style="width: 200px"
          />
        </a-space>
      </template>
    </a-page-header>

    <!-- 测试配置 -->
    <a-card v-if="!isTesting && !isProcessing" style="margin-top: 24px">
      <template #title>
        <span><RocketOutlined style="margin-right: 8px" />测试配置</span>
      </template>
      
      <!-- 来源提示 -->
      <a-alert
        v-if="flowId"
        message="📚 来自学习流程"
        :description="`主题: ${topic} | 已完成概念学习和练习阶段`"
        type="info"
        show-icon
        closable
        style="margin-bottom: 16px"
      />
      
      <!-- 智能推荐提示 -->
      <a-alert
        v-if="testRecommendation && !flowId"
        message="💡 智能推荐"
        :description="testRecommendation"
        type="info"
        show-icon
        closable
        style="margin-bottom: 16px"
      />
      
      <a-form :model="configForm" layout="vertical">
        <!-- 科目选择 -->
        <a-form-item label="测试科目" style="margin-bottom: 16px">
          <a-radio-group v-model:value="configForm.subject" button-style="solid">
            <a-radio-button value="math">📐 数学</a-radio-button>
            <a-radio-button value="physics">⚡ 物理</a-radio-button>
            <a-radio-button value="chemistry">🧪 化学</a-radio-button>
            <a-radio-button value="english">📖 英语</a-radio-button>
            <a-radio-button value="comprehensive">📊 综合测试</a-radio-button>
          </a-radio-group>
        </a-form-item>
        
        <!-- 测试范围 -->
        <a-form-item label="测试范围" style="margin-bottom: 16px">
          <a-select v-model:value="configForm.scope" @change="onScopeChange">
            <a-select-option value="recent">📚 最近学习的内容</a-select-option>
            <a-select-option value="weak">🎯 薄弱概念专项</a-select-option>
            <a-select-option value="review">⏰ 需要复习的内容</a-select-option>
            <a-select-option value="custom">✏️ 自定义主题</a-select-option>
          </a-select>
        </a-form-item>
        
        <!-- 当选择自定义时显示主题输入 -->
        <a-form-item v-if="configForm.scope === 'custom'" label="测试主题">
          <a-select 
            v-model:value="configForm.topic" 
            show-search
            :filter-option="filterTopics"
            placeholder="选择或输入主题"
            style="width: 100%"
            allow-clear
            :not-found-content="allTopicsEmpty ? '暂无历史主题，可直接输入新概念' : '无匹配主题'"
          >
            <!-- 按科目分组显示历史主题 -->
            <template v-if="!allTopicsEmpty">
              <a-select-opt-group 
                v-for="(topics, subject) in allGroupedTopics" 
                :key="subject"
                :label="getSubjectGroupLabel(subject)"
              >
                <a-select-option 
                  v-for="topicItem in topics" 
                  :key="topicItem.name"
                  :value="topicItem.name"
                >
                  {{ topicItem.name }}
                  <a-tag size="small" :color="topicItem.masteryLevel > 60 ? 'green' : 'red'" style="margin-left: 8px">
                    {{ topicItem.masteryLevel }}%
                  </a-tag>
                </a-select-option>
              </a-select-opt-group>
            </template>
          </a-select>
          
          <!-- 空状态友好提示 -->
          <a-alert 
            v-if="allTopicsEmpty && !flowId"
            message=" 暂无学习记录"
            description="你还没有学习过任何概念。可以直接在上方输入新概念开始测试，或者先从「概念学习」开始系统学习。"
            type="info"
            show-icon
            style="margin-top: 8px"
            closable
          />
        </a-form-item>
        
        <!-- 显示选中的主题 -->
        <a-form-item v-else label="测试主题">
          <a-space wrap>
            <a-tag 
              v-for="t in selectedTopics" 
              :key="t"
              closable
              @close="removeTopic(t)"
              :color="getSubjectColorFromTopic(t)"
            >
              {{ t }}
            </a-tag>
            <span v-if="selectedTopics.length === 0" style="color: #999">
              根据测试范围自动选择
            </span>
          </a-space>
        </a-form-item>
        
        <a-row :gutter="16">
          <a-col :span="8">
            <a-form-item label="难度等级">
              <a-rate v-model:value="configForm.difficulty" :count="5" />
            </a-form-item>
          </a-col>
          <a-col :span="8">
            <a-form-item label="题目数量">
              <a-input-number v-model:value="configForm.count" :min="1" :max="20" style="width: 100%" />
            </a-form-item>
          </a-col>
          <a-col :span="8">
            <a-form-item label="测试时长(分钟)">
              <a-input-number v-model:value="configForm.duration" :min="5" :max="120" style="width: 100%" />
            </a-form-item>
          </a-col>
        </a-row>
        
        <a-form-item>
          <a-space>
            <a-button type="primary" size="large" @click="startTest" :loading="loading">
              <RocketOutlined style="margin-right: 4px" />开始测试
            </a-button>
            <a-button size="large" @click="autoSelectTopics" :loading="loadingTopics">
              <ThunderboltOutlined style="margin-right: 4px" />智能选题
            </a-button>
          </a-space>
        </a-form-item>
      </a-form>
    </a-card>

    <!-- AI 生成加载面板 -->
    <AiLoadingPanel
      v-if="isProcessing"
      :title="`正在生成测试题: ${configForm.topic || '综合测试'}`"
      :steps="processingSteps"
      :current-step="currentProcessingStep"
      hint-text="AI 正在为你出题，请稍候..."
      :is-complete="currentProcessingStep === 2"
      :show-streaming-questions="currentProcessingStep === 1"
      :generated-questions="streamingQuestions"
    />

    <!-- 测试进行中 -->
    <a-row v-else-if="isTesting" :gutter="24" style="margin-top: 24px">
      <a-col :span="16">
        <a-card :title="`题目 ${currentIndex + 1} / ${currentQuestions.length}`">
          <template #extra>
            <a-space>
              <a-tag color="red"><ClockCircleOutlined style="margin-right: 4px" />{{ formatTime(remainingTime) }}</a-tag>
              <a-tag :color="getDifficultyColor(currentQuestion?.difficulty || 1)">
                {{ getDifficultyText(currentQuestion?.difficulty || 1) }}
              </a-tag>
            </a-space>
          </template>

          <div v-if="currentQuestion" class="question-content">
            <div class="question-text">
              <h3>{{ currentQuestion.question }}</h3>
            </div>

            <!-- 选择题选项 -->
            <div v-if="currentQuestion.type === 'choice' && currentQuestion.options" class="options">
              <a-radio-group v-model:value="currentAnswer" vertical style="width: 100%">
                <a-radio v-for="(option, index) in currentQuestion.options" :key="index" :value="option" class="option-item">
                  {{ String.fromCharCode(65 + index) }}. {{ option }}
                </a-radio>
              </a-radio-group>
            </div>

            <!-- 填空/解答题输入 -->
            <div v-else class="answer-input">
              <a-textarea
                v-model:value="currentAnswer"
                placeholder="请输入你的答案..."
                :rows="6"
                :disabled="isSubmitted"
              />
            </div>

            <a-divider />

            <!-- 批改结果反馈 -->
            <a-alert
              v-if="isSubmitted && lastResult"
              :type="lastResult.correct ? 'success' : 'error'"
              :message="lastResult.correct ? '回答正确！' : '回答错误'"
              :description="lastResult.feedback"
              show-icon
              closable
              @close="lastResult = null"
              style="margin-bottom: 16px"
            />

            <!-- 正确答案和解析 -->
            <a-card 
              v-if="isSubmitted && currentQuestion?.type === 'choice'" 
              :bordered="false"
              style="background: #f6ffed; margin-bottom: 16px"
            >
              <a-descriptions :column="1" size="small">
                <a-descriptions-item label="正确答案">
                  <a-tag color="green" style="font-size: 14px; padding: 4px 12px">
                    {{ currentQuestion.answer }}
                  </a-tag>
                </a-descriptions-item>
                <a-descriptions-item label="你的答案">
                  <a-tag 
                    :color="lastResult?.correct ? 'green' : 'red'"
                    style="font-size: 14px; padding: 4px 12px"
                  >
                    {{ getUserAnswerLetter() }}
                  </a-tag>
                </a-descriptions-item>
                <a-descriptions-item v-if="currentQuestion.explanation" label="解析">
                  {{ currentQuestion.explanation }}
                </a-descriptions-item>
              </a-descriptions>
            </a-card>

            <a-space wrap>
              <a-button 
                v-if="!isSubmitted" 
                type="primary" 
                @click="submitAnswer"
                :disabled="!currentAnswer"
              >
                <CheckCircleOutlined style="margin-right: 4px" />提交答案
              </a-button>
              <a-button @click="skipQuestion">
                <StepForwardOutlined style="margin-right: 4px" />跳过此题
              </a-button>
              <a-button v-if="isSubmitted && currentIndex < currentQuestions.length - 1" @click="nextQuestion">
                下一题 →
              </a-button>
            </a-space>
          </div>
        </a-card>
      </a-col>

      <a-col :span="8">
        <!-- 答题卡 -->
        <a-card>
          <template #title>
            <span><FileTextOutlined style="margin-right: 8px" />答题卡</span>
          </template>
          <div class="answer-sheet">
            <a-button
              v-for="(_, index) in currentQuestions"
              :key="index"
              :type="getQuestionButtonType(index)"
              size="small"
              @click="jumpToQuestion(index)"
              style="margin: 4px"
            >
              {{ index + 1 }}
            </a-button>
          </div>
        </a-card>

        <!-- 进度统计 -->
        <a-card style="margin-top: 16px">
          <template #title>
            <span><BarChartOutlined style="margin-right: 8px" />进度统计</span>
          </template>
          <a-statistic title="已完成" :value="completedCount" :suffix="`/ ${currentQuestions.length}`" />
          <a-divider style="margin: 12px 0" />
          <a-statistic title="正确率" :value="accuracy" :precision="1" suffix="%" :value-style="{ color: accuracy >= 80 ? '#3f8600' : '#cf1322' }" />
          <a-divider style="margin: 12px 0" />
          <a-statistic title="当前得分" :value="totalScore" suffix="分" />
        </a-card>

        <LearningStatusBar :student-id="studentId" style="margin-top: 16px" />
      </a-col>
    </a-row>

    <!-- 测试完成总结 -->
    <a-modal
      v-model:open="showSummary"
      width="700px"
      :footer="null"
    >
      <template #title>
        <span><TrophyOutlined style="margin-right: 8px" />测试完成!</span>
      </template>
      <a-result status="success" title="测试已完成" :sub-title="`总得分: ${totalScore}分`">
        <template #extra>
          <a-space>
            <a-button type="primary" @click="goToReview">
              <BookOutlined style="margin-right: 4px" />复习错题
            </a-button>
            <a-button @click="restartTest">
              <ReloadOutlined style="margin-right: 4px" />重新测试
            </a-button>
            <a-button @click="goBack">
              返回
            </a-button>
          </a-space>
        </template>
      </a-result>

      <a-card style="margin-top: 16px">
        <template #title>
          <span><BarChartOutlined style="margin-right: 8px" />详细统计</span>
        </template>
        <a-descriptions :column="2" bordered>
          <a-descriptions-item label="总题数">{{ currentQuestions.length }}</a-descriptions-item>
          <a-descriptions-item label="完成题数">{{ completedCount }}</a-descriptions-item>
          <a-descriptions-item label="正确题数">{{ correctCount }}</a-descriptions-item>
          <a-descriptions-item label="正确率">{{ accuracy }}%</a-descriptions-item>
          <a-descriptions-item label="总得分">{{ totalScore }}分</a-descriptions-item>
          <a-descriptions-item label="用时">{{ testTime }}秒</a-descriptions-item>
        </a-descriptions>
      </a-card>
    </a-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import { toolsApi, studentApi } from '@/api/tools.api'
import { useTestStore } from '@/stores/test.store'
import { useStudentStore } from '@/stores/student.store'
import { useLearningFlowStore } from '@/stores/learning-flow.store'
import LearningStatusBar from '@/components/LearningStatusBar.vue'
import AiLoadingPanel from '@/components/AiLoadingPanel.vue'
import { 
  FileTextOutlined,
  RocketOutlined,
  ClockCircleOutlined,
  CheckCircleOutlined,
  StepForwardOutlined,
  BarChartOutlined,
  TrophyOutlined,
  ReloadOutlined,
  BookOutlined,
  ThunderboltOutlined
} from '@ant-design/icons-vue'

const route = useRoute()
const router = useRouter()
const testStore = useTestStore()
const studentStore = useStudentStore()
const learningFlowStore = useLearningFlowStore()

// 默认匿名用户
const CURRENT_STUDENT_ID = 'anonymous'
const studentId = CURRENT_STUDENT_ID
const topic = ref(route.query.topic as string || '')
const flowId = ref(route.query.flowId as string || '')

const loading = ref(false)
const isTesting = ref(false)
const isCompleted = ref(false)
const showSummary = ref(false)

// AI 生成加载状态
const isProcessing = ref(false)
const currentProcessingStep = ref(0)
const processingSteps = [
  '分析测试范围...',
  'AI 正在生成测试题...',
  '整理题目与答案...',
]

// 流式展示的题目列表
const streamingQuestions = ref<any[]>([])

const configForm = ref({
  topic: topic.value,
  subject: 'math' as string,
  scope: 'recent' as string,
  difficulty: 3,
  count: 5,
  duration: 30
})

// 科目相关数据
const selectedTopics = ref<string[]>([])
const recentTopics = ref<any[]>([])
const weakConcepts = ref<any[]>([])
const dueReviews = ref<any[]>([])
const loadingTopics = ref(false)

// 合并所有历史主题为分组格式
const allGroupedTopics = computed(() => {
  const groups: Record<string, any[]> = {}
  
  // 合并所有来源的主题
  const allTopics = [
    ...recentTopics.value.map(t => ({
      name: t.topic || t.conceptName,
      masteryLevel: t.masteryLevel || 0,
      subject: t.subject || 'general'
    })),
    ...weakConcepts.value.map(c => ({
      name: c.conceptName || c.name,
      masteryLevel: c.masteryLevel || 0,
      subject: c.subject || 'general'
    })),
    ...dueReviews.value.map(d => ({
      name: d.conceptName || d.name,
      masteryLevel: d.masteryLevel || 0,
      subject: d.subject || 'general'
    }))
  ]
  
  // 去重并分组
  const uniqueTopics = allTopics.reduce((unique, topic) => {
    const existing = unique.find(t => t.name === topic.name)
    if (!existing) {
      unique.push(topic)
    }
    return unique
  }, [] as any[])
  
  // 按科目分组
  uniqueTopics.forEach(topic => {
    const subject = topic.subject || 'general'
    if (!groups[subject]) groups[subject] = []
    groups[subject].push(topic)
  })
  
  return groups
})

// 检查是否有历史主题
const allTopicsEmpty = computed(() => {
  return Object.keys(allGroupedTopics.value).length === 0
})

const getSubjectGroupLabel = (subject: string): string => {
  const labels: Record<string, string> = {
    math: '📐 数学',
    physics: '⚡ 物理',
    chemistry: '🧪 化学',
    english: '📖 英语',
    general: '📚 综合'
  }
  return labels[subject] || subject
}

const filterTopics = (input: string, option: any) => {
  return option.value.toLowerCase().indexOf(input.toLowerCase()) >= 0
}

const currentIndex = ref(0)
const currentAnswer = ref('')
const isSubmitted = ref(false)
const lastResult = ref<any>(null) // 保存最近一次批改结果

const testStartTime = ref(0)
const testTime = ref(0)
const remainingTime = ref(0)
let timer: any = null

const currentQuestions = computed(() => testStore.currentQuestions)
const currentQuestion = computed(() => testStore.currentQuestion)
const progress = computed(() => testStore.progress)

const completedCount = computed(() => {
  return testStore.results.size
})

const correctCount = computed(() => {
  let count = 0
  testStore.results.forEach((result: any) => {
    if (result.correct) count++
  })
  return count
})

const accuracy = computed(() => {
  if (completedCount.value === 0) return 0
  return (correctCount.value / completedCount.value) * 100
})

const totalScore = computed(() => {
  let score = 0
  testStore.results.forEach((result: any) => {
    score += result.score || 0
  })
  return Math.round(score / (completedCount.value || 1))
})

const difficulty = computed(() => configForm.value.difficulty)

// 智能推荐提示
const testRecommendation = computed(() => {
  if (weakConcepts.value.length > 0) {
    const weakNames = weakConcepts.value.slice(0, 2).map(c => c.conceptName || c.name).join('、')
    return `建议测试薄弱概念：${weakNames}`
  }
  
  if (recentTopics.value.length > 0) {
    const lastTopic = recentTopics.value[0]
    return `最近学习了 ${lastTopic.topic || lastTopic.conceptName}，可以测试一下掌握情况`
  }
  
  return '选择一个科目和范围开始测试吧'
})

onMounted(async () => {
  await studentStore.loadStudentDetail(studentId)
  if (topic.value) {
    configForm.value.topic = topic.value
  }
  
  // 加载学习数据
  await loadLearningData()
  
  // 验证流程状态
  if (flowId.value) {
    await learningFlowStore.restoreFlow(flowId.value)
    
    // 检查是否已完成练习阶段
    if (learningFlowStore.currentFlow) {
      const phase = learningFlowStore.currentFlow.currentPhase
      if (phase === 'learn') {
        message.warning('请先完成概念学习阶段')
        router.push(`/learn?concept=${learningFlowStore.currentFlow.topic}&flowId=${flowId.value}`)
        return
      } else if (phase === 'practice') {
        message.warning('请先完成练习阶段')
        router.push(`/practice?topic=${learningFlowStore.currentFlow.topic}&flowId=${flowId.value}&subject=${learningFlowStore.currentFlow.subject}`)
        return
      }
      
      // 从流程中恢复主题和科目
      if (learningFlowStore.currentFlow.topic) {
        configForm.value.topic = learningFlowStore.currentFlow.topic
        configForm.value.scope = 'custom' // 设置为自定义模式
        if (learningFlowStore.currentFlow.subject) {
          configForm.value.subject = learningFlowStore.currentFlow.subject
        }
      }
    }
  }
  
  // 自动选择最近的科目
  if (recentTopics.value.length > 0) {
    const lastTopic = recentTopics.value[0]
    if (lastTopic.subject && lastTopic.subject !== 'general') {
      configForm.value.subject = lastTopic.subject
    }
  }
  
  // 自动选择主题
  await autoSelectTopics()
})

const loadLearningData = async () => {
  try {
    // 加载最近学习的主题
    const recentResponse: any = await studentApi.getLearnedTopics(studentId)
    if (recentResponse.success) {
      recentTopics.value = recentResponse.data || []
    }
    
    // 加载薄弱概念
    const weakResponse: any = await studentApi.getWeakConcepts(studentId)
    if (weakResponse.success) {
      weakConcepts.value = weakResponse.data || []
    }
    
    // 加载待复习概念
    const dueResponse: any = await studentApi.getDueReviewConcepts(studentId)
    if (dueResponse.success) {
      dueReviews.value = dueResponse.data || []
    }
  } catch (error) {
    console.error('加载学习数据失败:', error)
  }
}

const onScopeChange = () => {
  // 范围改变时自动选择主题
  autoSelectTopics()
}

const autoSelectTopics = async () => {
  loadingTopics.value = true
  try {
    selectedTopics.value = []
    
    if (configForm.value.scope === 'recent') {
      // 选择最近学习的内容
      const topics = recentTopics.value.slice(0, 3)
      selectedTopics.value = topics.map(t => t.topic || t.conceptName)
    } else if (configForm.value.scope === 'weak') {
      // 选择薄弱概念
      const topics = weakConcepts.value.slice(0, 3)
      selectedTopics.value = topics.map(t => t.conceptName || t.name)
    } else if (configForm.value.scope === 'review') {
      // 选择需要复习的内容
      const topics = dueReviews.value.slice(0, 3)
      selectedTopics.value = topics.map(t => t.conceptName || t.name)
    }
    
    if (selectedTopics.value.length > 0) {
      message.success(`已自动选择 ${selectedTopics.value.length} 个主题`)
    }
  } catch (error) {
    message.error('自动选题失败')
  } finally {
    loadingTopics.value = false
  }
}

const removeTopic = (topic: string) => {
  selectedTopics.value = selectedTopics.value.filter(t => t !== topic)
}

const getSubjectColorFromTopic = (topicName: string): string => {
  // 从学习记录中查找该主题的科目
  const topicData = [...recentTopics.value, ...weakConcepts.value, ...dueReviews.value]
    .find(t => (t.topic || t.conceptName || t.name) === topicName)
  
  if (!topicData || !topicData.subject) return 'default'
  
  const colors: Record<string, string> = {
    math: 'blue',
    physics: 'green',
    chemistry: 'orange',
    english: 'purple',
    general: 'default'
  }
  return colors[topicData.subject] || 'default'
}

onUnmounted(() => {
  if (timer) clearInterval(timer)
})

const startTest = async () => {
  // 验证：如果是自定义模式，需要输入主题
  if (configForm.value.scope === 'custom' && !configForm.value.topic) {
    message.warning('请输入测试主题')
    return
  }
  
  // 如果是自动模式，使用 selectedTopics
  const topics = configForm.value.scope === 'custom' 
    ? [configForm.value.topic] 
    : (selectedTopics.value.length > 0 ? selectedTopics.value : [configForm.value.topic])
  
  if (topics.length === 0 || !topics[0]) {
    message.warning('请选择或输入测试主题')
    return
  }

  // 进入加载状态
  isProcessing.value = true
  currentProcessingStep.value = 0

  try {
    // 步骤1: 分析测试范围
    currentProcessingStep.value = 0
    await new Promise(resolve => setTimeout(resolve, 500))

    // 步骤2: 调用真实 API 生成测试题
    currentProcessingStep.value = 1

    const subjects = configForm.value.subject === 'comprehensive'
      ? ['math', 'physics', 'chemistry', 'english']
      : [configForm.value.subject]
    
    const response: any = await toolsApi.generateTest(
      topics,
      configForm.value.difficulty,
      configForm.value.count,
      subjects  // 传递科目信息
    )

    if (response.success) {
      const questions = response.data.questions.map((q: any, _idx: number) => {
        // 确保 options 是数组
        let options: string[] = []
        if (Array.isArray(q.options)) {
          options = q.options
        } else if (typeof q.options === 'string' && q.options) {
          // 如果是字符串，尝试拆分
          options = q.options.split(/[、,，]/).map((opt: string) => opt.trim())
        }
        
        // 处理选项内容，去除可能的前缀
        if (q.type === 'choice' && options.length > 0) {
          options = options.map((opt: string) => {
            // 去除 "A. " 或 "A、" 等前缀
            return opt.replace(/^[A-D][\.、]\s*/, '')
          })
        }
        
        // 处理选择题答案格式
        let answer = q.answer || ''
        if (q.type === 'choice' && answer) {
          // 提取选项字母
          const match = answer.match(/^([A-D])\./)
          if (match) {
            answer = match[1]
          } else if (answer.length > 1 && !/^[A-D]$/.test(answer)) {
            // 如果答案不是单个字母，查找在选项中的位置
            const optionIndex = options.indexOf(answer)
            if (optionIndex >= 0) {
              answer = String.fromCharCode(65 + optionIndex)
            }
          }
        }
        
        return {
          id: q.id,
          question: q.question,
          type: q.type || 'choice',
          difficulty: q.difficulty,
          options: options,
          answer: answer,
          explanation: q.explanation
        }
      })

      // 流式展示题目（逐题显示）
      for (let i = 0; i < questions.length; i++) {
        streamingQuestions.value.push(questions[i])
        // 每道题间隔 300ms 显示
        await new Promise(resolve => setTimeout(resolve, 300))
      }

      testStore.setQuestions(questions)
      isTesting.value = true
      testStartTime.value = Date.now()
      remainingTime.value = configForm.value.duration * 60 // 转换为秒
      
      // 启动计时器
      timer = setInterval(() => {
        testTime.value = Math.floor((Date.now() - testStartTime.value) / 1000)
        remainingTime.value--
        
        if (remainingTime.value <= 0) {
          finishTest()
        }
      }, 1000)
      
      // 更新流程进度
      if (learningFlowStore.currentFlow) {
        learningFlowStore.updatePhaseProgress('test', 10, {
          questionsGenerated: questions.length
        })
      }

      message.success('测试已开始!')
    }
  } catch (error: any) {
    const errorMsg = error.response?.data?.error || error.message || '生成测试题失败'
    console.error('生成测试题失败:', error)
    message.error(errorMsg)
  } finally {
    // 步骤3: 整理题目
    currentProcessingStep.value = 2
    await new Promise(resolve => setTimeout(resolve, 300))
    isProcessing.value = false
    loading.value = false
    // 清空流式展示的题目
    streamingQuestions.value = []
  }
}

const submitAnswer = async () => {
  if (!currentAnswer.value) return

  isSubmitted.value = true
  testStore.submitAnswer(currentIndex.value, currentAnswer.value)

  // 将用户答案转换为选项字母（如果是选择题）
  let studentAnswerForGrading = currentAnswer.value
  if (currentQuestion.value!.type === 'choice' && currentQuestion.value!.options) {
    const optionIndex = currentQuestion.value!.options.indexOf(currentAnswer.value)
    if (optionIndex >= 0) {
      // 将选项内容转换为字母：0->A, 1->B, 2->C, 3->D
      studentAnswerForGrading = String.fromCharCode(65 + optionIndex)
    }
  }

  // 调用批改工具
  try {
    const response: any = await toolsApi.gradeAssignment(
      currentQuestion.value!.question,
      studentAnswerForGrading, // 使用转换后的答案
      currentQuestion.value!.answer || '',
      currentQuestion.value!.type || 'choice' // 传递题目类型
    )

    if (response.success) {
      lastResult.value = response.data // 保存结果用于显示
      testStore.setQuestionResult(currentIndex.value, response.data)
      
      // 显示批改结果提示
      if (response.data.correct) {
        message.success(`✅ 回答正确！得分: ${response.data.score}分`)
      } else {
        message.warning(`❌ 回答错误。正确答案: ${response.data.correctAnswer}`)
      }
    }
  } catch (error: any) {
    message.error('批改失败')
  }

  // 检查是否全部完成
  if (currentIndex.value === currentQuestions.value.length - 1) {
    setTimeout(() => {
      finishTest()
    }, 1000)
  }
}

const finishTest = async () => {
  isCompleted.value = true
  showSummary.value = true
  if (timer) clearInterval(timer)
  
  // 保存答题记录到数据库
  try {
    const answersList = Array.from(testStore.answers.entries()).map(([index, answer]) => {
      const q = currentQuestions.value[index]
      const result = testStore.results.get(index)
      return {
        question: q?.question || '',
        questionType: q?.type || 'choice',
        studentAnswer: answer || '',
        correctAnswer: q?.answer || '',
        isCorrect: result?.correct === true || answer === q?.answer,
        score: result?.score || (answer === q?.answer ? 100 : 0),
        maxScore: 100,
        difficulty: q?.difficulty || 3
      }
    })

    if (answersList.length > 0) {
      await toolsApi.submitTestAnswers({
        studentId,
        testType: 'test',
        topic: configForm.value.topic || '综合测试',
        answers: answersList
      })
      console.log(`✅ 已保存 ${answersList.length} 条答题记录`)
    }
  } catch (error) {
    console.error('保存答题记录失败:', error)
  }

  // 更新流程进度
  if (learningFlowStore.currentFlow) {
    learningFlowStore.updatePhaseProgress('test', 100, {
      completedCount: completedCount.value,
      correctCount: correctCount.value,
      accuracy: accuracy.value,
      totalScore: totalScore.value,
      testTime: testTime.value
    })
    learningFlowStore.advanceToNextPhase()
  }
}

const nextQuestion = () => {
  testStore.nextQuestion()
  currentIndex.value = testStore.currentIndex
  lastResult.value = null // 清空上一题的结果
  resetCurrentQuestion()
}

const skipQuestion = () => {
  if (currentIndex.value < currentQuestions.value.length - 1) {
    nextQuestion()
  } else {
    finishTest()
  }
}

const jumpToQuestion = (index: number) => {
  currentIndex.value = index
  testStore.currentIndex = index
  lastResult.value = null // 清空上一题的结果
  resetCurrentQuestion()
}

const resetCurrentQuestion = () => {
  currentAnswer.value = ''
  isSubmitted.value = false
}

const getQuestionButtonType = (index: number) => {
  if (index === currentIndex.value) return 'primary'
  if (testStore.results.has(index)) {
    const result = testStore.results.get(index)
    return result.correct ? 'success' : 'error'
  }
  return 'default'
}

const getDifficultyColor = (difficulty: number) => {
  if (difficulty <= 2) return 'green'
  if (difficulty <= 3) return 'blue'
  if (difficulty <= 4) return 'orange'
  return 'red'
}

const getDifficultyText = (difficulty: number) => {
  const texts = ['', '简单', '较易', '中等', '较难', '困难']
  return texts[difficulty] || '中等'
}

const formatTime = (seconds: number) => {
  const mins = Math.floor(seconds / 60)
  const secs = seconds % 60
  return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
}

// 获取用户答案的选项字母
const getUserAnswerLetter = () => {
  if (!currentQuestion.value || currentQuestion.value.type !== 'choice') {
    return currentAnswer.value
  }
  
  const options = currentQuestion.value.options || []
  const answerIndex = options.indexOf(currentAnswer.value)
  if (answerIndex >= 0) {
    return String.fromCharCode(65 + answerIndex) // A, B, C, D...
  }
  return currentAnswer.value
}

const goToReview = () => {
  // 收集测试中错误的题目对应的主题
  const wrongTopics = new Set<string>()
  testStore.results.forEach((result, index) => {
    if (!result.correct) {
      const question = testStore.currentQuestions[index]
      if (question) {
        wrongTopics.add((question as any).topic || configForm.value.topic || '')
      }
    }
  })
  
  if (wrongTopics.size > 0) {
    // 如果有错题，跳转到练习模式针对性练习
    const firstTopic = Array.from(wrongTopics)[0]
    router.push(`/practice?topic=${firstTopic}&flowId=${learningFlowStore.currentFlow?.flowId || ''}`)
  } else {
    // 全部正确，跳转到练习模式巩固
    router.push(`/practice?topic=${configForm.value.topic}&flowId=${learningFlowStore.currentFlow?.flowId || ''}`)
  }
}

const restartTest = () => {
  testStore.reset()
  isTesting.value = false
  isCompleted.value = false
  showSummary.value = false
  resetCurrentQuestion()
}

const goBack = () => {
  router.back()
}
</script>

<style scoped>
.test-mode-container {
  padding: 0;
  margin: 0;
  background: #fafafa;
  min-height: 100vh;
}

.question-content {
  line-height: 1.8;
}

.question-text h3 {
  margin-bottom: 24px;
  font-size: 18px;
}

.option-item {
  margin-bottom: 12px;
  padding: 8px;
  border-radius: 4px;
  transition: background-color 0.3s;
}

.option-item:hover {
  background-color: #f5f5f5;
}

.answer-input {
  margin: 16px 0;
}

.answer-sheet {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

:deep(.ant-result-title) {
  font-size: 20px;
}
</style>