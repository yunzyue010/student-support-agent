<template>
  <div class="learning-path-container">
    <a-page-header
      @back="goBack"
      :sub-title="`为学生 ${studentName} 推荐`"
    >
      <template #title>
        <span><CompassOutlined style="margin-right: 8px" />个性化学习路径</span>
      </template>
      <template #extra>
        <a-space>
          <a-tag v-if="isFromCache" color="green">⚡ 缓存加载</a-tag>
          <a-button @click="regeneratePath" :loading="loading">
            <ReloadOutlined style="margin-right: 4px" />重新生成
          </a-button>
        </a-space>
      </template>
    </a-page-header>

    <!-- 路径配置 -->
    <a-card v-if="!learningPath" style="margin-top: 24px">
      <template #title>
        <span><RocketOutlined style="margin-right: 8px" />生成学习路径</span>
      </template>
      
      <!-- 智能目标推荐 -->
      <a-alert
        v-if="recommendedGoals.length > 0"
        message="🎯 学习目标推荐"
        type="info"
        show-icon
        style="margin-bottom: 16px"
      >
        <template #description>
          <div>
            <p style="margin-bottom: 8px">基于你的知识图谱，建议优先提升以下薄弱概念：</p>
            <a-space wrap>
              <a-tag
                v-for="goal in recommendedGoals.slice(0, 5)"
                :key="goal.conceptName"
                :color="getSubjectColor(goal.subject)"
                @click="selectGoal(goal)"
                style="cursor: pointer"
              >
                {{ getSubjectIcon(goal.subject) }} {{ goal.conceptName }} 
                <span style="margin-left: 4px; opacity: 0.7">({{ goal.masteryLevel }}%)</span>
              </a-tag>
            </a-space>
          </div>
        </template>
      </a-alert>
      
      <a-form :model="configForm" layout="vertical">
        <!-- 聚焦科目 -->
        <a-form-item label="聚焦科目" style="margin-bottom: 16px">
          <a-select 
            v-model:value="configForm.focusSubjects" 
            mode="multiple" 
            placeholder="选择要重点提升的科目"
            style="width: 100%"
          >
            <a-select-option value="math">📐 数学</a-select-option>
            <a-select-option value="physics">⚡ 物理</a-select-option>
            <a-select-option value="chemistry">🧪 化学</a-select-option>
            <a-select-option value="english">📖 英语</a-select-option>
          </a-select>
        </a-form-item>
        
        <a-row :gutter="16">
          <a-col :span="12">
            <a-form-item label="学习目标">
              <a-input v-model:value="configForm.goal" placeholder="例如: 掌握函数概念，或选择上方推荐" />
            </a-form-item>
          </a-col>
          <a-col :span="12">
            <a-form-item label="时间框架">
              <a-select v-model:value="configForm.timeFrame" style="width: 100%">
                <a-select-option value="week">1周</a-select-option>
                <a-select-option value="month">1个月</a-select-option>
                <a-select-option value="quarter">1个季度</a-select-option>
              </a-select>
            </a-form-item>
          </a-col>
        </a-row>
        
        <a-form-item>
          <a-space>
            <a-button type="primary" size="large" @click="generatePath" :loading="loading">
              <RocketOutlined style="margin-right: 4px" />生成学习路径
            </a-button>
            <a-button size="large" @click="generateSmartPath" :loading="loading">
              <ThunderboltOutlined style="margin-right: 4px" />自动生成路径
            </a-button>
          </a-space>
        </a-form-item>
      </a-form>
    </a-card>

    <!-- 学习路径展示 -->
    <div v-else>
      <!-- 路径概览 -->
      <a-card style="margin-top: 24px">
        <a-descriptions :column="3" bordered>
          <a-descriptions-item label="学习目标">{{ learningPath.goal }}</a-descriptions-item>
          <a-descriptions-item label="预计完成">{{ learningPath.path.estimatedCompletion }}</a-descriptions-item>
          <a-descriptions-item label="阶段数">{{ learningPath.path.phases.length }}</a-descriptions-item>
        </a-descriptions>
      </a-card>

      <!-- 里程碑 -->
      <a-card style="margin-top: 16px">
        <template #title>
          <span><TrophyOutlined style="margin-right: 8px" />里程碑</span>
        </template>
        <a-space wrap>
          <a-tag v-for="(milestone, idx) in learningPath.path.milestones" :key="idx" color="purple">
            {{ milestone }}
          </a-tag>
        </a-space>
      </a-card>

      <!-- 学习阶段时间轴 -->
      <a-card style="margin-top: 16px">
        <template #title>
          <span><BookOutlined style="margin-right: 8px" />学习阶段</span>
        </template>
        <a-timeline>
          <a-timeline-item 
            v-for="(phase, idx) in learningPath.path.phases" 
            :key="idx"
            :color="getPhaseColor(idx)"
          >
            <a-card :title="phase.phase" :head-style="{ fontWeight: 'bold' }">
              <template #extra>
                <a-tag :color="getPhaseColor(idx)">{{ phase.focus }}</a-tag>
              </template>
              
              <a-list
                item-layout="horizontal"
                :data-source="phase.activities"
              >
                <template #renderItem="{ item }">
                  <a-list-item>
                    <a-list-item-meta>
                      <template #title>
                        <a-space>
                          <a-button type="primary" size="small" @click="startActivity(item, phase)">
                            <PlayCircleOutlined style="margin-right: 4px" />开始活动
                          </a-button>
                          <span>{{ item }}</span>
                        </a-space>
                      </template>
                    </a-list-item-meta>
                  </a-list-item>
                </template>
              </a-list>
            </a-card>
          </a-timeline-item>
        </a-timeline>
      </a-card>

      <!-- 学习建议 -->
      <a-card style="margin-top: 16px">
        <template #title>
          <span><BulbOutlined style="margin-right: 8px" />学习建议</span>
        </template>
        <a-alert
          message="个性化建议"
          :description="getPersonalizedAdvice()"
          type="info"
          show-icon
        />
      </a-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import { toolsApi, studentApi } from '@/api/tools.api'
