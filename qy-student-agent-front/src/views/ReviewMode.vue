<template>
  <div class="review-mode-container">
    <a-page-header
      @back="goBack"
      :sub-title="topic ? `主题: ${topic}` : '暂无主题记录'"
    >
      <template #title>
        <span><CreditCardOutlined style="margin-right: 8px" />抽认卡复习</span>
      </template>
      <template #extra>
        <a-space>
          <a-tag v-if="isFromCache" color="green">⚡ 缓存加载</a-tag>
          <a-tag color="green">已掌握: {{ masteredCount }}</a-tag>
          <a-tag color="orange">未掌握: {{ unmasteredCount }}</a-tag>
          <a-progress 
            :percent="masteryRate" 
            :status="masteryRate === 100 ? 'success' : 'normal'"
            style="width: 200px"
          />
        </a-space>
      </template>
    </a-page-header>

    <!-- 配置面板 -->
    <a-card v-if="!isReviewing && !isProcessing" style="margin-top: 24px">
      <template #title>
        <span><RocketOutlined style="margin-right: 8px" />复习配置</span>
      </template>
      
      <a-tabs v-model:activeKey="reviewMode">
        <!-- 智能复习：基于遗忘曲线 -->
        <a-tab-pane key="smart" tab="🧠 智能复习">
          <a-alert
            v-if="dueConcepts.length > 0"
            message="根据遗忘曲线，以下概念需要复习"
            :description="`共有 ${dueConcepts.length} 个概念已过期或即将过期`"
            type="warning"
            show-icon
            style="margin-bottom: 16px"
          />
          
          <a-list
            :data-source="dueConcepts"
            :loading="loadingDueConcepts"
            style="max-height: 400px; overflow-y: auto"
          >
            <template #renderItem="{ item }">
              <a-list-item>
                <a-list-item-meta>
                  <template #title>
                    <a-space>
                      <a-tag :color="getSubjectColor(item.subject)">
                        {{ getSubjectIcon(item.subject) }} {{ getSubjectName(item.subject) }}
                      </a-tag>
                      <span>{{ item.conceptName }}</span>
                    </a-space>
                  </template>
                  <template #description>
                    掌握度: {{ item.masteryLevel }}% | 
                    下次复习: {{ formatDate(item.nextReview) }}
                    <span v-if="item.daysOverdue > 0" style="color: red">
                      (已过期 {{ item.daysOverdue }} 天)
                    </span>
                  </template>
                </a-list-item-meta>
                <template #actions>
                  <a-button type="primary" size="small" @click="startSmartReview(item)">
                    开始复习
                  </a-button>
                </template>
              </a-list-item>
            </template>
          </a-list>
          
          <a-empty v-if="dueConcepts.length === 0 && !loadingDueConcepts" description="暂无待复习内容，继续学习新概念吧！" />
        </a-tab-pane>
        
        <!-- 按科目复习 -->
        <a-tab-pane key="subject" tab="📚 按科目">
          <a-row :gutter="16">
            <a-col :span="6" v-for="subject in subjectList" :key="subject.key">
              <a-card hoverable @click="reviewBySubject(subject.key)" style="cursor: pointer">
                <a-statistic
                  :title="subject.icon + ' ' + subject.name"
                  :value="subjectStats[subject.key]?.count || 0"
                  :suffix="`个概念`"
                />
                <div style="margin-top: 8px">
                  <a-tag color="red">{{ subjectStats[subject.key]?.due || 0 }} 个待复习</a-tag>
                  <a-tag color="blue">平均 {{ subjectStats[subject.key]?.avgMastery || 0 }}%</a-tag>
                </div>
              </a-card>
            </a-col>
          </a-row>
        </a-tab-pane>
        
        <!-- 自定义复习 -->
        <a-tab-pane key="custom" tab="✏️ 自定义">
          <a-form :model="configForm" layout="vertical">
            <a-row :gutter="16">
              <a-col :span="12">
                <a-form-item label="复习主题">
                  <a-select 
                    v-model:value="configForm.topic" 
                    show-search
                    :filter-option="filterTopics"
                    placeholder="选择或输入主题"
                    style="width: 100%"
                    allow-clear
                    :not-found-content="learnedTopicsEmpty ? '暂无历史主题，可直接输入新概念' : '无匹配主题'"
                  >
                    <!-- 按科目分组显示历史主题 -->
                    <template v-if="!learnedTopicsEmpty">
                      <a-select-opt-group 
                        v-for="(topics, subject) in groupedHistoryTopics" 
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
                    v-if="learnedTopicsEmpty"
                    message="暂无学习记录"
                    description="你还没有完成任何概念的练习。可以直接在上方输入新概念生成抽认卡，或者先从「概念学习」开始，并完成练习来保存学习记录。"
                    type="info"
                    show-icon
                    style="margin-top: 8px"
                    closable
                  />
                </a-form-item>
              </a-col>
              <a-col :span="12">
                <a-form-item label="卡片数量">
                  <a-input-number v-model:value="configForm.count" :min="5" :max="50" style="width: 100%" />
                </a-form-item>
              </a-col>
            </a-row>
            <a-form-item>
              <a-button type="primary" size="large" @click="startReview" :loading="loading">
                <RocketOutlined style="margin-right: 4px" />开始复习
              </a-button>
            </a-form-item>
          </a-form>
        </a-tab-pane>
      </a-tabs>
    </a-card>

    <!-- AI 生成加载面板 -->
    <AiLoadingPanel
      v-if="isProcessing"
      :title="`正在生成抽认卡: ${configForm.topic}`"
      :steps="processingSteps"
      :current-step="currentProcessingStep"
      hint-text="AI 正在为你生成复习卡片，请稍候..."
      :is-complete="currentProcessingStep === 2"
      :show-streaming-questions="currentProcessingStep === 1"
      :generated-questions="streamingCards"
    />

    <!-- 抽认卡区域 -->
    <div v-else-if="isReviewing" class="flashcard-area">
      <a-row :gutter="24" style="margin-top: 24px">
        <a-col :span="16">
          <div class="flashcard-wrapper">
            <div 
              class="flashcard" 
              :class="{ 'flipped': isFlipped }"
              @click="flipCard"
            >
              <div class="flashcard-face flashcard-front">
                <div class="card-label">问题</div>
                <div class="card-content">
                  <h2>{{ currentCard?.front }}</h2>
                </div>
                <div class="card-hint">点击翻转查看答案</div>
              </div>
              
              <div class="flashcard-face flashcard-back">
                <div class="card-label">答案</div>
                <div class="card-content">
                  <p>{{ currentCard?.back }}</p>
                </div>
                <div class="card-hint">点击下方按钮标记</div>
              </div>
            </div>

            <!-- 操作按钮 -->
            <div class="card-actions">
              <a-space size="large">
                <a-button 
                  size="large" 
                  danger
                  @click="markNotMastered"
                >
                  <CloseCircleOutlined style="margin-right: 4px" />不认识
                </a-button>
                <a-button 
                  size="large" 
                  @click="prevCard"
                  :disabled="currentCardIndex === 0"
                >
                  ← 上一张
                </a-button>
                <a-button 
                  size="large" 
                  @click="nextCard"
                  :disabled="currentCardIndex === flashcards.length - 1"
                >
                  下一张 →
                </a-button>
                <a-button 
                  size="large" 
                  type="primary"
                  @click="markMastered"
                >
                  <CheckCircleOutlined style="margin-right: 4px" />认识
                </a-button>
              </a-space>
            </div>
          </div>
        </a-col>

        <a-col :span="8">
          <!-- 进度信息 -->
          <a-card>
            <template #title>
              <span><BarChartOutlined style="margin-right: 8px" />复习进度</span>
            </template>
            <a-statistic title="当前进度" :value="currentCardIndex + 1" :suffix="`/ ${flashcards.length}`" />
            <a-divider style="margin: 12px 0" />
            <a-statistic title="已掌握" :value="masteredCount" :value-style="{ color: '#3f8600' }" />
            <a-divider style="margin: 12px 0" />
            <a-statistic title="掌握率" :value="masteryRate" :precision="1" suffix="%" />
          </a-card>

          <!-- 卡片列表 -->
          <a-card style="margin-top: 16px">
            <template #title>
              <span><FileTextOutlined style="margin-right: 8px" />卡片列表</span>
            </template>
            <div class="card-list">
              <a-tag
                v-for="(card, idx) in flashcards"
                :key="card.id"
                :color="getCardTagColor(idx)"
                @click="jumpToCard(idx)"
                style="margin: 4px; cursor: pointer"
              >
                {{ idx + 1 }}
              </a-tag>
            </div>
          </a-card>

          <LearningStatusBar :student-id="studentId" style="margin-top: 16px" />
        </a-col>
      </a-row>
    </div>

    <!-- 复习完成总结 -->
    <a-modal
      v-model:open="showSummary"
      width="700px"
      :footer="null"
    >
      <template #title>
        <span><TrophyOutlined style="margin-right: 8px" />复习完成!</span>
      </template>
      <a-result
        :status="masteryRate >= 80 ? 'success' : 'warning'"
        title="复习已完成!"
        :sub-title="`掌握率: ${masteryRate}%`"
      >
        <template #extra>
          <a-space>
            <a-button type="primary" @click="reviewNotMastered" v-if="unmasteredCount > 0">
              <BookOutlined style="margin-right: 4px" />复习未掌握卡片
            </a-button>
            <a-button @click="restartReview">
              <ReloadOutlined style="margin-right: 4px" />重新开始
            </a-button>
            <a-button @click="goBack">
              返回
            </a-button>
          </a-space>
        </template>
      </a-result>

      <a-row :gutter="16" style="margin-top: 24px">
        <a-col :span="12">
          <a-card>
            <a-statistic title="总卡片数" :value="flashcards.length" />
          </a-card>
        </a-col>
        <a-col :span="12">
          <a-card>
            <a-statistic title="已掌握" :value="masteredCount" :value-style="{ color: '#3f8600' }" />
          </a-card>
        </a-col>
        <a-col :span="12" style="margin-top: 16px">
          <a-card>
            <a-statistic title="未掌握" :value="unmasteredCount" :value-style="{ color: '#cf1322' }" />
          </a-card>
        </a-col>
        <a-col :span="12" style="margin-top: 16px">
          <a-card>
            <a-statistic title="掌握率" :value="masteryRate" :precision="1" suffix="%" />
          </a-card>
        </a-col>
      </a-row>

      <!-- 未掌握卡片列表 -->
      <a-card v-if="notMasteredCards.length > 0" style="margin-top: 16px">
        <template #title>
          <span><CloseCircleOutlined style="margin-right: 8px" />未掌握卡片</span>
        </template>
        <a-list :data-source="notMasteredCards" size="small">
          <template #renderItem="{ item }">
            <a-list-item>
              <a-list-item-meta :title="item.front" :description="item.back" />
            </a-list-item>
          </template>
        </a-list>
      </a-card>
    </a-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import { toolsApi } from '@/api/tools.api'
