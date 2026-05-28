<template>
  <div class="agent-memory-panel">
    <div class="panel-header">
      <h3>🧠 Agent记忆面板</h3>
      <div class="tabs">
        <button 
          :class="{ active: activeTab === 'short' }"
          @click="activeTab = 'short'"
        >
          短期记忆
        </button>
        <button 
          :class="{ active: activeTab === 'long' }"
          @click="activeTab = 'long'"
        >
          长期记忆
        </button>
        <button 
          :class="{ active: activeTab === 'experience' }"
          @click="activeTab = 'experience'"
        >
          教学经验
        </button>
      </div>
    </div>

    <!-- 短期记忆 -->
    <div v-if="activeTab === 'short'" class="tab-content">
      <div v-if="shortTermMemories.length === 0" class="empty-state">
        <div class="icon">💭</div>
        <p>暂无短期记忆</p>
      </div>
      
      <div v-else class="memory-list">
        <div 
          v-for="memory in shortTermMemories" 
          :key="memory.sessionId"
          class="memory-card short-term"
        >
          <div class="card-header">
            <div class="agent-info">
              <span class="agent-type">{{ getAgentTypeName(memory.agentType) }}</span>
              <span class="session-id">{{ memory.sessionId }}</span>
            </div>
            <span class="ttl-badge">TTL: {{ formatTTL(memory.expiresAt) }}</span>
          </div>

          <div class="memory-content">
            <div class="topics" v-if="memory.conversationContext.topicsCovered.length > 0">
              <strong>已讲解主题:</strong>
              <div class="tags">
                <span 
                  v-for="topic in memory.conversationContext.topicsCovered" 
                  :key="topic"
                  class="tag"
                >
                  {{ topic }}
                </span>
              </div>
            </div>

            <div class="methods" v-if="memory.conversationContext.explanationsUsed.length > 0">
              <strong>使用的讲解方法:</strong>
              <ul>
                <li 
                  v-for="method in memory.conversationContext.explanationsUsed" 
                  :key="method"
                >
                  {{ method }}
                </li>
              </ul>
            </div>

            <div class="reactions" v-if="memory.studentReactions && memory.studentReactions.length > 0">
              <strong>学生反应:</strong>
              <div class="reaction-list">
                <div 
                  v-for="(reaction, index) in memory.studentReactions.slice(-3)" 
                  :key="index"
                  class="reaction-item"
                >
                  <span class="emoji">{{ getEmotionEmoji(reaction.emotion) }}</span>
                  <span class="text">{{ reaction.feedback }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 长期记忆 -->
    <div v-if="activeTab === 'long'" class="tab-content">
      <div v-if="longTermMemories.length === 0" class="empty-state">
        <div class="icon">📚</div>
        <p>暂无长期记忆</p>
      </div>
      
      <div v-else class="memory-list">
        <div 
          v-for="memory in longTermMemories" 
          :key="memory.memoryId"
          class="memory-card long-term"
          :class="memory.memoryType"
        >
          <div class="card-header">
            <div class="memory-type-badge">{{ getMemoryTypeName(memory.memoryType) }}</div>
            <div class="date">{{ formatDate(memory.createdAt) }}</div>
          </div>

          <div class="memory-content">
            <h4>{{ memory.title }}</h4>
            <p>{{ memory.description }}</p>

            <div v-if="memory.details" class="details">
              <details>
                <summary>详细信息</summary>
                <pre>{{ formatDetails(memory.details) }}</pre>
              </details>
            </div>

            <div class="tags" v-if="memory.tags && memory.tags.length > 0">
              <span 
                v-for="tag in memory.tags" 
                :key="tag"
                class="tag"
              >
                {{ tag }}
              </span>
            </div>

            <div class="effectiveness" v-if="memory.effectiveness">
              <span class="label">效果评分:</span>
              <div class="rating">
                <span 
                  v-for="i in 5" 
                  :key="i"
                  class="star"
                  :class="{ filled: i <= Math.round(memory.effectiveness * 5) }"
                >
                  ★
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 教学经验 -->
    <div v-if="activeTab === 'experience'" class="tab-content">
      <div v-if="experiences.length === 0" class="empty-state">
        <div class="icon">💡</div>
        <p>暂无教学经验记录</p>
      </div>
      
      <div v-else class="experience-list">
        <div 
          v-for="exp in experiences" 
          :key="exp.experienceId"
          class="experience-card"
        >
          <div class="card-header">
            <div class="strategy">{{ exp.strategy }}</div>
            <div class="effectiveness-badge" :class="getEffectivenessClass(exp.effectiveness)">
              {{ (exp.effectiveness * 100).toFixed(0) }}%
            </div>
          </div>

          <div class="card-content">
            <div class="context">
              <strong>适用条件:</strong>
              <p>{{ exp.context }}</p>
            </div>

            <div class="outcome">
              <strong>结果:</strong>
              <p>{{ exp.outcome }}</p>
            </div>

            <div class="evidence" v-if="exp.evidence && exp.evidence.length > 0">
              <strong>证据:</strong>
              <ul>
                <li v-for="(item, index) in exp.evidence" :key="index">
                  {{ item }}
                </li>
              </ul>
            </div>

            <div class="conditions">
              <strong>适用条件:</strong>
              <div class="tags">
                <span 
                  v-for="condition in exp.applicableConditions.topicTags" 
                  :key="condition"
                  class="tag"
                >
                  {{ condition }}
                </span>
              </div>
            </div>

            <div class="stats">
              <div class="stat-item">
                <span class="label">使用次数:</span>
                <span class="value">{{ exp.statistics.timesUsed }}</span>
              </div>
              <div class="stat-item">
                <span class="label">成功率:</span>
                <span class="value">{{ (exp.statistics.successRate * 100).toFixed(0) }}%</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 搜索框 -->
    <div class="search-box">
      <input 
        v-model="searchQuery"
        type="text"
        placeholder="搜索记忆内容..."
        @input="handleSearch"
      />
      <button class="search-btn" @click="handleSearch">搜索</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'

interface ShortTermMemory {
  agentId: string
  sessionId: string
  studentId: string
  agentType: string
  conversationContext: {
    topicsCovered: string[]
    explanationsUsed: string[]
    analogiesUsed: string[]
  }
  studentReactions?: Array<{
    emotion: string
    feedback: string
    timestamp: Date
  }>
  expiresAt: Date
}

interface LongTermMemory {
  memoryId: string
  memoryType: string
  title: string
  description: string
  details?: Record<string, any>
  tags: string[]
  effectiveness: number
  createdAt: Date
}

interface Experience {
  experienceId: string
  strategy: string
  context: string
  outcome: string
  effectiveness: number
  evidence: string[]
  applicableConditions: {
    topicTags: string[]
  }
  statistics: {
    timesUsed: number
    successRate: number
  }
}

const props = defineProps<{
  studentId: string
  agentType?: string
}>()

const activeTab = ref<'short' | 'long' | 'experience'>('long')
const searchQuery = ref('')

const shortTermMemories = ref<ShortTermMemory[]>([])
const longTermMemories = ref<LongTermMemory[]>([])
const experiences = ref<Experience[]>([])

const agentTypeNames: Record<string, string> = {
  Lecturer: '讲师',
  ProblemSolver: '解题教练',
  Examiner: '考官',
  Reviewer: '复习指导',
  Motivator: '激励导师',
  Psychologist: '心理辅导',
  Analyst: '学习分析师'
}

const emotionEmojis: Record<string, string> = {
  happy: '😊',
  confused: '😕',
  frustrated: '😫',
  excited: '🤩',
  bored: '😴',
  neutral: '😐'
}

function getAgentTypeName(type: string): string {
  return agentTypeNames[type] || type
}

function getEmotionEmoji(emotion: string): string {
  return emotionEmojis[emotion] || '😐'
}

function getMemoryTypeName(type: string): string {
  const names: Record<string, string> = {
    'teaching_strategy': '教学策略',
    'student_insight': '学生洞察',
    'concept_explanation': '概念讲解',
    'problem_solving': '解题方法',
    'motivation_technique': '激励技巧',
    'assessment_result': '评估结果',
    'breakthrough': '突破时刻',
    'challenge': '挑战记录',
    'other': '其他'
  }
  return names[type] || type
}

function getEffectivenessClass(effectiveness: number): string {
  if (effectiveness >= 0.8) return 'excellent'
  if (effectiveness >= 0.6) return 'good'
  if (effectiveness >= 0.4) return 'normal'
  return 'poor'
}

function formatTTL(expiresAt: Date): string {
  const now = new Date()
  const expires = new Date(expiresAt)
  const diff = expires.getTime() - now.getTime()
  
  if (diff <= 0) return '已过期'
  
  const minutes = Math.floor(diff / 60000)
  const hours = Math.floor(minutes / 60)
  
  if (hours > 0) return `${hours}小时`
  return `${minutes}分钟`
}

function formatDate(date: Date): string {
  const d = new Date(date)
  return d.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}

function formatDetails(details: Record<string, any>): string {
  return JSON.stringify(details, null, 2)
}

function handleSearch() {
  if (!searchQuery.value) {
    loadMemories()
    return
  }
  
  // TODO: 实现搜索功能
  console.log('搜索:', searchQuery.value)
}

async function loadMemories() {
  try {
    // TODO: 从后端API获取真实数据
    
    // 模拟数据
    longTermMemories.value = [
      {
        memoryId: 'mem_001',
        memoryType: 'teaching_strategy',
        title: '可视化教学有效',
        description: '对于二次函数概念,使用图形可视化方法效果显著',
        tags: ['二次函数', '可视化'],
        effectiveness: 0.92,
        createdAt: new Date('2026-05-18')
      },
      {
        memoryId: 'mem_002',
        memoryType: 'student_insight',
        title: '学生喜欢互动练习',
        description: '该学生在互动练习中表现更积极,掌握度提升更快',
        tags: ['互动', '练习'],
        effectiveness: 0.85,
        createdAt: new Date('2026-05-17')
      }
    ]
    
    experiences.value = [
      {
        experienceId: 'exp_001',
        strategy: '使用类比解释抽象概念',
        context: '当学生难以理解抽象数学概念时',
        outcome: '学生理解度从50%提升到85%',
        effectiveness: 0.88,
        evidence: ['课堂测试成绩提升', '学生反馈积极'],
        applicableConditions: {
          topicTags: ['函数', '方程']
        },
        statistics: {
          timesUsed: 15,
          successRate: 0.87
        }
      },
      {
        experienceId: 'exp_002',
        strategy: '分步解题法',
        context: '复杂代数方程求解',
        outcome: '错误率降低40%',
        effectiveness: 0.82,
        evidence: ['作业正确率提升'],
        applicableConditions: {
          topicTags: ['代数', '方程']
        },
        statistics: {
          timesUsed: 23,
          successRate: 0.85
        }
      }
    ]
  } catch (error) {
    console.error('加载记忆数据失败:', error)
  }
}

onMounted(() => {
  loadMemories()
})
</script>

<style scoped>
.agent-memory-panel {
  background: white;
  border-radius: 16px;
  padding: 1.5rem;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.panel-header h3 {
  margin: 0;
  color: #1a1a1a;
  font-size: 1.5rem;
}

.tabs {
  display: flex;
  gap: 0.5rem;
}

.tabs button {
  padding: 0.5rem 1rem;
  border: 2px solid #e0e0e0;
  background: white;
  border-radius: 8px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: all 0.3s ease;
}

.tabs button.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-color: transparent;
}

.tab-content {
  min-height: 300px;
  margin-bottom: 1.5rem;
}

/* 空状态 */
.empty-state {
  text-align: center;
  padding: 3rem;
  color: #666;
}

.empty-state .icon {
  font-size: 3rem;
  margin-bottom: 1rem;
}

/* 记忆列表 */
.memory-list,
.experience-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.memory-card,
.experience-card {
  border-radius: 12px;
  padding: 1rem;
  border-left: 4px solid;
}

.memory-card.short-term {
  background: #f0f4ff;
  border-color: #667eea;
}

.memory-card.long-term {
  background: #fff7e6;
  border-color: #ffd700;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.agent-info {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.agent-type {
  font-weight: bold;
  color: #667eea;
}

.session-id {
  font-size: 0.8rem;
  color: #666;
}

.ttl-badge {
  background: #ff6b6b;
  color: white;
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.8rem;
}

.memory-type-badge {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.85rem;
}

.date {
  color: #666;
  font-size: 0.9rem;
}

.memory-content h4 {
  margin: 0 0 0.5rem 0;
  color: #1a1a1a;
}

.memory-content p {
  color: #333;
  line-height: 1.6;
  margin: 0.5rem 0;
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin-top: 0.5rem;
}

.tag {
  background: #e3f2fd;
  color: #1976d2;
  padding: 0.25rem 0.75rem;
  border-radius: 16px;
  font-size: 0.85rem;
}

.reaction-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  margin-top: 0.5rem;
}

