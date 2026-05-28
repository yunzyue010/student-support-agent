<template>
  <div class="practice-mode-container">
    <a-page-header
      @back="goBack"
      :sub-title="topic ? `主题: ${topic}` : '暂无主题记录'"
    >
      <template #title>
        <span><EditOutlined style="margin-right: 8px" />练习模式</span>
      </template>
      <template #extra>
        <a-space>
          <a-tag color="blue">难度: <a-rate :value="configForm.difficulty" disabled :count="5" style="font-size: 12px" /></a-tag>
          <a-progress 
            :percent="progress" 
            :status="isCompleted ? 'success' : 'active'"
            style="width: 200px"
          />
        </a-space>
      </template>
    </a-page-header>

    <!-- 练习配置 -->
    <a-card v-if="!isPracticing && !isProcessing" style="margin-top: 24px">
      <template #title>
        <span><RocketOutlined style="margin-right: 8px" />练习配置</span>
      </template>
      
      <!-- 来源提示 -->
      <a-alert
        v-if="flowId"
        message="📚 来自学习流程"
        :description="`主题: ${topic} | 已完成概念学习阶段`"
        type="info"
        show-icon
        closable
        style="margin-bottom: 16px"
      />
      
      <!-- 科目选择 -->
      <a-form-item label="科目" style="margin-bottom: 16px">
        <a-select v-model:value="configForm.subject" @change="onSubjectChange" style="width: 100%">
          <a-select-option value="all">全部科目</a-select-option>
          <a-select-option value="math">📐 数学</a-select-option>
          <a-select-option value="physics">⚡ 物理</a-select-option>
          <a-select-option value="chemistry">🧪 化学</a-select-option>
          <a-select-option value="english">📖 英语</a-select-option>
        </a-select>
      </a-form-item>
      
      <a-form :model="configForm" layout="vertical">
        <a-row :gutter="16">
          <a-col :span="12">
            <a-form-item label="练习主题">
              <a-select 
                v-model:value="configForm.topic" 
                show-search
                :filter-option="filterTopics"
                placeholder="选择或输入主题"
                style="width: 100%"
                allow-clear
                :not-found-content="groupedTopicsEmpty ? '暂无历史主题，可直接输入新概念' : '无匹配主题'"
              >
                <!-- 按科目分组显示 -->
                <template v-if="!groupedTopicsEmpty">
                  <a-select-opt-group 
                    v-for="(topics, subject) in groupedTopics" 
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
                v-if="groupedTopicsEmpty && !flowId"
                message=" 暂无学习记录"
                description="你还没有学习过任何概念。可以直接在上方输入新概念开始练习，或者先从「概念学习」开始系统学习。"
                type="info"
                show-icon
                style="margin-top: 8px"
                closable
              />
            </a-form-item>
          </a-col>
          <a-col :span="12">
            <a-form-item label="快速开始">
              <a-space wrap>
                <a-button 
                  v-for="weak in weakConcepts.slice(0, 4)" 
                  :key="weak.name"
                  size="small"
                  type="primary"
                  danger
                  @click="quickPractice(weak.name, weak.subject)"
                >
                  {{ weak.name }} ({{ weak.masteryLevel }}%)
                </a-button>
                <a-button 
                  v-if="weakConcepts.length === 0"
                  size="small"
                  disabled
                >
                  暂无薄弱概念
                </a-button>
              </a-space>
            </a-form-item>
          </a-col>
        </a-row>
        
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
        </a-row>
        
        <a-form-item>
          <a-button type="primary" size="large" @click="startPractice" :loading="loading">
            <RocketOutlined style="margin-right: 4px" />开始练习
          </a-button>
        </a-form-item>
      </a-form>
    </a-card>

    <!-- AI 生成加载面板 -->
    <AiLoadingPanel
      v-if="isProcessing"
      :title="`正在生成练习题: ${configForm.topic}`"
      :steps="processingSteps"
      :current-step="currentProcessingStep"
      hint-text="AI 正在为你出题，请稍候..."
      :is-complete="currentProcessingStep === 2"
      :show-streaming-questions="currentProcessingStep === 1"
      :generated-questions="streamingQuestions"
    />

    <!-- 练习进行中 -->
    <a-row v-else-if="isPracticing" :gutter="24" style="margin-top: 24px">
      <a-col :span="16">
        <a-card :title="`题目 ${currentIndex + 1} / ${currentProblems.length}`">
          <template #extra>
            <a-tag :color="getDifficultyColor(currentProblem?.difficulty || 1)">
              {{ getDifficultyText(currentProblem?.difficulty || 1) }}
            </a-tag>
          </template>

          <div v-if="currentProblem" class="problem-content">
            <div class="problem-question">
              <h3>{{ currentProblem.question }}</h3>
            </div>

            <!-- 选择题选项 -->
            <div v-if="currentProblem.type === 'choice' && currentProblem.options" class="options">
              <a-radio-group v-model:value="currentAnswer" vertical style="width: 100%">
                <a-radio v-for="(option, _idx) in currentProblem.options" :key="_idx" :value="option" class="option-item">
                  {{ String.fromCharCode(65 + _idx) }}. {{ option }}
                </a-radio>
              </a-radio-group>
            </div>

            <!-- 填空/解答题输入 -->
            <div v-else class="answer-input">
              <a-textarea
                v-model:value="currentAnswer"
                placeholder="请输入你的答案..."
                :rows="6"
                :disabled="hasSubmitted"
              />
            </div>

            <a-divider />

            <!-- 批改结果反馈 -->
            <a-alert
              v-if="hasSubmitted && problemResult"
              :type="problemResult.correct ? 'success' : 'error'"
              :message="problemResult.correct ? '回答正确！' : '回答错误'"
              :description="problemResult.feedback"
              show-icon
              closable
              @close="problemResult = null"
              style="margin-bottom: 16px"
            />

            <!-- 正确答案和解析 -->
            <a-card 
              v-if="hasSubmitted && currentProblem?.type === 'choice'" 
              :bordered="false"
              style="background: #f6ffed; margin-bottom: 16px"
            >
              <a-descriptions :column="1" size="small">
                <a-descriptions-item label="正确答案">
                  <a-tag color="green" style="font-size: 14px; padding: 4px 12px">
                    {{ currentProblem.answer }}
                  </a-tag>
                </a-descriptions-item>
                <a-descriptions-item label="你的答案">
                  <a-tag 
                    :color="problemResult?.correct ? 'green' : 'red'"
                    style="font-size: 14px; padding: 4px 12px"
                  >
                    {{ getUserAnswerLetter() }}
                  </a-tag>
                </a-descriptions-item>
                <a-descriptions-item v-if="currentProblem.explanation" label="解析">
                  {{ currentProblem.explanation }}
                </a-descriptions-item>
              </a-descriptions>
            </a-card>

            <a-space wrap>
              <a-button 
                v-if="!hasSubmitted" 
                type="primary" 
                @click="submitAnswer"
                :disabled="!currentAnswer"
              >
                <CheckCircleOutlined style="margin-right: 4px" />提交答案
              </a-button>
              <a-button 
                v-if="!hasSubmitted" 
                @click="showHint"
                :loading="loadingHint"
              >
                <BulbOutlined style="margin-right: 4px" />获取提示
              </a-button>
              <a-button @click="skipProblem">
                <StepForwardOutlined style="margin-right: 4px" />跳过此题
              </a-button>
              <a-button v-if="hasSubmitted" @click="nextProblem">
                下一题 →
              </a-button>
            </a-space>

            <!-- 提示信息 -->
            <a-alert
              v-if="hintMessage"
              :message="hintMessage"
              type="info"
              show-icon
              closable
              style="margin-top: 16px"
            />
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
              v-for="(_problem, idx) in currentProblems"
              :key="idx"
              :type="getProblemButtonType(idx)"
              size="small"
              @click="jumpToProblem(idx)"
              style="margin: 4px"
            >
              {{ idx + 1 }}
            </a-button>
          </div>
        </a-card>

        <!-- 进度统计 -->
        <a-card style="margin-top: 16px">
          <template #title>
            <span><BarChartOutlined style="margin-right: 8px" />进度统计</span>
          </template>
          <a-statistic title="已完成" :value="completedCount" :suffix="`/ ${currentProblems.length}`" />
          <a-divider style="margin: 12px 0" />
          <a-statistic title="正确率" :value="accuracy" :precision="1" suffix="%" :value-style="{ color: accuracy >= 80 ? '#3f8600' : '#cf1322' }" />
          <a-divider style="margin: 12px 0" />
          <a-statistic title="当前得分" :value="totalScore" suffix="分" />
        </a-card>

        <LearningStatusBar :student-id="studentId" style="margin-top: 16px" />
      </a-col>
    </a-row>

    <!-- 练习完成总结 -->
    <a-modal
      v-model:open="showSummary"
      width="700px"
      :footer="null"
    >
      <template #title>
        <span><TrophyOutlined style="margin-right: 8px" />练习完成!</span>
      </template>
      <a-result status="success" title="练习已完成" :sub-title="`总得分: ${totalScore}分`">
        <template #extra>
          <a-space>
            <a-button type="primary" @click="goToTest">
              <FileTextOutlined style="margin-right: 4px" />进入测试
            </a-button>
            <a-button @click="restartPractice">
              <ReloadOutlined style="margin-right: 4px" />重新练习
            </a-button>
            <a-button type="primary" @click="morePractice" :loading="loading">
              <RocketOutlined style="margin-right: 4px" />更多练习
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
          <a-descriptions-item label="总题数">{{ currentProblems.length }}</a-descriptions-item>
          <a-descriptions-item label="完成题数">{{ completedCount }}</a-descriptions-item>
          <a-descriptions-item label="正确题数">{{ correctCount }}</a-descriptions-item>
          <a-descriptions-item label="正确率">{{ accuracy }}%</a-descriptions-item>
          <a-descriptions-item label="总得分">{{ totalScore }}分</a-descriptions-item>
          <a-descriptions-item label="用时">{{ practiceTime }}秒</a-descriptions-item>
        </a-descriptions>
      </a-card>
    </a-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import { toolsApi } from '@/api/tools.api'