import { studentApi } from '@/api/student.api'
import { usePracticeStore } from '@/stores/practice.store'
import { useStudentStore } from '@/stores/student.store'
import LearningStatusBar from '@/components/LearningStatusBar.vue'
import AiLoadingPanel from '@/components/AiLoadingPanel.vue'
import { 
  CreditCardOutlined,
  RocketOutlined,
  CloseCircleOutlined,
  CheckCircleOutlined,
  BarChartOutlined,
  FileTextOutlined,
  TrophyOutlined,
  ReloadOutlined,
  BookOutlined
} from '@ant-design/icons-vue'

const route = useRoute()
const router = useRouter()
const practiceStore = usePracticeStore()
const studentStore = useStudentStore()

// 默认匿名用户
const CURRENT_STUDENT_ID = 'anonymous'
const studentId = CURRENT_STUDENT_ID
const topic = ref(route.query.topic as string || '')

const loading = ref(false)
const loadingDueConcepts = ref(false)
const isReviewing = ref(false)
const isFlipped = ref(false)
const showSummary = ref(false)
const reviewMode = ref('smart')  // 默认智能复习
const isFromCache = ref(false)

// AI 生成加载状态
const isProcessing = ref(false)
const currentProcessingStep = ref(0)
const processingSteps = [
  '分析知识点重点...',
  'AI 正在生成抽认卡...',
  '整理卡片内容...',
]

