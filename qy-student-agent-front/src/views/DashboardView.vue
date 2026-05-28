<template>
  <div class="dashboard-container">
    <!-- 顶部标题 -->
    <div class="dashboard-header">
      <h2><LineChartOutlined style="margin-right: 8px" />学习数据报表</h2>
      <a-space>
        <a-select v-model:value="reportPeriod" style="width: 120px" @change="loadStats">
          <a-select-option value="week">本周</a-select-option>
          <a-select-option value="month">本月</a-select-option>
          <a-select-option value="all">全部</a-select-option>
        </a-select>
        <a-button type="primary" @click="generateReport" :loading="reportLoading">
          <template #icon><FileTextOutlined /></template>
          生成学习报告
        </a-button>
      </a-space>
    </div>

    <!-- 统计卡片 -->
    <a-row :gutter="[16, 16]" class="stats-row">
      <a-col :span="6">
        <a-card hoverable class="stat-card">
          <a-statistic title="学生总数" :value="stats.totalStudents" suffix="人">
            <template #prefix>
              <TeamOutlined style="font-size: 24px" />
            </template>
          </a-statistic>
        </a-card>
      </a-col>
      <a-col :span="6">
        <a-card hoverable class="stat-card">
          <a-statistic title="学习会话" :value="stats.totalSessions" suffix="次">
            <template #prefix>
              <BookOutlined style="font-size: 24px" />
            </template>
          </a-statistic>
        </a-card>
      </a-col>
      <a-col :span="6">
        <a-card hoverable class="stat-card">
          <a-statistic title="学习时长" :value="stats.totalMinutes" suffix="分钟">
            <template #prefix>
              <ClockCircleOutlined style="font-size: 24px" />
            </template>
          </a-statistic>
        </a-card>
      </a-col>
      <a-col :span="6">
        <a-card hoverable class="stat-card">
          <a-statistic title="掌握概念数" :value="masteredConcepts" suffix="个">
            <template #prefix>
              <AimOutlined style="font-size: 24px" />
            </template>
          </a-statistic>
        </a-card>
      </a-col>
    </a-row>

    <!-- 成就系统 -->
    <a-card class="achievements-card" style="margin-bottom: 16px">
      <template #title>
        <TrophyOutlined style="margin-right: 8px" />成就系统
      </template>
      <a-row :gutter="[16, 16]">
        <a-col :span="6">
          <a-card hoverable class="achievement-card" :class="{ 'achieved': achievements.streakDays > 0 }">
            <div class="achievement-icon"><FireOutlined /></div>
            <div class="achievement-info">
              <div class="achievement-name">连续学习</div>
              <div class="achievement-value">{{ achievements.streakDays }} 天</div>
              <a-progress :percent="Math.min(achievements.streakDays / 7 * 100, 100)" size="small" />
              <div class="achievement-desc">目标：7天</div>
            </div>
          </a-card>
        </a-col>
        <a-col :span="6">
          <a-card hoverable class="achievement-card" :class="{ 'achieved': achievements.totalHours >= 10 }">
            <div class="achievement-icon"><ClockCircleOutlined /></div>
            <div class="achievement-info">
              <div class="achievement-name">学习时长</div>
              <div class="achievement-value">{{ achievements.totalHours }} 小时</div>
              <a-progress :percent="Math.min(achievements.totalHours / 10 * 100, 100)" size="small" />
              <div class="achievement-desc">目标：10小时</div>
            </div>
          </a-card>
        </a-col>
        <a-col :span="6">
          <a-card hoverable class="achievement-card" :class="{ 'achieved': achievements.masteredConcepts >= 5 }">
            <div class="achievement-icon"><StarOutlined /></div>
            <div class="achievement-info">
              <div class="achievement-name">掌握概念</div>
              <div class="achievement-value">{{ achievements.masteredConcepts }} 个</div>
              <a-progress :percent="Math.min(achievements.masteredConcepts / 5 * 100, 100)" size="small" />
              <div class="achievement-desc">目标：5个</div>
            </div>
          </a-card>
        </a-col>
        <a-col :span="6">
          <a-card hoverable class="achievement-card" :class="{ 'achieved': achievements.testPassRate >= 80 }">
            <div class="achievement-icon"><CheckCircleOutlined /></div>
            <div class="achievement-info">
              <div class="achievement-name">测试通过率</div>
              <div class="achievement-value">{{ achievements.testPassRate }}%</div>
              <a-progress :percent="achievements.testPassRate" size="small" />
              <div class="achievement-desc">目标：80%</div>
            </div>
          </a-card>
        </a-col>
      </a-row>
    </a-card>

    <!-- 薄弱概念预警 -->
    <a-alert
      v-if="weakConcepts.length > 0"
      type="warning"
      show-icon
      style="margin-bottom: 16px"
    >
      <template #message>
        <span><WarningOutlined style="margin-right: 8px" />薄弱概念预警（{{ weakConcepts.length }} 个）</span>
      </template>
      <template #description>
        <a-space wrap>
          <a-tag 
            v-for="concept in weakConcepts" 
            :key="concept.name"
            color="red"
            style="cursor: pointer"
            @click="reviewConcept(concept.name)"
          >
            {{ concept.name }} ({{ concept.mastery }}%)
          </a-tag>
        </a-space>
        <div style="margin-top: 8px">
          <a-button size="small" type="primary" @click="startWeakPractice">
            开始强化练习
          </a-button>
        </div>
      </template>
    </a-alert>

    <!-- 图表区域 -->
    <a-row :gutter="[16, 16]" class="chart-row">
      <a-col :span="16">
        <a-card>
          <template #title>
            <LineChartOutlined style="margin-right: 8px" />学习趋势
          </template>
          <v-chart class="chart" :option="activityChartOption" autoresize />
        </a-card>
      </a-col>
      <a-col :span="8">
        <a-card>
          <template #title>
            <PieChartOutlined style="margin-right: 8px" />知识掌握度分布
          </template>
          <v-chart class="chart" :option="masteryChartOption" autoresize />
        </a-card>
      </a-col>
    </a-row>

    <!-- 最近学习记录 -->
    <a-card class="history-card">
      <template #title>
        <FileTextOutlined style="margin-right: 8px" />最近学习记录
      </template>
      <a-table 
        :columns="columns" 
        :data-source="recentActivity" 
        :pagination="false"
        row-key="date"
      >
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'avgScore'">
            <a-tag :color="getScoreColor(record.avgScore)">
              {{ record.avgScore }}分
            </a-tag>
          </template>
          <template v-else-if="column.key === 'status'">
            <a-tag :color="record.sessions > 0 ? 'green' : 'default'">
              {{ record.sessions > 0 ? '活跃' : '无活动' }}
            </a-tag>
          </template>
        </template>
      </a-table>
    </a-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { BarChart, LineChart, PieChart } from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent
} from 'echarts/components'
import { useStudentStore } from '@/stores/student.store'
import axios from 'axios'
import { 
  TeamOutlined, 
  BookOutlined, 
  ClockCircleOutlined, 
  AimOutlined,
  TrophyOutlined,
  WarningOutlined,
  LineChartOutlined,
  PieChartOutlined,
  FileTextOutlined,
  FireOutlined,
  StarOutlined,
  CheckCircleOutlined
} from '@ant-design/icons-vue'

