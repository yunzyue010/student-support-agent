<template>
  <div class="learning-heatmap">
    <div class="heatmap-header">
      <h3>📅 学习热力图</h3>
      <div class="controls">
        <select v-model="selectedYear" @change="updateHeatmap">
          <option v-for="year in years" :key="year" :value="year">{{ year }}年</option>
        </select>
      </div>
    </div>

    <!-- 统计信息 -->
    <div class="stats-summary">
      <div class="stat-item">
        <div class="stat-value">{{ totalDays }}</div>
        <div class="stat-label">学习天数</div>
      </div>
      <div class="stat-item">
        <div class="stat-value">{{ totalSessions }}</div>
        <div class="stat-label">总课程数</div>
      </div>
      <div class="stat-item">
        <div class="stat-value">{{ totalMinutes }}</div>
        <div class="stat-label">总分钟数</div>
      </div>
      <div class="stat-item">
        <div class="stat-value">{{ currentStreak }}</div>
        <div class="stat-label">连续天数</div>
      </div>
    </div>

    <!-- 热力图 -->
    <div class="heatmap-container">
      <!-- 月份标签 -->
      <div class="month-labels">
        <span 
          v-for="(month, index) in monthLabels" 
          :key="index"
          :style="{ gridColumn: month.startCol }"
        >
          {{ month.name }}
        </span>
      </div>

      <!-- 星期标签 -->
      <div class="weekday-labels">
        <span>周一</span>
        <span>周二</span>
        <span>周三</span>
        <span>周四</span>
        <span>周五</span>
        <span>周六</span>
        <span>周日</span>
      </div>

      <!-- 热力图格子 -->
      <div class="heatmap-grid" ref="heatmapGrid">
        <div 
          v-for="(day, index) in heatmapDays" 
          :key="index"
          class="heatmap-cell"
          :class="getHeatClass(day.intensity)"
          :title="getTooltip(day)"
          @click="showDayDetail(day)"
        >
          <span class="day-number">{{ day.day }}</span>
        </div>
      </div>
    </div>

    <!-- 图例 -->
    <div class="legend">
      <span>少</span>
      <div class="legend-cell level-0"></div>
      <div class="legend-cell level-1"></div>
      <div class="legend-cell level-2"></div>
      <div class="legend-cell level-3"></div>
      <div class="legend-cell level-4"></div>
      <span>多</span>
    </div>

    <!-- 日期详情弹窗 -->
    <div v-if="selectedDay" class="modal-overlay" @click="closeModal">
      <div class="modal" @click.stop>
        <div class="modal-header">
          <h4>{{ formatDate(selectedDay.date) }}</h4>
          <button class="close-btn" @click="closeModal">×</button>
        </div>
        <div class="modal-content">
          <p><strong>课程数:</strong> {{ selectedDay.sessions }}</p>
          <p><strong>学习时长:</strong> {{ selectedDay.minutes }} 分钟</p>
          <p><strong>主题:</strong> {{ selectedDay.topics.join(', ') || '无' }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'

interface HeatmapDay {
  date: string
  day: number
  month: number
  year: number
  sessions: number
  minutes: number
  topics: string[]
  intensity: number  // 0-4
}

interface DayDetail {
  date: string
  sessions: number
  minutes: number
  topics: string[]
}

const props = defineProps<{
  studentId: string
}>()

const selectedYear = ref(new Date().getFullYear())
const heatmapDays = ref<HeatmapDay[]>([])
const selectedDay = ref<DayDetail | null>(null)
const heatmapGrid = ref<HTMLElement | null>(null)

const years = computed(() => {
  const currentYear = new Date().getFullYear()
  return [currentYear - 1, currentYear]
})

const monthLabels = computed(() => {
  const months = ['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月']
  const labels: Array<{ name: string; startCol: number }> = []
  
  let currentMonth = 0
  let startCol = 1
  
  for (let i = 0; i < heatmapDays.value.length; i++) {
    const day = heatmapDays.value[i]
    if (day.month !== currentMonth) {
      if (currentMonth > 0) {
        labels.push({ name: months[currentMonth - 1], startCol })
      }
      currentMonth = day.month
      startCol = Math.floor(i / 7) + 1
    }
  }
  
  if (currentMonth > 0) {
    labels.push({ name: months[currentMonth - 1], startCol })
  }
  
  return labels
})

const totalDays = computed(() => {
  return heatmapDays.value.filter(d => d.sessions > 0).length
})

const totalSessions = computed(() => {
  return heatmapDays.value.reduce((sum, d) => sum + d.sessions, 0)
})

const totalMinutes = computed(() => {
  return heatmapDays.value.reduce((sum, d) => sum + d.minutes, 0)
})

const currentStreak = computed(() => {
  let streak = 0
  const today = new Date()
  
  for (let i = 0; i < 365; i++) {
    const date = new Date(today)
    date.setDate(date.getDate() - i)
    const dateStr = date.toISOString().split('T')[0]
    const day = heatmapDays.value.find(d => d.date === dateStr)
    
    if (day && day.sessions > 0) {
      streak++
    } else {
      break
    }
  }
  
  return streak
})

function getHeatClass(intensity: number): string {
  return `level-${intensity}`
}

function getTooltip(day: HeatmapDay): string {
  if (day.sessions === 0) {
    return `${day.date}: 无学习`
  }
  return `${day.date}: ${day.sessions}节课, ${day.minutes}分钟`
}

function showDayDetail(day: HeatmapDay) {
  if (day.sessions === 0) return
  
  selectedDay.value = {
    date: day.date,
    sessions: day.sessions,
    minutes: day.minutes,
    topics: day.topics
  }
}

function closeModal() {
  selectedDay.value = null
}

function formatDate(dateStr: string): string {
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    weekday: 'long'
  })
}

