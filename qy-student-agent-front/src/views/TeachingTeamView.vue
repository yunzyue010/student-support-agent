<template>
  <div class="teaching-team-view">
    <div class="header">
      <h1>👨‍🏫 教师团队</h1>
      <p class="subtitle">查看教师履历、专长和成长轨迹</p>
    </div>

    <!-- 团队概览 -->
    <div class="team-overview">
      <div class="overview-card">
        <div class="icon">👥</div>
        <div class="stats">
          <div class="label">教师总数</div>
          <div class="value">{{ teamOverview.totalAgents }}</div>
        </div>
      </div>
      <div class="overview-card">
        <div class="icon">📚</div>
        <div class="stats">
          <div class="label">总教学时长</div>
          <div class="value">{{ formatHours(teamOverview.totalTeachingHours) }}</div>
        </div>
      </div>
      <div class="overview-card">
        <div class="icon">🎓</div>
        <div class="stats">
          <div class="label">服务学生数</div>
          <div class="value">{{ teamOverview.totalStudentsServed }}</div>
        </div>
      </div>
      <div class="overview-card">
        <div class="icon">⭐</div>
        <div class="stats">
          <div class="label">平均评分</div>
          <div class="value">{{ teamOverview.averageTeamRating.toFixed(1) }}</div>
        </div>
      </div>
    </div>

    <!-- 教师卡片列表 -->
    <div class="teachers-grid">
      <div 
        v-for="agent in teamOverview.agents" 
        :key="agent.agentId"
        class="teacher-card"
        :class="{ inactive: agent.status === 'inactive' }"
      >
        <div class="card-header">
          <div class="avatar">
            {{ getAgentEmoji(agent.agentType) }}
          </div>
          <div class="info">
            <h3>{{ agent.name }}</h3>
            <p class="agent-type">{{ getAgentTypeName(agent.agentType) }}</p>
          </div>
          <div class="status-badge" :class="agent.status">
            {{ agent.status === 'active' ? '活跃' : '未激活' }}
          </div>
        </div>

        <div class="specialties">
          <span class="label">专长领域:</span>
          <div class="tags">
            <span 
              v-for="specialty in agent.specialties" 
              :key="specialty"
              class="tag"
            >
              {{ specialty }}
            </span>
          </div>
        </div>

        <div class="stats-grid">
          <div class="stat-item">
            <div class="stat-value">{{ agent.teachingDays }}</div>
            <div class="stat-label">教学天数</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">{{ (agent.successRate * 100).toFixed(0) }}%</div>
            <div class="stat-label">成功率</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">{{ agent.averageRating.toFixed(1) }}</div>
            <div class="stat-label">评分</div>
          </div>
        </div>

        <div class="growth-chart" v-if="agent.milestones && agent.milestones.length > 0">
          <div class="label">成长里程碑</div>
          <div class="milestones">
            <div 
              v-for="milestone in agent.milestones.slice(0, 3)" 
              :key="milestone.milestoneId"
              class="milestone"
            >
              <span class="emoji">{{ getMilestoneEmoji(milestone.achievement) }}</span>
              <span class="text">{{ milestone.achievement }}</span>
            </div>
          </div>
        </div>

        <div class="card-footer">
          <button 
            class="btn-view"
            @click="viewAgentDetail(agent)"
          >
            查看详情
          </button>
        </div>
      </div>
    </div>

    <!-- 空状态 -->
    <div v-if="teamOverview.agents.length === 0" class="empty-state">
      <div class="icon">👨‍🏫</div>
      <h3>暂无教师信息</h3>
      <p>开始教学后,教师团队将自动组建</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import axios from 'axios'

interface Agent {
  agentId: string
  agentType: string
  name: string
  specialties: string[]
  teachingDays: number
  successRate: number
  averageRating: number
  status: 'active' | 'inactive'
  milestones?: Array<{
    milestoneId: string
    achievement: string
  }>
}

interface TeamOverview {
  totalAgents: number
  totalTeachingHours: number
  totalStudentsServed: number
  averageTeamRating: number
  agents: Agent[]
}

const teamOverview = ref<TeamOverview>({
  totalAgents: 0,
  totalTeachingHours: 0,
  totalStudentsServed: 0,
  averageTeamRating: 0,
  agents: []
})

const API_BASE = 'http://localhost:3000/api'

const agentTypeNames: Record<string, string> = {
  Lecturer: '讲师',
  ProblemSolver: '解题教练',
  Examiner: '考官',
  Reviewer: '复习指导',
  Motivator: '激励导师',
  Psychologist: '心理辅导',
  Analyst: '学习分析师'
}

const agentEmojis: Record<string, string> = {
  Lecturer: '👨‍🏫',
  ProblemSolver: '🧮',
  Examiner: '📝',
  Reviewer: '📖',
  Motivator: '💪',
  Psychologist: '🧠',
  Analyst: '📊'
}

const milestoneEmojis: Record<string, string> = {
  '第一位学生': '🎉',
  '100节课': '📚',
  '500节课': '🎓',
  '满分评价': '⭐'
}

function getAgentTypeName(type: string): string {
  return agentTypeNames[type] || type
}

function getAgentEmoji(type: string): string {
  return agentEmojis[type] || '👨‍🏫'
}

function getMilestoneEmoji(achievement: string): string {
  for (const [key, emoji] of Object.entries(milestoneEmojis)) {
    if (achievement.includes(key)) {
      return emoji
    }
  }
  return '🏆'
}