// 流式展示的卡片列表
const streamingCards = ref<any[]>([])

const configForm = ref({
  topic: topic.value,
  count: 10
})

// 科目相关数据
const dueConcepts = ref<any[]>([])
const subjectStats = ref<Record<string, any>>({})
const subjectList = [
  { key: 'math', name: '数学', icon: '📐' },
  { key: 'physics', name: '物理', icon: '⚡' },
  { key: 'chemistry', name: '化学', icon: '🧪' },
  { key: 'english', name: '英语', icon: '📖' }
]

// 历史主题分组（从已学主题获取）
const learnedTopics = ref<any[]>([])

const groupedHistoryTopics = computed(() => {
  const groups: Record<string, any[]> = {}
  
  // 从已学主题中提取历史主题
  const allTopics = learnedTopics.value.map(t => ({
    name: t.name,
    masteryLevel: t.masteryLevel || 0,
    subject: t.subject || 'general'
  }))
  
  // 按科目分组
  allTopics.forEach(topic => {
    const subject = topic.subject || 'general'
    if (!groups[subject]) groups[subject] = []
    groups[subject].push(topic)
  })
  
  return groups
})

// 检查是否有历史主题
const learnedTopicsEmpty = computed(() => {
  return learnedTopics.value.length === 0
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

const currentCardIndex = ref(0)
const reviewStartTime = ref(0)
const reviewTime = ref(0)
let timer: any = null

const flashcards = computed(() => practiceStore.flashcards)
const currentCard = computed(() => practiceStore.currentFlashcard)

const masteredCount = computed(() => {
  return practiceStore.masteredCards.size
})

const unmasteredCount = computed(() => {
  return flashcards.value.length - masteredCount.value
})

const masteryRate = computed(() => {
  if (flashcards.value.length === 0) return 0
  return (masteredCount.value / flashcards.value.length) * 100
})

const notMasteredCards = computed(() => {
  return flashcards.value.filter(card => !practiceStore.masteredCards.has(card.id))
})

onMounted(async () => {
  await studentStore.loadStudentDetail(studentId)
  if (topic.value) {
    configForm.value.topic = topic.value
  }
  
  // 加载已学主题和待复习概念
  await loadLearnedTopics()
  await loadDueConcepts()
  await loadSubjectStats()
})

const loadLearnedTopics = async () => {
  try {
    console.log('📚 开始加载已学主题, studentId:', studentId)
    const response: any = await studentApi.getLearnedTopics(studentId)
    console.log('📚 已学主题 API 响应:', response)
    
    if (response.success && response.data) {
      learnedTopics.value = response.data.map((topic: any) => ({
        name: topic.name || topic.conceptName || topic.topic,
        masteryLevel: topic.masteryLevel || 0,
        subject: topic.subject || 'general'
      }))
      console.log('✅ 已学主题加载成功:', learnedTopics.value.length, '个')
    } else {
      console.warn('⚠️ 已学主题加载失败或无数据:', response)
      learnedTopics.value = []
    }
  } catch (error) {
    console.error('❌ 加载已学主题失败:', error)
    learnedTopics.value = []
  }
}

const loadDueConcepts = async () => {
  loadingDueConcepts.value = true
  try {
    console.log('📅 开始加载待复习概念, studentId:', studentId)
    const response: any = await studentApi.getDueReviewConcepts(studentId)
    console.log(' 待复习概念 API 响应:', response)
    
    if (response.success && response.data) {
      dueConcepts.value = response.data.map((c: any) => ({
        name: c.name || c.conceptName,
        conceptName: c.name || c.conceptName,
        subject: c.subject || 'general',
        masteryLevel: c.masteryLevel || 0,
        nextReview: c.nextReview ? new Date(c.nextReview) : null,
        daysOverdue: c.daysOverdue || 0
      }))
      console.log('✅ 待复习概念加载成功:', dueConcepts.value.length, '个')
    } else {
      console.warn('⚠️ 待复习概念加载失败或无数据:', response)
      dueConcepts.value = []
    }
  } catch (error) {
    console.error(' 加载待复习概念失败:', error)
    dueConcepts.value = []
  } finally {
    loadingDueConcepts.value = false
  }
}

const loadSubjectStats = async () => {
  try {
    console.log('📊 开始加载科目统计, studentId:', studentId)
    const response: any = await studentApi.getSubjectStats(studentId)
    console.log('📊 科目统计 API 响应:', response)
    
    if (response.success && response.data) {
      // 将后端返回的数据格式转换为前端需要的格式
      const stats = response.data
      subjectStats.value = {}
      
      Object.keys(stats).forEach(subject => {
        const stat = stats[subject]
        subjectStats.value[subject] = {
          count: stat.count || 0,
          avgMastery: stat.averageMastery || stat.avgMastery || 0,
          due: stat.dueReviewCount || stat.due || 0
        }
      })
      
      console.log('✅ 科目统计加载成功:', subjectStats.value)
    } else {
      console.warn('️ 科目统计加载失败或无数据:', response)
      subjectStats.value = {}
    }
  } catch (error) {
    console.error('❌ 加载科目统计失败:', error)
    subjectStats.value = {}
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

const formatDate = (date: Date | null): string => {
  if (!date) return '未设置'
  const d = new Date(date)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

const startSmartReview = async (concept: any) => {
  configForm.value.topic = concept.conceptName || concept.name
  reviewMode.value = 'custom'
  message.info(`开始复习: ${concept.conceptName || concept.name}`)
  
  // 自动生成基于历史错误的智能卡片
  await generateSmartFlashcards(concept)
}

const generateSmartFlashcards = async (concept: any) => {
  // 进入加载状态
  isProcessing.value = true
  currentProcessingStep.value = 0
  try {
    // 步骤1: 分析知识点
    currentProcessingStep.value = 0
    await new Promise(resolve => setTimeout(resolve, 500))

    // 步骤2: 调用真实 API 生成抽认卡
    currentProcessingStep.value = 1
    
    const conceptName = concept.conceptName || concept.name
    const response: any = await toolsApi.createFlashcards(
      conceptName,
      configForm.value.count
    )

    if (response.success) {
      const cards = response.data.flashcards.map((card: any) => ({
        id: card.id,
        front: card.front,
        back: card.back,
        category: card.category,
        difficulty: card.difficulty,
        mastered: false
      }))

      // 流式展示卡片（逐张显示）
      for (let i = 0; i < cards.length; i++) {
        streamingCards.value.push({
          id: cards[i].id,
          question: cards[i].front,
          type: 'flashcard'
        })
        // 每张卡片间隔 300ms 显示
        await new Promise(resolve => setTimeout(resolve, 300))
      }

      practiceStore.setFlashcards(cards)
      isReviewing.value = true
      isFromCache.value = response.cached === true
      reviewStartTime.value = Date.now()
      
      timer = setInterval(() => {
        reviewTime.value = Math.floor((Date.now() - reviewStartTime.value) / 1000)
      }, 1000)
      
      message.success(response.cached ? `抽认卡从缓存加载! 共 ${cards.length} 张` : `抽认卡已生成! 共 ${cards.length} 张`)
    }
  } catch (error) {
    console.error('生成抽认卡失败:', error)
    message.error('生成抽认卡失败')
  } finally {
    // 步骤3: 整理卡片
    currentProcessingStep.value = 2
    await new Promise(resolve => setTimeout(resolve, 300))
    isProcessing.value = false
    loading.value = false
    // 清空流式展示的卡片
    streamingCards.value = []
  }
}

const reviewBySubject = (subject: string) => {
  message.info(`开始复习${getSubjectName(subject)}科目`)
  // TODO: 加载该科目所有待复习概念
  reviewMode.value = 'custom'
}

const startReview = async () => {
  if (!configForm.value.topic) {
    message.warning('请输入复习主题')
    return
  }

  // 进入加载状态
  isProcessing.value = true
  currentProcessingStep.value = 0
  try {
    // 步骤1: 分析知识点
    currentProcessingStep.value = 0
    await new Promise(resolve => setTimeout(resolve, 500))

    // 步骤2: 调用真实 API 生成抽认卡
    currentProcessingStep.value = 1
    
    const response: any = await toolsApi.createFlashcards(
      configForm.value.topic,
      configForm.value.count
    )

    if (response.success) {
      console.log('📦 后端返回的抽认卡数据:', response.data)
      
      const cards = response.data.flashcards.map((card: any) => ({
        id: card.id,
        front: card.front,
        back: card.back,
        category: card.category,
        difficulty: card.difficulty,
        mastered: false
      }))
      
      console.log('✅ 处理后的抽认卡:', cards)

      // 流式展示卡片（逐张显示）
      for (let i = 0; i < cards.length; i++) {
        streamingCards.value.push({
          id: cards[i].id,
          question: cards[i].front,
          type: 'flashcard'
        })
        // 每张卡片间隔 300ms 显示
        await new Promise(resolve => setTimeout(resolve, 300))
      }

      practiceStore.setFlashcards(cards)
      isReviewing.value = true
      isFromCache.value = response.cached === true
      reviewStartTime.value = Date.now()
      
      // 启动计时器
      timer = setInterval(() => {
        reviewTime.value = Math.floor((Date.now() - reviewStartTime.value) / 1000)
      }, 1000)
      
      message.success(response.cached ? `抽认卡从缓存加载! 共 ${cards.length} 张` : `抽认卡已生成! 共 ${cards.length} 张`)
    }
  } catch (error: any) {
    console.error('生成抽认卡失败:', error)
    message.error('生成抽认卡失败')
  } finally {
    // 步骤3: 整理卡片
    currentProcessingStep.value = 2
    await new Promise(resolve => setTimeout(resolve, 300))
    isProcessing.value = false
    loading.value = false
    // 清空流式展示的卡片
    streamingCards.value = []
  }
}

const flipCard = () => {
  isFlipped.value = !isFlipped.value
}

const markMastered = async () => {
  if (currentCard.value) {
    practiceStore.markCardMastered(currentCard.value.id)
    message.success('已标记为掌握')
    
    // 更新知识图谱
    try {
      await studentApi.recordPracticeResult(studentId, {
        conceptName: configForm.value.topic,
        mastered: true,
        duration: reviewTime.value
      })
      console.log('✅ 知识图谱已更新 (掌握)')
    } catch (error: any) {
      console.error('❌ 更新知识图谱失败:', error)
    }
    
    nextCard()
  }
}

const markNotMastered = async () => {
  message.info('已标记为未掌握,继续加油!')
  
  // 更新知识图谱
  try {
    await studentApi.recordPracticeResult(studentId, {
      conceptName: configForm.value.topic,
      mastered: false,
      duration: reviewTime.value
    })
    console.log('✅ 知识图谱已更新 (未掌握)')
  } catch (error: any) {
    console.error('❌ 更新知识图谱失败:', error)
  }
  
  nextCard()
}

const nextCard = () => {
  if (currentCardIndex.value < flashcards.value.length - 1) {
    practiceStore.nextCard()
    currentCardIndex.value = practiceStore.currentCardIndex
    isFlipped.value = false
  } else {
    // 复习完成
    showSummary.value = true
  }
}

const prevCard = () => {
  if (currentCardIndex.value > 0) {
    practiceStore.prevCard()
    currentCardIndex.value = practiceStore.currentCardIndex
    isFlipped.value = false
  }
}

const jumpToCard = (index: number) => {
  currentCardIndex.value = index
  practiceStore.currentCardIndex = index
  isFlipped.value = false
}

const getCardTagColor = (index: number) => {
  if (index === currentCardIndex.value) return 'blue'
  if (practiceStore.masteredCards.has(flashcards.value[index]?.id)) return 'green'
  return 'default'
}

const reviewNotMastered = () => {
  // 只复习未掌握的卡片
  const notMastered = notMasteredCards.value
  practiceStore.setFlashcards(notMastered)
  currentCardIndex.value = 0
  showSummary.value = false
  message.info('开始复习未掌握卡片')
}

const restartReview = () => {
  if (timer) clearInterval(timer)
  practiceStore.reset()
  isReviewing.value = false
  showSummary.value = false
  isFlipped.value = false
  currentCardIndex.value = 0
  reviewTime.value = 0
}

const goBack = () => {
  router.back()
}
</script>

<style scoped>
.review-mode-container {
  padding: 0;
  margin: 0;
  background: #fafafa;
  min-height: 100vh;
}

.flashcard-area {
  margin-top: 24px;
}

.flashcard-wrapper {
  perspective: 1000px;
}

.flashcard {
  position: relative;
  width: 100%;
  height: 400px;
  transition: transform 0.6s;
  transform-style: preserve-3d;
  cursor: pointer;
}

.flashcard.flipped {
  transform: rotateY(180deg);
}

.flashcard-face {
  position: absolute;
  width: 100%;
  height: 100%;
  backface-visibility: hidden;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  padding: 40px;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.flashcard-front {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.flashcard-back {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: white;
  transform: rotateY(180deg);
}

.card-label {
  position: absolute;
  top: 20px;
  left: 20px;
  font-size: 14px;
  opacity: 0.8;
}

.card-content {
  text-align: center;
  max-width: 100%;
  overflow-y: auto;
}

.card-content h2 {
  font-size: 32px;
  margin: 0;
}

.card-content p {
  font-size: 20px;
  line-height: 1.6;
  margin: 0;
}

.card-hint {
  position: absolute;
  bottom: 20px;
  font-size: 14px;
  opacity: 0.7;
}

.card-actions {
  margin-top: 32px;
  text-align: center;
}

.card-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
</style>
