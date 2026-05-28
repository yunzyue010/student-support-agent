<template>
  <div class="knowledge-graph-container">
    <a-page-header
      @back="goBack"
      :sub-title="`学生: ${studentName}`"
    >
      <template #title>
        <span><AimOutlined style="margin-right: 8px" />知识图谱</span>
      </template>
      <template #extra>
        <a-space>
          <a-tag color="blue">{{ studentLevel }}</a-tag>
          <a-tag color="green">概念数: {{ conceptCount }}</a-tag>
          <a-tag color="orange">掌握率: {{ masteryRate }}%</a-tag>
        </a-space>
      </template>
    </a-page-header>

    <a-row :gutter="24" style="margin-top: 24px">
      <!-- 知识图谱可视化 -->
      <a-col :span="18">
        <a-card>
          <template #title>
            <span><BarChartOutlined style="margin-right: 8px" />概念网络图</span>
          </template>
          <div ref="graphContainer" class="graph-container"></div>
          
          <a-empty v-if="!hasData" description="暂无学习数据,请先开始学习" />
        </a-card>

        <!-- 概念详情弹窗 -->
        <a-modal
          v-model:open="showConceptDetail"
          :title="selectedConcept?.conceptName"
          width="600px"
          :footer="null"
        >
          <a-descriptions v-if="selectedConcept" :column="1" bordered>
            <a-descriptions-item label="掌握度">
              <a-progress 
                :percent="selectedConcept.masteryLevel" 
                :stroke-color="getMasteryColor(selectedConcept.masteryLevel)"
              />
            </a-descriptions-item>
            <a-descriptions-item label="练习次数">{{ selectedConcept.timesPracticed }}</a-descriptions-item>
            <a-descriptions-item label="正确次数">{{ selectedConcept.timesCorrect }}</a-descriptions-item>
            <a-descriptions-item label="正确率">
              {{ getAccuracy(selectedConcept) }}%
            </a-descriptions-item>
            <a-descriptions-item label="最后复习">{{ formatDate(selectedConcept.lastReviewed) }}</a-descriptions-item>
            <a-descriptions-item v-if="selectedConcept.commonMistakes.length > 0" label="常见错误">
              <ul>
                <li v-for="(mistake, idx) in selectedConcept.commonMistakes" :key="idx">{{ mistake }}</li>
              </ul>
            </a-descriptions-item>
            <a-descriptions-item v-if="selectedConcept.relatedConcepts.length > 0" label="相关概念">
              <a-tag v-for="concept in selectedConcept.relatedConcepts" :key="concept" style="margin: 4px">
                {{ concept }}
              </a-tag>
            </a-descriptions-item>
          </a-descriptions>

          <a-divider />

          <a-space>
            <a-button type="primary" @click="learnConcept">
              📖 开始学习
            </a-button>
            <a-button @click="practiceConcept">
              ✍️ 强化练习
            </a-button>
          </a-space>
        </a-modal>
      </a-col>

      <!-- 右侧统计信息 -->
      <a-col :span="6">
        <!-- 掌握度分布 -->
        <a-card>
          <template #title>
            <span><TrophyOutlined style="margin-right: 8px" />掌握度分布</span>
          </template>
          <div class="mastery-distribution">
            <div class="distribution-item">
              <a-tag color="green">优秀 (80-100)</a-tag>
              <span class="count">{{ masteryDistribution.excellent }}</span>
            </div>
            <div class="distribution-item">
              <a-tag color="blue">良好 (60-79)</a-tag>
              <span class="count">{{ masteryDistribution.good }}</span>
            </div>
            <div class="distribution-item">
              <a-tag color="orange">及格 (40-59)</a-tag>
              <span class="count">{{ masteryDistribution.pass }}</span>
            </div>
            <div class="distribution-item">
              <a-tag color="red">待提高 (0-39)</a-tag>
              <span class="count">{{ masteryDistribution.poor }}</span>
            </div>
          </div>
        </a-card>

        <!-- 强项概念 -->
        <a-card style="margin-top: 16px">
          <template #title>
            <span><StarOutlined style="margin-right: 8px" />强项概念</span>
          </template>
          <a-list size="small" :data-source="strongConcepts">
            <template #renderItem="{ item }">
              <a-list-item>
                <a-tag color="green">{{ item }}</a-tag>
              </a-list-item>
            </template>
          </a-list>
          <a-empty v-if="strongConcepts.length === 0" description="暂无" :image="simpleImage" />
        </a-card>

        <!-- 薄弱概念 -->
        <a-card style="margin-top: 16px">
          <template #title>
            <span><WarningOutlined style="margin-right: 8px" />薄弱概念</span>
          </template>
          <a-list size="small" :data-source="weakConcepts">
            <template #renderItem="{ item }">
              <a-list-item>
                <a-tag color="red">{{ item }}</a-tag>
                <a-button size="small" type="link" @click="quickReview(item)">
                  复习
                </a-button>
              </a-list-item>
            </template>
          </a-list>
          <a-empty v-if="weakConcepts.length === 0" description="暂无" :image="simpleImage" />
        </a-card>

        <!-- 学习统计 -->
        <a-card style="margin-top: 16px">
          <template #title>
            <span><LineChartOutlined style="margin-right: 8px" />学习统计</span>
          </template>
          <a-statistic title="总学习时长" :value="totalMinutes" suffix="分钟" />
          <a-divider style="margin: 12px 0" />
          <a-statistic title="学习会话" :value="totalSessions" suffix="次" />
          <a-divider style="margin: 12px 0" />
          <a-statistic title="平均分数" :value="averageScore" :precision="1" suffix="分" />
          <a-divider style="margin: 12px 0" />
          <a-statistic title="连续学习" :value="streakDays" suffix="天" />
        </a-card>
      </a-col>
    </a-row>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Empty } from 'ant-design-vue'