.reaction-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem;
  background: white;
  border-radius: 8px;
}

.emoji {
  font-size: 1.2rem;
}

.text {
  color: #333;
}

.effectiveness {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-top: 0.75rem;
}

.label {
  color: #666;
  font-size: 0.9rem;
}

.rating {
  display: flex;
  gap: 0.25rem;
}

.star {
  color: #e0e0e0;
  font-size: 1.2rem;
}

.star.filled {
  color: #ffd700;
}

/* 经验卡片 */
.strategy {
  font-weight: bold;
  color: #1a1a1a;
  font-size: 1.1rem;
}

.effectiveness-badge {
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-weight: bold;
  font-size: 0.9rem;
}

.effectiveness-badge.excellent {
  background: #d4edda;
  color: #155724;
}

.effectiveness-badge.good {
  background: #cce5ff;
  color: #004085;
}

.effectiveness-badge.normal {
  background: #fff3cd;
  color: #856404;
}

.effectiveness-badge.poor {
  background: #f8d7da;
  color: #721c24;
}

.card-content > div {
  margin-bottom: 0.75rem;
}

.card-content strong {
  color: #667eea;
  display: block;
  margin-bottom: 0.25rem;
}

.card-content p {
  margin: 0;
  color: #333;
}

.card-content ul {
  margin: 0.5rem 0;
  padding-left: 1.5rem;
}

.card-content li {
  color: #333;
  line-height: 1.6;
}

.stats {
  display: flex;
  gap: 1rem;
  margin-top: 1rem;
  padding-top: 1rem;
  border-top: 1px solid #e0e0e0;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.stat-item .value {
  font-weight: bold;
  color: #667eea;
}

/* 搜索框 */
.search-box {
  display: flex;
  gap: 0.5rem;
  margin-top: 1rem;
  padding-top: 1rem;
  border-top: 2px solid #f0f0f0;
}

.search-box input {
  flex: 1;
  padding: 0.75rem 1rem;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  font-size: 1rem;
}

.search-box input:focus {
  outline: none;
  border-color: #667eea;
}

.search-btn {
  padding: 0.75rem 1.5rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.search-btn:hover {
  transform: scale(1.05);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}
</style>