function generateHeatmapData(year: number) {
  const days: HeatmapDay[] = []
  const startDate = new Date(year, 0, 1)
  const endDate = new Date(year, 11, 31)
  
  // 调整到第一个周一
  const startDay = startDate.getDay()
  if (startDay !== 1) {
    startDate.setDate(startDate.getDate() - (startDay === 0 ? 6 : startDay - 1))
  }
  
  const currentDate = new Date(startDate)
  
  while (currentDate <= endDate) {
    const dateStr = currentDate.toISOString().split('T')[0]
    const dayOfMonth = currentDate.getDate()
    const month = currentDate.getMonth() + 1
    
    // TODO: 从后端API获取真实数据
    // 模拟数据
    const sessions = Math.random() > 0.6 ? Math.floor(Math.random() * 3) + 1 : 0
    const minutes = sessions > 0 ? sessions * (20 + Math.floor(Math.random() * 30)) : 0
    
    let intensity = 0
    if (sessions > 0) {
      intensity = minutes < 30 ? 1 : minutes < 60 ? 2 : minutes < 90 ? 3 : 4
    }
    
    days.push({
      date: dateStr,
      day: dayOfMonth,
      month,
      year,
      sessions,
      minutes,
      topics: sessions > 0 ? ['二次函数', '几何'] : [],
      intensity
    })
    
    currentDate.setDate(currentDate.getDate() + 1)
  }
  
  return days
}

function updateHeatmap() {
  heatmapDays.value = generateHeatmapData(selectedYear.value)
}

onMounted(() => {
  updateHeatmap()
})
</script>

<style scoped>
.learning-heatmap {
  background: white;
  border-radius: 16px;
  padding: 1.5rem;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.heatmap-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.heatmap-header h3 {
  margin: 0;
  color: #1a1a1a;
  font-size: 1.5rem;
}

.controls select {
  padding: 0.5rem 1rem;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  font-size: 1rem;
  cursor: pointer;
}

/* 统计信息 */
.stats-summary {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.stat-item {
  text-align: center;
  padding: 1rem;
  background: #f5f5f5;
  border-radius: 12px;
}

.stat-value {
  font-size: 2rem;
  font-weight: bold;
  color: #667eea;
}

.stat-label {
  font-size: 0.9rem;
  color: #666;
  margin-top: 0.25rem;
}

/* 热力图容器 */
.heatmap-container {
  overflow-x: auto;
}

.month-labels {
  display: grid;
  grid-template-columns: repeat(53, 16px);
  gap: 4px;
  margin-bottom: 0.5rem;
  font-size: 0.8rem;
  color: #666;
}

.weekday-labels {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 4px;
  margin-bottom: 0.5rem;
  font-size: 0.8rem;
  color: #666;
  text-align: center;
}

.heatmap-grid {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 4px;
}

.heatmap-cell {
  aspect-ratio: 1;
  min-height: 16px;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s ease;
  position: relative;
}

.heatmap-cell:hover {
  transform: scale(1.2);
  z-index: 10;
}

.heatmap-cell .day-number {
  font-size: 0.6rem;
  color: rgba(0, 0, 0, 0.4);
  display: none;
}

.heatmap-cell:hover .day-number {
  display: block;
}

/* 热力等级 */
.level-0 {
  background: #ebedf0;
}

.level-1 {
  background: #9be9a8;
}

.level-2 {
  background: #40c463;
}

.level-3 {
  background: #30a14e;
}

.level-4 {
  background: #216e39;
}

/* 图例 */
.legend {
  display: flex;
  align-items: center;
  gap: 0.25rem;
  margin-top: 1rem;
  justify-content: flex-end;
  font-size: 0.8rem;
  color: #666;
}

.legend-cell {
  width: 16px;
  height: 16px;
  border-radius: 4px;
}

.legend-cell.level-0 {
  background: #ebedf0;
}

.legend-cell.level-1 {
  background: #9be9a8;
}

.legend-cell.level-2 {
  background: #40c463;
}

.legend-cell.level-3 {
  background: #30a14e;
}

.legend-cell.level-4 {
  background: #216e39;
}

/* 弹窗 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal {
  background: white;
  border-radius: 16px;
  padding: 1.5rem;
  max-width: 400px;
  width: 90%;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  padding-bottom: 1rem;
  border-bottom: 2px solid #f0f0f0;
}

.modal-header h4 {
  margin: 0;
  color: #1a1a1a;
  font-size: 1.2rem;
}

.close-btn {
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  color: #666;
  padding: 0;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
}

.close-btn:hover {
  background: #f0f0f0;
}

.modal-content {
  color: #333;
  line-height: 1.8;
}

.modal-content p {
  margin: 0.5rem 0;
}

.modal-content strong {
  color: #667eea;
}
</style>