import { useStudentStore } from '@/stores/student.store'
import { 
  CompassOutlined,
  ReloadOutlined,
  RocketOutlined,
  TrophyOutlined,
  BookOutlined,
  PlayCircleOutlined,
  BulbOutlined,
  ThunderboltOutlined
} from '@ant-design/icons-vue'

const route = useRoute()
const router = useRouter()
const studentStore = useStudentStore()

// 默认匿名用户
const CURRENT_STUDENT_ID = 'anonymous'
const studentId = CURRENT_STUDENT_ID
const loading = ref(false)
const learningPath = ref<any>(null)
const isFromCache = ref(false)

const configForm = ref({
  goal: '',
  timeFrame: 'month',
  focusSubjects: [] as string[]
})

// 智能推荐数据
const recommendedGoals = ref<any[]>([])
const weakConcepts = ref<any[]>([])
const subjectStats = ref<Record<string, any>>({})

const studentName = computed(() => studentStore.currentStudent?.name || '')

onMounted(async () => {
  await studentStore.loadStudentDetail(studentId)
  
  // 加载薄弱概念和推荐目标
  await loadRecommendations()
  
  // 自动生成路径
  await generateSmartPath()
})

const loadRecommendations = async () => {
  try {
    // 加载薄弱概念
    const weakResponse: any = await studentApi.getWeakConcepts(studentId)
    if (weakResponse.success) {
      weakConcepts.value = weakResponse.data || []
      
      // 将薄弱概念作为推荐目标
      recommendedGoals.value = weakConcepts.value
        .filter((c: any) => c.masteryLevel < 60)
        .sort((a: any, b: any) => a.masteryLevel - b.masteryLevel)
        .slice(0, 5)
    }
    
    // 加载科目统计
    const statsResponse: any = await studentApi.getSubjectStats(studentId)
    if (statsResponse.success) {
      subjectStats.value = statsResponse.data || {}
      
      // 自动选择薄弱科目
      const weakSubjects = Object.entries(subjectStats.value)
        .filter(([_, stats]: [string, any]) => stats.averageMastery < 60)
        .map(([subject, _]) => subject)
      
      if (weakSubjects.length > 0) {
        configForm.value.focusSubjects = weakSubjects
      }
    }
  } catch (error) {
    console.error('加载推荐数据失败:', error)
  }
}