import { studentApi } from '@/api/student.api'
import { usePracticeStore } from '@/stores/practice.store'
import { useStudentStore } from '@/stores/student.store'
import { useLearningFlowStore } from '@/stores/learning-flow.store'
import LearningStatusBar from '@/components/LearningStatusBar.vue'
import AiLoadingPanel from '@/components/AiLoadingPanel.vue'
import { 
  EditOutlined,
  RocketOutlined,
  CheckCircleOutlined,
  BulbOutlined,
  StepForwardOutlined,
  FileTextOutlined,
  BarChartOutlined,
  TrophyOutlined,
  ReloadOutlined
} from '@ant-design/icons-vue'

const route = useRoute()
const router = useRouter()
const practiceStore = usePracticeStore()
const studentStore = useStudentStore()
const learningFlowStore = useLearningFlowStore()

// 默认匿名用户
const CURRENT_STUDENT_ID = 'anonymous'
const studentId = CURRENT_STUDENT_ID
const topic = ref(route.query.topic as string || '')
const flowId = ref(route.query.flowId as string || '')

const loading = ref(false)
const loadingHint = ref(false)
const isPracticing = ref(false)
const isCompleted = ref(false)
const showSummary = ref(false)

// AI 生成加载状态
const isProcessing = ref(false)
const currentProcessingStep = ref(0)
const processingSteps = [
  '分析知识点...',
  'AI 正在生成练习题...',
  '整理题目内容...',
]