function formatHours(hours: number): string {
  if (hours < 1) return `${Math.round(hours * 60)}分钟`
  return `${hours.toFixed(1)}小时`
}

function viewAgentDetail(agent: Agent) {
  // TODO: 导航到教师详情页
  console.log('查看教师详情:', agent)
  alert(`查看 ${agent.name} 的详细信息`)
}

async function loadTeamOverview() {
  try {
    // TODO: 实现后端API
    // const response = await axios.get(`${API_BASE}/team/overview`)
    // teamOverview.value = response.data
    
    // 模拟数据
    teamOverview.value = {
      totalAgents: 3,
      totalTeachingHours: 45.5,
      totalStudentsServed: 12,
      averageTeamRating: 4.7,
      agents: [
        {
          agentId: 'lecturer_001',
          agentType: 'Lecturer',
          name: '数学李老师',
          specialties: ['二次函数', '几何证明'],
          teachingDays: 15,
          successRate: 0.92,
          averageRating: 4.8,
          status: 'active',
          milestones: [
            { milestoneId: 'm1', achievement: '第一位学生' },
            { milestoneId: 'm2', achievement: '100节课' }
          ]
        },
        {
          agentId: 'solver_001',
          agentType: 'ProblemSolver',
          name: '解题张老师',
          specialties: ['代数方程', '不等式'],
          teachingDays: 12,
          successRate: 0.88,
          averageRating: 4.6,
          status: 'active',
          milestones: [
            { milestoneId: 'm3', achievement: '第一位学生' }
          ]
        },
        {
          agentId: 'examiner_001',
          agentType: 'Examiner',
          name: '考试王老师',
          specialties: ['期中考试', '期末考试'],
          teachingDays: 8,
          successRate: 0.85,
          averageRating: 4.5,
          status: 'active',
          milestones: []
        }
      ]
    }
  } catch (error) {
    console.error('加载教师团队数据失败:', error)
  }
}

onMounted(() => {
  loadTeamOverview()
})
</script>

<style scoped>
.teaching-team-view {
  max-width: 1400px;
  margin: 0 auto;
  padding: 2rem;
}

.header {
  text-align: center;
  margin-bottom: 2rem;
}

.header h1 {
  font-size: 2.5rem;
  color: #1a1a1a;
  margin: 0 0 0.5rem 0;
}

.subtitle {
  color: #666;
  font-size: 1.1rem;
  margin: 0;
}

/* 团队概览 */
.team-overview {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin-bottom: 2rem;
}

.overview-card {
  background: white;
  border-radius: 12px;
  padding: 1.5rem;
  display: flex;
  align-items: center;
  gap: 1rem;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.overview-card .icon {
  font-size: 2.5rem;
}

.overview-card .stats {
  flex: 1;
}

.overview-card .label {
  color: #666;
  font-size: 0.9rem;
  margin-bottom: 0.25rem;
}

.overview-card .value {
  color: #1a1a1a;
  font-size: 1.8rem;
  font-weight: bold;
}

/* 教师卡片网格 */
.teachers-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 1.5rem;
}

.teacher-card {
  background: white;
  border-radius: 16px;
  padding: 1.5rem;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}

.teacher-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
}

.teacher-card.inactive {
  opacity: 0.6;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-bottom: 1rem;
}

.avatar {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2rem;
}

.info {
  flex: 1;
}

.info h3 {
  margin: 0 0 0.25rem 0;
  color: #1a1a1a;
  font-size: 1.3rem;
}

.agent-type {
  margin: 0;
  color: #666;
  font-size: 0.9rem;
}

.status-badge {
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.8rem;
  font-weight: bold;
}

.status-badge.active {
  background: #d4edda;
  color: #155724;
}

.status-badge.inactive {
  background: #f8d7da;
  color: #721c24;
}

.specialties {
  margin-bottom: 1rem;
}

.specialties .label {
  display: block;
  color: #666;
  font-size: 0.9rem;
  margin-bottom: 0.5rem;
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.tag {
  background: #e3f2fd;
  color: #1976d2;
  padding: 0.25rem 0.75rem;
  border-radius: 16px;
  font-size: 0.85rem;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1rem;
  margin-bottom: 1rem;
}

.stat-item {
  text-align: center;
  padding: 0.75rem;
  background: #f5f5f5;
  border-radius: 8px;
}

.stat-value {
  font-size: 1.5rem;
  font-weight: bold;
  color: #1a1a1a;
}

.stat-label {
  font-size: 0.8rem;
  color: #666;
  margin-top: 0.25rem;
}

.growth-chart {
  margin-bottom: 1rem;
  padding: 1rem;
  background: #fafafa;
  border-radius: 8px;
}

.growth-chart .label {
  color: #666;
  font-size: 0.9rem;
  margin-bottom: 0.75rem;
}

.milestones {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.milestone {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.9rem;
}

.milestone .emoji {
  font-size: 1.2rem;
}

.milestone .text {
  color: #1a1a1a;
}

.card-footer {
  display: flex;
  justify-content: center;
}

.btn-view {
  width: 100%;
  padding: 0.75rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-view:hover {
  transform: scale(1.02);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

/* 空状态 */
.empty-state {
  text-align: center;
  padding: 4rem 2rem;
  color: #666;
}

.empty-state .icon {
  font-size: 4rem;
  margin-bottom: 1rem;
}

.empty-state h3 {
  color: #1a1a1a;
  margin: 0 0 0.5rem 0;
}

.empty-state p {
  margin: 0;
}
</style>