import * as d3 from 'd3'
import { useStudentStore } from '@/stores/student.store'
import { 
  AimOutlined, 
  BarChartOutlined, 
  TrophyOutlined, 
  StarOutlined, 
  WarningOutlined, 
  LineChartOutlined 
} from '@ant-design/icons-vue'

const route = useRoute()
const router = useRouter()
const studentStore = useStudentStore()

// 默认匿名用户
const CURRENT_STUDENT_ID = 'anonymous'
const studentId = CURRENT_STUDENT_ID
const graphContainer = ref<HTMLElement | null>(null)

const showConceptDetail = ref(false)
const selectedConcept = ref<any>(null)

const studentName = computed(() => studentStore.currentStudent?.name || '')
const studentLevel = computed(() => studentStore.currentStudent?.level || '')
const conceptCount = computed(() => Object.keys(studentStore.currentStudent?.concepts || {}).length)

const masteryRate = computed(() => {
  const concepts = Object.values(studentStore.currentStudent?.concepts || {})
  if (concepts.length === 0) return 0
  const total = concepts.reduce((sum, c) => sum + c.masteryLevel, 0)
  return Math.round(total / concepts.length)
})

const hasData = computed(() => {
  const concepts = studentStore.currentStudent?.concepts
  const hasConcepts = concepts && Object.keys(concepts).length > 0
  console.log('📊 hasData 计算:', {
    concepts,
    keys: concepts ? Object.keys(concepts) : [],
    hasConcepts
  })
  return hasConcepts
})

const masteryDistribution = computed(() => {
  const concepts = Object.values(studentStore.currentStudent?.concepts || {})
  return {
    excellent: concepts.filter(c => c.masteryLevel >= 80).length,
    good: concepts.filter(c => c.masteryLevel >= 60 && c.masteryLevel < 80).length,
    pass: concepts.filter(c => c.masteryLevel >= 40 && c.masteryLevel < 60).length,
    poor: concepts.filter(c => c.masteryLevel < 40).length
  }
})

const strongConcepts = computed(() => {
  return studentStore.strongConcepts
})

const weakConcepts = computed(() => {
  return studentStore.weakConcepts
})

const totalMinutes = computed(() => studentStore.currentStudent?.statistics?.totalLearningMinutes || 0)
const totalSessions = computed(() => studentStore.currentStudent?.statistics?.totalSessions || 0)
const averageScore = computed(() => studentStore.currentStudent?.statistics?.averageScore || 0)
const streakDays = computed(() => studentStore.currentStudent?.statistics?.streakDays || 0)

const simpleImage = Empty.PRESENTED_IMAGE_SIMPLE

let svg: any = null
let simulation: any = null

onMounted(async () => {
  await studentStore.loadStudentDetail(studentId)
  
  // 调试：查看数据
  console.log('📊 学生数据:', studentStore.currentStudent)
  console.log('📊 概念数量:', conceptCount.value)
  console.log('📊 是否有数据:', hasData.value)
  console.log('📊 concepts:', studentStore.currentStudent?.concepts)
  
  if (hasData.value) {
    renderGraph()
  } else {
    console.warn('⚠️ 没有概念数据，显示空状态')
  }
})

onUnmounted(() => {
  if (simulation) {
    simulation.stop()
  }
})