// 流式展示的题目列表
const streamingQuestions = ref<any[]>([])

const configForm = ref({
  topic: topic.value,
  subject: 'all' as string,
  difficulty: 3,
  count: 5
})

// 科目相关数据
const groupedTopics = ref<Record<string, any[]>>({})
const weakConcepts = ref<any[]>([])

// 检查是否有历史主题
const groupedTopicsEmpty = computed(() => {
  return Object.keys(groupedTopics.value).length === 0
})

const currentIndex = ref(0)
const currentAnswer = ref('')
const hasSubmitted = ref(false)
const hintMessage = ref('')
const problemResult = ref<any>(null)

const practiceStartTime = ref(0)
const practiceTime = ref(0)
let timer: any = null

const currentProblems = computed(() => practiceStore.currentProblems)
const currentProblem = computed(() => practiceStore.currentProblem)
const progress = computed(() => practiceStore.progress)

const completedCount = computed(() => {
  return practiceStore.results.size
})

const correctCount = computed(() => {
  let count = 0
  practiceStore.results.forEach(result => {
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
  practiceStore.results.forEach(result => {
    score += result.score || 0
  })
  return Math.round(score / (completedCount.value || 1))
})

onMounted(async () => {
  await studentStore.loadStudentDetail(studentId)
  if (topic.value) {
    configForm.value.topic = topic.value
  }
  
  // 验证流程状态
  if (flowId.value) {
    await learningFlowStore.restoreFlow(flowId.value)
    
    // 检查是否已完成学习阶段
    if (learningFlowStore.currentFlow && 
        learningFlowStore.currentFlow.currentPhase === 'learn') {
      message.warning('请先完成概念学习阶段')
      router.push(`/learn?concept=${learningFlowStore.currentFlow.topic}&flowId=${flowId.value}`)
      return
    }
    
    // 从流程中恢复主题
    if (learningFlowStore.currentFlow?.topic) {
      configForm.value.topic = learningFlowStore.currentFlow.topic
      // 如果流程中有科目信息,也恢复
      if (learningFlowStore.currentFlow.subject) {
        configForm.value.subject = learningFlowStore.currentFlow.subject
      }
    }
  }
  
  // 加载已学主题和薄弱概念
  await loadLearnedTopics()
  await loadWeakConcepts()
  
  // 如果从 URL 传入科目,自动选择
  const subjectFromRoute = route.query.subject as string
  if (subjectFromRoute) {
    configForm.value.subject = subjectFromRoute
  }
})

const loadLearnedTopics = async () => {
  try {
    console.log('📚 开始加载已学主题, studentId:', studentId)
    const response: any = await studentApi.getLearnedTopics(studentId)
    console.log('📚 已学主题 API 响应:', response)
    
    if (response.success && response.data) {
      const topics = response.data
      console.log('📚 已学主题数据:', topics)
      
      // 按科目分组
      groupedTopics.value = topics.reduce((groups: any, topicItem: any) => {
        const subject = topicItem.subject || 'general'
        if (!groups[subject]) groups[subject] = []
        groups[subject].push({
          name: topicItem.topic || topicItem.conceptName,
          masteryLevel: topicItem.masteryLevel || 0,
          subject: subject
        })
        return groups
      }, {})
      
      console.log('📚 分组后的主题:', groupedTopics.value)
    } else {
      console.warn('⚠️ 已学主题加载失败或无数据:', response)
      // 即使没有数据,也初始化一个空对象,避免选择器报错
      groupedTopics.value = {}
    }
  } catch (error) {
    console.error('❌ 加载已学主题失败:', error)
    // 出错时也初始化空对象
    groupedTopics.value = {}
  }
}

const loadWeakConcepts = async () => {
  try {
    const response: any = await studentApi.getWeakConcepts(studentId)
    if (response.success && response.data) {
      weakConcepts.value = response.data.map((c: any) => ({
        name: c.conceptName,
        subject: c.subject || 'general',
        masteryLevel: c.masteryLevel || 0
      }))
    }
  } catch (error) {
    console.error('加载薄弱概念失败:', error)
  }
}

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

const onSubjectChange = (subject: string) => {
  if (subject === 'all') {
    configForm.value.topic = ''
  } else {
    // 自动选择该科目下掌握度最低的主题
    const topics = groupedTopics.value[subject] || []
    if (topics.length > 0) {
      const weakest = topics.sort((a, b) => a.masteryLevel - b.masteryLevel)[0]
      configForm.value.topic = weakest.name
      message.info(`已自动选择薄弱主题: ${weakest.name} (${weakest.masteryLevel}%)`)
    }
  }
}

const filterTopics = (input: string, option: any) => {
  return option.value.toLowerCase().indexOf(input.toLowerCase()) >= 0
}

const quickPractice = (topicName: string, subject: string) => {
  configForm.value.topic = topicName
  configForm.value.subject = subject
  message.info(`快速练习: ${topicName}`)
}

onUnmounted(() => {
  if (timer) clearInterval(timer)
})

const startPractice = async () => {
  if (!configForm.value.topic) {
    message.warning('请输入练习主题')
    return
  }

  // 进入加载状态
  isProcessing.value = true
  currentProcessingStep.value = 0

  try {
    // 步骤1: 分析知识点
    currentProcessingStep.value = 0
    await new Promise(resolve => setTimeout(resolve, 500))

    // 步骤2: 调用真实 API 生成练习题
    currentProcessingStep.value = 1
    
    const response: any = await toolsApi.generatePractice(
      configForm.value.topic,
      configForm.value.difficulty,
      configForm.value.count
    )

    if (response.success) {
      const problems = response.data.problems.map((p: any, _idx: number) => {
        // 处理选择题答案格式
        let answer = p.answer || ''
        if (p.type === 'choice' && answer) {
          // 提取选项字母
          const match = answer.match(/^([A-D])\./)
          if (match) {
            answer = match[1]
          } else if (answer.length > 1 && !/^[A-D]$/.test(answer)) {
            // 如果答案不是单个字母，查找在选项中的位置
            const optionIndex = p.options?.indexOf(answer)
            if (optionIndex !== undefined && optionIndex >= 0) {
              answer = String.fromCharCode(65 + optionIndex)
            }
          }
        }
        
        // 处理选项内容，去除可能的前缀
        let options = p.options || []
        if (p.type === 'choice' && options.length > 0) {
          options = options.map((opt: string) => {
            // 去除 "A. " 或 "A、" 等前缀
            return opt.replace(/^[A-D][\.、]\s*/, '')
          })
        }
        
        return {
          id: p.id,
          question: p.question,
          type: p.type || 'solve',
          difficulty: p.difficulty,
          options: options,
          answer: answer,
          hints: p.hints,
          explanation: p.explanation
        }
      })
      
      // 流式展示题目（逐题显示）
      for (let i = 0; i < problems.length; i++) {
        streamingQuestions.value.push(problems[i])
        // 每道题间隔 300ms 显示
        await new Promise(resolve => setTimeout(resolve, 300))
      }
      
      console.log('📋 练习题数据:', problems)
      console.log(response.cached ? '⚡ 从缓存加载' : '🤖 LLM 实时生成')

      practiceStore.setProblems(problems)
      isPracticing.value = true
      practiceStartTime.value = Date.now()
      
      // 启动计时器
      timer = setInterval(() => {
        practiceTime.value = Math.floor((Date.now() - practiceStartTime.value) / 1000)
      }, 1000)
      
      // 更新流程进度
      if (learningFlowStore.currentFlow) {
        learningFlowStore.updatePhaseProgress('practice', 10, {
          problemsGenerated: problems.length
        })
      }

      message.success(response.cached ? '练习已开始（从缓存加载）!' : '练习已开始!')
    }
  } catch (error: any) {
    console.error('生成练习题失败:', error)
    message.error('生成练习题失败: ' + (error.message || '未知错误'))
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
  
  // 验证必要数据
  if (!currentProblem.value) {
    message.error('题目数据不存在')
    return
  }

  hasSubmitted.value = true
  practiceStore.submitAnswer(currentIndex.value, currentAnswer.value)

  // 调用批改工具
  try {
    const question = currentProblem.value.question
    let studentAnswer = currentAnswer.value
    let correctAnswer = currentProblem.value.answer || ''
    
    // 处理选择题：将选项内容转换为选项字母
    if (currentProblem.value.type === 'choice' && currentProblem.value.options) {
      // 学生答案：将 "四川江油" 转换为 "A"
      const studentOptionIndex = currentProblem.value.options.indexOf(studentAnswer)
      if (studentOptionIndex >= 0) {
        studentAnswer = String.fromCharCode(65 + studentOptionIndex)
      } else {
        // 如果已经是字母格式，提取字母
        const match = studentAnswer.match(/^([A-D])/)
        if (match) {
          studentAnswer = match[1]
        }
      }
      
      // 正确答案：确保是单个字母
      const correctMatch = correctAnswer.match(/^([A-D])/)
      if (correctMatch) {
        correctAnswer = correctMatch[1]
      } else {
        // 如果是完整内容，查找在选项中的位置
        const correctOptionIndex = currentProblem.value.options.indexOf(correctAnswer)
        if (correctOptionIndex >= 0) {
          correctAnswer = String.fromCharCode(65 + correctOptionIndex)
        }
      }
    }
    
    console.log('📝 提交批改:', { 
      question, 
      studentAnswer, 
      correctAnswer,
      problemType: currentProblem.value.type,
      rawStudentAnswer: currentAnswer.value,
      rawCorrectAnswer: currentProblem.value.answer
    })
    
    const response: any = await toolsApi.gradeAssignment(
      question,
      studentAnswer,
      correctAnswer,
      currentProblem.value.type || 'solve' // 传递题目类型
    )

    if (response.success) {
      problemResult.value = response.data
      practiceStore.setProblemResult(currentIndex.value, response.data)
      
      // 更新知识图谱
      try {
        console.log('🔄 准备更新知识图谱:', {
          studentId,
          conceptName: configForm.value.topic,
          mastered: response.data.correct,
          score: response.data.score || 0,
          duration: practiceTime.value,
          subject: configForm.value.subject
        })
        
        const kgResponse: any = await studentApi.recordPracticeResult(studentId, {
          conceptName: configForm.value.topic,
          mastered: response.data.correct,
          score: response.data.score || 0,
          duration: practiceTime.value,
          subject: configForm.value.subject !== 'all' ? configForm.value.subject : undefined
        })
        
        console.log('✅ 知识图谱更新成功:', kgResponse.data)
      } catch (error: any) {
        console.error('❌ 更新知识图谱失败:', error)
        console.error('错误详情:', error.response?.data)
        // 不阻断流程,只记录错误
      }
    }
  } catch (error: any) {
    console.error('❌ 批改失败:', error)
    message.error('批改失败: ' + (error.response?.data?.error || error.message))
  }

  // 检查是否全部完成
  if (currentIndex.value === currentProblems.value.length - 1) {
    setTimeout(() => {
      isCompleted.value = true
      showSummary.value = true
      if (timer) clearInterval(timer)
      
      // 更新流程进度
      if (learningFlowStore.currentFlow) {
        learningFlowStore.updatePhaseProgress('practice', 100, {
          completedCount: completedCount.value,
          correctCount: correctCount.value,
          accuracy: accuracy.value,
          totalScore: totalScore.value
        })
      }
    }, 1000)
  }
}

const showHint = async () => {
  if (!currentProblem.value) {
    message.error('题目数据不存在')
    return
  }
  
  loadingHint.value = true
  try {
    const hintLevel = 1 // 可以改为递增的提示级别
    const response: any = await toolsApi.provideHint(
      currentProblem.value.question,
      hintLevel
    )

    if (response.success) {
      hintMessage.value = response.data.hint
      message.info('提示已显示')
    }
  } catch (error: any) {
    message.error('获取提示失败')
  } finally {
    loadingHint.value = false
  }
}

const nextProblem = () => {
  practiceStore.nextProblem()
  currentIndex.value = practiceStore.currentIndex
  resetCurrentProblem()
}

const skipProblem = () => {
  if (currentIndex.value < currentProblems.value.length - 1) {
    nextProblem()
  } else {
    isCompleted.value = true
    showSummary.value = true
    if (timer) clearInterval(timer)
  }
}

const jumpToProblem = (index: number) => {
  currentIndex.value = index
  practiceStore.currentIndex = index
  resetCurrentProblem()
}

const resetCurrentProblem = () => {
  currentAnswer.value = ''
  hasSubmitted.value = false
  hintMessage.value = ''
  problemResult.value = null
}

const getProblemButtonType = (index: number) => {
  if (index === currentIndex.value) return 'primary'
  if (practiceStore.results.has(index)) {
    const result = practiceStore.results.get(index)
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

// 获取用户答案的选项字母
const getUserAnswerLetter = () => {
  if (!currentProblem.value || currentProblem.value.type !== 'choice') {
    return currentAnswer.value
  }
  
  const options = currentProblem.value.options || []
  const answerIndex = options.indexOf(currentAnswer.value)
  if (answerIndex >= 0) {
    return String.fromCharCode(65 + answerIndex) // A, B, C, D...
  }
  return currentAnswer.value
}

const goToTest = () => {
  if (!learningFlowStore.currentFlow) {
    message.warning('请先开始学习流程')
    return
  }
  
  // 标记练习阶段完成
  learningFlowStore.updatePhaseProgress('practice', 100, {
    completedCount: completedCount.value,
    correctCount: correctCount.value,
    accuracy: accuracy.value,
    totalScore: totalScore.value
  })
  learningFlowStore.advanceToNextPhase()
  
  router.push(`/test?topic=${configForm.value.topic}&flowId=${learningFlowStore.currentFlow.flowId}&subject=${learningFlowStore.currentFlow.subject}`)
}

const restartPractice = () => {
  practiceStore.reset()
  isPracticing.value = false
  isCompleted.value = false
  showSummary.value = false
  resetCurrentProblem()
}

const morePractice = async () => {
  if (!configForm.value.topic) {
    message.warning('练习主题不存在')
    return
  }
  
  // 关闭弹框
  showSummary.value = false
  
  // 重置练习状态
  practiceStore.reset()
  isPracticing.value = false
  isCompleted.value = false
  resetCurrentProblem()
  
  // 重新调用LLM生成新题目(使用forceRefresh=true确保生成新题目)
  isProcessing.value = true
  currentProcessingStep.value = 0
  
  try {
    // 步骤1: 分析知识点
    currentProcessingStep.value = 0
    await new Promise(resolve => setTimeout(resolve, 500))
    
    // 步骤2: 调用真实 API 生成新练习题
    currentProcessingStep.value = 1
    
    const response: any = await toolsApi.generatePractice(
      configForm.value.topic,
      configForm.value.difficulty,
      configForm.value.count,
      true // forceRefresh=true 强制重新生成
    )
    
    if (response.success) {
      const problems = response.data.problems.map((p: any, _idx: number) => {
        // 处理选择题答案格式
        let answer = p.answer || ''
        if (p.type === 'choice' && answer) {
          // 提取选项字母
          const match = answer.match(/^([A-D])\./)
          if (match) {
            answer = match[1]
          } else if (answer.length > 1 && !/^[A-D]$/.test(answer)) {
            // 如果答案不是单个字母，查找在选项中的位置
            const optionIndex = p.options?.indexOf(answer)
            if (optionIndex !== undefined && optionIndex >= 0) {
              answer = String.fromCharCode(65 + optionIndex)
            }
          }
        }
        
        // 处理选项内容，去除可能的前缀
        let options = p.options || []
        if (p.type === 'choice' && options.length > 0) {
          options = options.map((opt: string) => {
            // 去除 "A. " 或 "A、" 等前缀
            return opt.replace(/^[A-D][\.、]\s*/, '')
          })
        }
        
        return {
          id: p.id,
          question: p.question,
          type: p.type || 'solve',
          difficulty: p.difficulty,
          options: options,
          answer: answer,
          hints: p.hints,
          explanation: p.explanation
        }
      })
      
      // 流式展示题目（逐题显示）
      for (let i = 0; i < problems.length; i++) {
        streamingQuestions.value.push(problems[i])
        // 每道题间隔 300ms 显示
        await new Promise(resolve => setTimeout(resolve, 300))
      }
      
      console.log('📋 更多练习题数据:', problems)
      console.log(response.cached ? '⚡ 从缓存加载' : '🤖 LLM 实时生成新题目')
      
      practiceStore.setProblems(problems)
      isPracticing.value = true
      practiceStartTime.value = Date.now()
      
      // 启动计时器
      timer = setInterval(() => {
        practiceTime.value = Math.floor((Date.now() - practiceStartTime.value) / 1000)
      }, 1000)
      
      // 更新流程进度
      if (learningFlowStore.currentFlow) {
        learningFlowStore.updatePhaseProgress('practice', 10, {
          problemsGenerated: problems.length,
          morePractice: true
        })
      }
      
      message.success('更多练习题已生成!')
    }
  } catch (error: any) {
    console.error('生成更多练习题失败:', error)
    message.error('生成练习题失败: ' + (error.message || '未知错误'))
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

const goBack = () => {
  router.back()
}
</script>

<style scoped>
.practice-mode-container {
  padding: 0;
  margin: 0;
  background: #fafafa;
  min-height: 100vh;
}

.problem-content {
  line-height: 1.8;
}

.problem-question h3 {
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

.feedback-card {
  margin-top: 16px;
  background-color: #fafafa;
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