const selectGoal = (goal: any) => {
  configForm.value.goal = `掌握${goal.conceptName}（当前掌握度：${goal.masteryLevel}%）`
  message.success(`已选择：${goal.conceptName}`)
}

const generateSmartPath = async () => {
  loading.value = true
  try {
    // 使用薄弱概念自动生成路径
    const topics = weakConcepts.value
      .filter((c: any) => c.masteryLevel < 60)
      .slice(0, 5)
      .map((c: any) => c.conceptName)
    
    if (topics.length === 0) {
      message.info('太棒了！目前没有薄弱概念，建议复习已学内容')
      await generatePath()
      return
    }
    
    const response: any = await toolsApi.recommendPath(
      studentId,
      `强化薄弱概念：${topics.join('、')}`,
      configForm.value.timeFrame,
      {
        focusSubjects: configForm.value.focusSubjects.length > 0 
          ? configForm.value.focusSubjects 
          : ['all'],
        weakConcepts: weakConcepts.value.slice(0, 5),
        autoGenerate: true
      }
    )

    if (response.success) {
      learningPath.value = response.data
      isFromCache.value = response.cached === true
      message.success(response.cached ? '学习路径从缓存加载！' : '智能学习路径已生成！')
    }
  } catch (error: any) {
    message.error('生成学习路径失败')
  } finally {
    loading.value = false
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

const generatePath = async () => {
  loading.value = true
  try {
    const response: any = await toolsApi.recommendPath(
      studentId,
      configForm.value.goal || '系统学习',
      configForm.value.timeFrame
    )

    if (response.success) {
      learningPath.value = response.data
      isFromCache.value = response.cached === true
      message.success(response.cached ? '学习路径从缓存加载!' : '学习路径已生成!')
    }
  } catch (error: any) {
    message.error('生成学习路径失败')
  } finally {
    loading.value = false
  }
}

const regeneratePath = async () => {
  await generatePath()
}

const getPhaseColor = (index: number | string) => {
  const numIndex = typeof index === 'string' ? parseInt(index, 10) : index
  const colors = ['green', 'blue', 'orange', 'purple']
  return colors[numIndex % colors.length]
}

const startActivity = (activity: string, _phase: any) => {
  // 根据活动类型跳转到相应页面
  if (activity.includes('学习') || activity.includes('讲解')) {
    message.info('即将跳转到概念学习页面')
    router.push('/learn')
  } else if (activity.includes('练习')) {
    message.info('即将跳转到练习页面')
    router.push('/practice')
  } else if (activity.includes('测试')) {
    message.info('即将跳转到测试页面')
    router.push('/test')
  } else {
    message.info('活动类型: ' + activity)
  }
}

const getPersonalizedAdvice = (): string => {
  const weakConcepts = studentStore.weakConcepts
  const strongConcepts = studentStore.strongConcepts
  
  let advice = ''
  
  if (weakConcepts.length > 0) {
    advice += `你的薄弱概念是: ${weakConcepts.slice(0, 3).join('、')}。建议优先复习这些概念。\n\n`
  }
  
  if (strongConcepts.length > 0) {
    advice += `你的强项是: ${strongConcepts.slice(0, 3).join('、')}。可以尝试更高难度的内容。\n\n`
  }
  
  const attentionSpan = studentStore.currentStudent?.preferences?.attentionSpanMinutes || 25
  advice += `你的注意力集中时间为${attentionSpan}分钟,建议采用番茄工作法,每学习${attentionSpan}分钟休息5分钟。`
  
  return advice
}

const goBack = () => {
  router.back()
}
</script>

<style scoped>
.learning-path-container {
  padding: 0;
  margin: 0;
  background: #fafafa;
  min-height: 100vh;
}

:deep(.ant-timeline-item-content) {
  min-height: 200px;
}
</style>
