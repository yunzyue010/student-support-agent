<template>
  <div class="home-container">
    <h1 class="home-title">
      <BookOutlined style="margin-right: 8px; font-size: 32px" />
      智能学习助手
    </h1>

    <!-- 学习功能入口 -->
    <div class="action-buttons">
      <a-button size="large" @click="$router.push('/learn')">
        概念学习
      </a-button>
      <a-button type="primary" size="large" @click="$router.push('/practice')">
        练习模式
      </a-button>
      <a-button size="large" @click="$router.push('/test')">
        测试模式
      </a-button>
      <a-button size="large" @click="$router.push('/review')">
        复习
      </a-button>
      <a-button size="large" @click="$router.push('/path')">
        学习路径
      </a-button>
      <a-button size="large" @click="$router.push('/graph')">
        知识图谱
      </a-button>
      <a-button size="large" @click="$router.push('/chat')">
        开始教学
      </a-button>
      <a-button size="large" @click="$router.push('/learn')">
        查看详情
      </a-button>
    </div>

    <!-- 学习数据概览 -->
    <a-card class="data-overview" title="学习数据概览">
      <a-row :gutter="[16, 16]">
        <a-col :span="6">
          <a-statistic title="学习会话" :value="stats.totalSessions" suffix="次" />
        </a-col>
        <a-col :span="6">
          <a-statistic title="学习时长" :value="stats.totalMinutes" suffix="分钟" />
        </a-col>
        <a-col :span="6">
          <a-statistic title="已学概念" :value="stats.conceptCount" suffix="个" />
        </a-col>
        <a-col :span="6">
          <a-statistic title="平均掌握度" :value="stats.averageMastery" suffix="%" />
        </a-col>
      </a-row>

      <!-- 薄弱概念提醒 -->
      <a-card size="small" title="待复习概念" style="margin-top: 16px">
        <a-list size="small" :data-source="dueReviewConcepts">
          <template #renderItem="{ item }">
            <a-list-item>
              <a-tag color="orange">{{ item.concept_name }}</a-tag>
              <span style="margin-left: 8px">掌握度: {{ item.mastery_level }}%</span>
              <a-button size="small" type="link" @click="quickReview(item.concept_name)">
                立即复习
              </a-button>
            </a-list-item>
          </template>
        </a-list>
        <a-empty v-if="dueReviewConcepts.length === 0" description="暂无待复习内容" />
      </a-card>
    </a-card>

    <!-- 系统状态 -->
    <a-card class="system-status">
      <template #title>
        <div><RocketOutlined style="margin-right: 8px" />系统状态</div>
      </template>
      <a-descriptions :column="3" bordered>
        <a-descriptions-item label="后端服务">
          <a-tag color="green">运行中</a-tag>
        </a-descriptions-item>
        <a-descriptions-item label="当前用户">
          <a-tag>anonymous</a-tag>
        </a-descriptions-item>
        <a-descriptions-item label="前端版本">
          <a-tag>v2.0.0</a-tag>
        </a-descriptions-item>
      </a-descriptions>
    </a-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { BookOutlined, RocketOutlined } from '@ant-design/icons-vue'
import { message } from 'ant-design-vue'
import { studentApi } from '@/api/student.api'

const router = useRouter()
const CURRENT_STUDENT_ID = 'anonymous' // 默认匿名用户

const stats = ref({
  totalSessions: 0,
  totalMinutes: 0,
  conceptCount: 0,
  averageMastery: 0
})

const dueReviewConcepts = ref<any[]>([])

onMounted(async () => {
  await loadStudentData()
})

const loadStudentData = async () => {
  try {
    // 获取学生详情
    const response: any = await studentApi.getStudent(CURRENT_STUDENT_ID)
    const studentData = response.data
    
    if (studentData) {
      stats.value = {
        totalSessions: studentData.statistics?.totalSessions || 0,
        totalMinutes: studentData.statistics?.totalLearningMinutes || 0,
        conceptCount: Object.keys(studentData.concepts || {}).length,
        averageMastery: calculateAverageMastery(studentData.concepts)
      }

      // 获取待复习概念
      const reviewResponse: any = await studentApi.getDueReviewConcepts(CURRENT_STUDENT_ID)
      dueReviewConcepts.value = reviewResponse.data || []
    }
  } catch (error) {
    message.error('加载学习数据失败')
  }
}

const calculateAverageMastery = (concepts: any) => {
  if (!concepts || Object.keys(concepts).length === 0) return 0
  const values = Object.values(concepts) as any[]
  const total = values.reduce((sum, c) => sum + c.masteryLevel, 0)
  return Math.round(total / values.length)
}

const quickReview = (concept: string) => {
  router.push(`/review?topic=${concept}`)
}
</script>

<style scoped>
.home-container {
  padding: 40px;
  background: #fafafa;
  min-height: 100vh;
}

.home-title {
  text-align: center;
  margin-bottom: 30px;
}

.action-buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  justify-content: center;
  margin-bottom: 30px;
}

.action-buttons .ant-btn {
  min-width: 120px;
}

.data-overview {
  max-width: 1400px;
  margin: 0 auto 20px;
}

.system-status {
  max-width: 1400px;
  margin: 0 auto;
}
</style>