const renderGraph = () => {
  if (!graphContainer.value) return

  const concepts = studentStore.currentStudent?.concepts || {}
  
  // 准备节点和连线数据
  const nodes = Object.values(concepts).map((concept: any) => ({
    id: concept.conceptName,
    mastery: concept.masteryLevel,
    practiced: concept.timesPracticed,
    ...concept
  }))

  const links: any[] = []
  nodes.forEach((node: any) => {
    node.relatedConcepts?.forEach((related: string) => {
      if (concepts[related]) {
        links.push({
          source: node.id,
          target: related,
          strength: 0.5
        })
      }
    })
  })

  // 清除旧图表
  d3.select(graphContainer.value).selectAll('*').remove()

  const width = graphContainer.value.clientWidth
  const height = 600

  svg = d3.select(graphContainer.value)
    .append('svg')
    .attr('width', width)
    .attr('height', height)

  // 添加缩放功能
  const g = svg.append('g')

  svg.call(
    d3.zoom<any, any>()
      .scaleExtent([0.5, 3])
      .on('zoom', (event) => {
        g.attr('transform', event.transform)
      })
  )

  // 创建力导向模拟
  simulation = d3.forceSimulation(nodes)
    .force('link', d3.forceLink(links).id((d: any) => d.id).distance(150))
    .force('charge', d3.forceManyBody().strength(-500))
    .force('center', d3.forceCenter(width / 2, height / 2))
    .force('collision', d3.forceCollide().radius(50))

  // 绘制连线
  const link = g.selectAll('line')
    .data(links)
    .enter()
    .append('line')
    .attr('stroke', '#999')
    .attr('stroke-opacity', 0.6)
    .attr('stroke-width', 2)

  // 绘制节点
  const node = g.selectAll('circle')
    .data(nodes)
    .enter()
    .append('circle')
    .attr('r', (d: any) => 15 + (d.practiced / 10))
    .attr('fill', (d: any) => getMasteryColor(d.mastery))
    .attr('stroke', '#fff')
    .attr('stroke-width', 2)
    .style('cursor', 'pointer')
    .call(d3.drag<any, any>()
      .on('start', dragStarted)
      .on('drag', dragged)
      .on('end', dragEnded)
    )
    .on('click', (_event: any, d: any) => showConcept(d))

  // 添加节点标签
  const label = g.selectAll('text')
    .data(nodes)
    .enter()
    .append('text')
    .text((d: any) => d.conceptName)
    .attr('font-size', 12)
    .attr('text-anchor', 'middle')
    .attr('dy', -20)
    .style('pointer-events', 'none')

  // 更新位置
  simulation.on('tick', () => {
    link
      .attr('x1', (d: any) => d.source.x)
      .attr('y1', (d: any) => d.source.y)
      .attr('x2', (d: any) => d.target.x)
      .attr('y2', (d: any) => d.target.y)

    node
      .attr('cx', (d: any) => d.x)
      .attr('cy', (d: any) => d.y)

    label
      .attr('x', (d: any) => d.x)
      .attr('y', (d: any) => d.y)
  })

  function dragStarted(event: any, d: any) {
    if (!event.active) simulation.alphaTarget(0.3).restart()
    d.fx = d.x
    d.fy = d.y
  }

  function dragged(event: any, d: any) {
    d.fx = event.x
    d.fy = event.y
  }

  function dragEnded(event: any, d: any) {
    if (!event.active) simulation.alphaTarget(0)
    d.fx = null
    d.fy = null
  }
}

const showConcept = (concept: any) => {
  selectedConcept.value = concept
  showConceptDetail.value = true
}

const getMasteryColor = (mastery: number) => {
  if (mastery >= 80) return '#52c41a'
  if (mastery >= 60) return '#1890ff'
  if (mastery >= 40) return '#faad14'
  return '#ff4d4f'
}

const getAccuracy = (concept: any) => {
  if (concept.timesPracticed === 0) return 0
  return Math.round((concept.timesCorrect / concept.timesPracticed) * 100)
}

const formatDate = (dateStr: string) => {
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN')
}

const learnConcept = () => {
  router.push(`/learn?concept=${selectedConcept.value.conceptName}`)
}

const practiceConcept = () => {
  router.push(`/practice?topic=${selectedConcept.value.conceptName}`)
}

const quickReview = (concept: string) => {
  router.push(`/review?topic=${concept}`)
}

const goBack = () => {
  router.back()
}
</script>

<style scoped>
.knowledge-graph-container {
  padding: 0;
  margin: 0;
  background: #fafafa;
  min-height: 100vh;
}

.graph-container {
  width: 100%;
  height: 600px;
  border: 1px solid #d9d9d9;
  border-radius: 8px;
  background-color: #fafafa;
}

.mastery-distribution {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.distribution-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.count {
  font-size: 18px;
  font-weight: bold;
  color: #1890ff;
}
</style>