use([
  CanvasRenderer,
  BarChart,
  LineChart,
  PieChart,
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent
])

const router = useRouter()
const studentStore = useStudentStore()
const reportPeriod = ref('week')
const reportLoading = ref(false)

interface Concept {
  mastery: number
  conceptName: string
  [key: string]: any
}

interface StudentStats {
  concepts?: Concept[]
  [key: string]: any
}

interface RecentActivity {
  date: string
  sessions: number
  minutes: number
  avgScore: number
}

interface Stats {
  totalStudents: number
  totalSessions: number
  totalMinutes: number
  recentActivity: RecentActivity[]
  studentStats: StudentStats | null
}

const stats = ref<Stats>({
  totalStudents: 0,
  totalSessions: 0,
  totalMinutes: 0,
  recentActivity: [],
  studentStats: null
})

const recentActivity = computed(() => {
  return stats.value.recentActivity || []
})

// 薄弱概念
const weakConcepts = computed(() => {
  if (!studentStore.currentStudent) return []
  
  return Object.values(studentStore.currentStudent.concepts || {})
    .filter((c: any) => c.masteryLevel < 60)
    .map((c: any) => ({
      name: c.conceptName,
      mastery: c.masteryLevel
    }))
    .slice(0, 5)
})

// 掌握概念数
const masteredConcepts = computed(() => {
  if (!studentStore.currentStudent) return 0
  
  return Object.values(studentStore.currentStudent.concepts || {})
    .filter((c: any) => c.masteryLevel >= 80).length
})

// 成就系统
const achievements = computed(() => {
  return {
    streakDays: stats.value.totalSessions > 0 ? Math.min(stats.value.totalSessions, 7) : 0,
    totalHours: Math.floor(stats.value.totalMinutes / 60),
    masteredConcepts: masteredConcepts.value,
    testPassRate: stats.value.recentActivity.length > 0 
      ? Math.round(stats.value.recentActivity.reduce((sum, item) => sum + item.avgScore, 0) / stats.value.recentActivity.length)
      : 0
  }
})

// 表格列定义
const columns = [
  { title: '日期', dataIndex: 'date', key: 'date', width: 120 },
  { title: '学习次数', dataIndex: 'sessions', key: 'sessions', width: 120 },
  { title: '学习时长(分钟)', dataIndex: 'minutes', key: 'minutes', width: 150 },
  { title: '平均分数', dataIndex: 'avgScore', key: 'avgScore', width: 120 },
  { title: '状态', key: 'status', width: 100 }
]

// 获取分数颜色
const getScoreColor = (score: number) => {
  if (score >= 80) return 'green'
  if (score >= 60) return 'orange'
  return 'red'
}

