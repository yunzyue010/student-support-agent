<template>
  <a-card v-if="unfinishedFlows.length > 0" style="margin-top: 16px" :bordered="false">
    <template #title>
      <span><RocketOutlined style="margin-right: 8px" />继续学习</span>
    </template>
    <template #extra>
      <a-tag color="blue">{{ unfinishedFlows.length }} 个未完成流程</a-tag>
    </template>
    
    <a-list :data-source="unfinishedFlows" :grid="{ gutter: 16, xs: 1, sm: 1, md: 2, lg: 2, xl: 3 }">
      <template #renderItem="{ item }">
        <a-list-item>
          <a-card hoverable @click="continueFlow(item)" style="cursor: pointer">
            <a-row :gutter="12">
              <a-col :span="18">
                <h3 style="margin: 0 0 8px 0; font-size: 16px">{{ item.topic }}</h3>
                <a-space>
                  <a-tag :color="getSubjectColor(item.subject)">{{ getSubjectName(item.subject) }}</a-tag>
                  <a-tag color="processing">{{ getPhaseLabel(item.currentPhase) }}</a-tag>
                </a-space>
                <a-progress 
                  :percent="getFlowProgress(item)" 
                  :status="getFlowProgress(item) === 100 ? 'success' : 'active'"
                  style="margin-top: 12px"
                />
                <div style="margin-top: 8px; color: #999; font-size: 12px">
                  上次学习: {{ formatTime(item.lastAccessedAt) }}
                </div>
              </a-col>
              <a-col :span="6" style="text-align: right">
                <a-button type="primary" size="large" shape="circle">
                  <template #icon><PlayCircleOutlined /></template>
                </a-button>
              </a-col>
            </a-row>
          </a-card>
        </a-list-item>
      </template>
    </a-list>
  </a-card>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { RocketOutlined, PlayCircleOutlined } from '@ant-design/icons-vue'
import { useLearningFlowStore } from '@/stores/learning-flow.store'

const router = useRouter()
const learningFlowStore = useLearningFlowStore()

const unfinishedFlows = computed(() => learningFlowStore.unfinishedFlows)

const continueFlow = (flow: any) => {
  const phaseRoutes: Record<string, string> = {
    learn: 'learn',
    practice: 'practice',
    test: 'test'
  }
  
  const routeName = phaseRoutes[flow.currentPhase] || 'learn'
  router.push(`/${routeName}?topic=${flow.topic}&flowId=${flow.flowId}&subject=${flow.subject}`)
}

const getPhaseLabel = (phase: string) => {
  const labels: Record<string, string> = {
    learn: '概念学习',
    practice: '练习',
    test: '测试'
  }
  return labels[phase] || phase
}

const getFlowProgress = (flow: any) => {
  const { learn, practice, test } = flow.phaseProgress
  return Math.round((learn.progress + practice.progress + test.progress) / 3)
}

const formatTime = (timeStr: string) => {
  const date = new Date(timeStr)
  const now = new Date()
  const diff = now.getTime() - date.getTime()
  
  const minutes = Math.floor(diff / 60000)
  const hours = Math.floor(diff / 3600000)
  const days = Math.floor(diff / 86400000)
  
  if (minutes < 1) return '刚刚'
  if (minutes < 60) return `${minutes} 分钟前`
  if (hours < 24) return `${hours} 小时前`
  return `${days} 天前`
}

const getSubjectColor = (subject: string) => {
  const colors: Record<string, string> = {
    math: 'blue',
    physics: 'green',
    chemistry: 'orange',
    english: 'purple',
    general: 'default'
  }
  return colors[subject] || 'default'
}

const getSubjectName = (subject: string) => {
  const names: Record<string, string> = {
    math: '数学',
    physics: '物理',
    chemistry: '化学',
    english: '英语',
    general: '综合'
  }
  return names[subject] || '综合'
}
</script>
