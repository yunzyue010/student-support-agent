<template>
  <a-card size="small" title="📊 学习状态">
    <a-space direction="vertical" style="width: 100%" :size="12">
      <!-- 情感状态 -->
      <div>
        <a-row :gutter="[8, 8]">
          <a-col :span="12">
            <div class="emotion-item">
              <span>🌡️ 挫折感</span>
              <a-progress 
                :percent="affectiveState.frustration * 100" 
                :stroke-color="frustrationColor"
                size="small"
              />
            </div>
          </a-col>
          <a-col :span="12">
            <div class="emotion-item">
              <span>⭐ 自信心</span>
              <a-progress 
                :percent="affectiveState.confidence * 100" 
                stroke-color="#52c41a"
                size="small"
              />
            </div>
          </a-col>
          <a-col :span="12">
            <div class="emotion-item">
              <span>🔥 动机</span>
              <a-progress 
                :percent="affectiveState.motivation * 100" 
                stroke-color="#fa541c"
                size="small"
              />
            </div>
          </a-col>
          <a-col :span="12">
            <div class="emotion-item">
              <span>🎯 专注度</span>
              <a-progress 
                :percent="affectiveState.engagement * 100" 
                stroke-color="#1890ff"
                size="small"
              />
            </div>
          </a-col>
        </a-row>
      </div>

      <a-divider style="margin: 12px 0" />

      <!-- 学习时长 -->
      <div>
        <div style="margin-bottom: 8px; font-weight: 500">
          ⏱️ 今日学习时长
        </div>
        <a-progress 
          :percent="learningTimePercent" 
          :status="isOverLimit ? 'exception' : 'normal'"
          :stroke-color="isOverLimit ? '#ff4d4f' : '#1890ff'"
        />
        <div style="margin-top: 4px; font-size: 12px; color: #666">
          {{ todayMinutes }} / {{ targetMinutes }} 分钟
          <a-tag v-if="isOverLimit" color="red" size="small">超时提醒</a-tag>
        </div>
      </div>

      <!-- 学习风格 -->
      <div>
        <div style="margin-bottom: 8px; font-weight: 500">
          🎨 学习风格
        </div>
        <a-tag :color="learningStyleColor">{{ learningStyleText }}</a-tag>
      </div>

      <!-- 专注力倒计时 -->
      <a-alert
        v-if="attentionCountdown > 0 && attentionCountdown < 300"
        :message="`⏰ 专注力剩余 ${formatTime(attentionCountdown)}`"
        type="warning"
        show-icon
        closable
      />
    </a-space>
  </a-card>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useLearningStore } from '@/stores/learning.store'
import { useStudentStore } from '@/stores/student.store'

const props = defineProps<{
  studentId: string
}>()

const learningStore = useLearningStore()
const studentStore = useStudentStore()

const todayMinutes = ref(0)
const targetMinutes = 120 // 2小时目标
const attentionCountdown = ref(0)

const affectiveState = computed(() => {
  return learningStore.currentSession?.affectiveState || {
    frustration: 0.1,
    confidence: 0.8,
    motivation: 0.9,
    engagement: 0.85
  }
})

const learningTimePercent = computed(() => {
  return Math.min((todayMinutes.value / targetMinutes) * 100, 100)
})

const isOverLimit = computed(() => {
  return todayMinutes.value > targetMinutes
})

const frustrationColor = computed(() => {
  const level = affectiveState.value.frustration
  if (level > 0.7) return '#ff4d4f'
  if (level > 0.4) return '#faad14'
  return '#52c41a'
})

const learningStyleText = computed(() => {
  const style = studentStore.currentStudent?.preferences?.preferredLearningStyle || 'visual'
  const map: Record<string, string> = {
    visual: '视觉型',
    auditory: '听觉型',
    kinesthetic: '动觉型',
    reading: '阅读型'
  }
  return map[style] || '视觉型'
})

const learningStyleColor = computed(() => {
  const style = studentStore.currentStudent?.preferences?.preferredLearningStyle || 'visual'
  const map: Record<string, string> = {
    visual: 'blue',
    auditory: 'green',
    kinesthetic: 'orange',
    reading: 'purple'
  }
  return map[style] || 'blue'
})

let timer: any = null

onMounted(() => {
  // 初始化专注力倒计时
  const attentionSpan = studentStore.currentStudent?.preferences?.attentionSpanMinutes || 25
  attentionCountdown.value = attentionSpan * 60
  
  // 启动倒计时
  timer = setInterval(() => {
    if (attentionCountdown.value > 0) {
      attentionCountdown.value--
    }
  }, 1000)
})

onUnmounted(() => {
  if (timer) {
    clearInterval(timer)
  }
})

const formatTime = (seconds: number): string => {
  const mins = Math.floor(seconds / 60)
  const secs = seconds % 60
  return `${mins}:${secs.toString().padStart(2, '0')}`
}
</script>

<style scoped>
.emotion-item {
  font-size: 12px;
  margin-bottom: 4px;
}

.emotion-item span {
  display: block;
  margin-bottom: 4px;
}
</style>