// 学习趋势图表配置
const activityChartOption = computed(() => {
  const data = recentActivity.value.slice().reverse()
  return {
    tooltip: {
      trigger: 'axis'
    },
    legend: {
      data: ['学习次数', '学习时长(分钟)']
    },
    xAxis: {
      type: 'category',
      data: data.map((item: any) => item.date)
    },
    yAxis: [
      {
        type: 'value',
        name: '次数'
      },
      {
        type: 'value',
        name: '分钟'
      }
    ],
    series: [
      {
        name: '学习次数',
        type: 'bar',
        data: data.map((item: any) => item.sessions),
        itemStyle: {
          color: '#1890ff'
        }
      },
      {
        name: '学习时长(分钟)',
        type: 'line',
        yAxisIndex: 1,
        data: data.map((item: any) => item.minutes),
        itemStyle: {
          color: '#52c41a'
        }
      }
    ]
  }
})

// 知识掌握度图表配置
const masteryChartOption = computed(() => {
  const concepts = stats.value.studentStats?.concepts || []
  if (concepts.length === 0) {
    return {
      title: {
        text: '暂无数据',
        left: 'center',
        top: 'center',
        textStyle: {
          color: '#999',
          fontSize: 14
        }
      }
    }
  }

  const masteryRanges = [
    { name: '优秀(80-100)', min: 80, max: 100, color: '#52c41a' },
    { name: '良好(60-79)', min: 60, max: 79, color: '#1890ff' },
    { name: '及格(40-59)', min: 40, max: 59, color: '#faad14' },
    { name: '待提高(0-39)', min: 0, max: 39, color: '#ff4d4f' }
  ]

  const data = masteryRanges.map(range => ({
    name: range.name,
    value: concepts.filter((c: any) => c.mastery >= range.min && c.mastery <= range.max).length,
    itemStyle: { color: range.color }
  }))

  return {
    tooltip: {
      trigger: 'item'
    },
    legend: {
      orient: 'vertical',
      left: 'left'
    },
    series: [
      {
        type: 'pie',
        radius: '60%',
        data: data,
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowOffsetX: 0,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
          }
        }
      }
    ]
  }
})

// 生成学习报告
const generateReport = async () => {
  reportLoading.value = true
  try {
    const response = await axios.get(`/api/reports/anonymous?period=${reportPeriod.value}`)
    if (response.data.success) {
      message.success('学习报告生成成功')
      // 可以在这里打开报告弹窗或跳转
    }
  } catch (error: any) {
    message.error('报告生成失败: ' + (error.response?.data?.error || error.message))
  } finally {
    reportLoading.value = false
  }
}

// 复习概念
const reviewConcept = (conceptName: string) => {
  router.push({
    name: 'LearnMode',
    params: { studentId: 'anonymous' },
    query: { concept: conceptName }
  })
}

// 开始薄弱概念练习
const startWeakPractice = () => {
  const concepts = weakConcepts.value.map(c => c.name).join(',')
  router.push({
    name: 'PracticeMode',
    params: { studentId: 'anonymous' },
    query: { topic: concepts }
  })
}

// 加载统计数据
const loadStats = async () => {
  try {
    const response = await axios.get(`/api/stats?period=${reportPeriod.value}`)
    if (response.data.success) {
      stats.value = response.data.data
    }
  } catch (error) {
    console.error('加载统计数据失败:', error)
  }
}

onMounted(async () => {
  loadStats()
  
  // 尝试加载学生信息
  try {
    await studentStore.loadStudentDetail('anonymous')
  } catch (error) {
    console.error('加载学生信息失败:', error)
  }
})
</script>

<style scoped>
.dashboard-container {
  padding: 0;
  margin: 0;
  background: #fafafa;
  min-height: 100vh;
}

.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0;
  padding: 16px 24px;
  background: white;
  border-bottom: 1px solid #e8e8e8;
}

.dashboard-header h2 {
  margin: 0;
}

.stats-row {
  margin-bottom: 16px;
  padding: 16px 24px;
}

.stat-card {
  border-radius: 8px;
}

.stat-card :deep(.ant-statistic-title) {
  font-size: 14px;
  color: #8c8c8c;
}

.stat-card :deep(.ant-statistic-content) {
  font-size: 24px;
  font-weight: bold;
}

.achievements-card {
  border-radius: 8px;
  margin: 0 24px 16px 24px;
}

.achievement-card {
  border-radius: 8px;
  transition: all 0.3s;
  opacity: 0.6;
}

.achievement-card.achieved {
  opacity: 1;
  border-color: #52c41a;
}

.achievement-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.achievement-icon {
  font-size: 32px;
  text-align: center;
  margin-bottom: 8px;
}

.achievement-info {
  text-align: center;
}

.achievement-name {
  font-size: 14px;
  color: #8c8c8c;
  margin-bottom: 4px;
}

.achievement-value {
  font-size: 20px;
  font-weight: bold;
  color: #262626;
  margin-bottom: 8px;
}

.achievement-desc {
  font-size: 12px;
  color: #8c8c8c;
  margin-top: 4px;
}

.chart-row {
  margin-bottom: 16px;
  padding: 0 24px;
}

.chart {
  height: 350px;
  width: 100%;
}

.history-card {
  border-radius: 8px;
  margin: 0 24px;
}
</style>

