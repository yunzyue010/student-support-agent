<template>
  <div class="learning-summary-card">
    <div class="card-header">
      <h3>📊 学习总结</h3>
      <span class="date">{{ formatDate(summary.completedAt) }}</span>
    </div>

    <!-- 主题信息 -->
    <div class="topic-section">
      <div class="topic-badge">{{ summary.topic }}</div>
      <div class="duration">学习时长: {{ summary.whatChanged.duration }}分钟</div>
    </div>

    <!-- What Changed: 学习前后变化 -->
    <div class="section">
      <h4>📈 学习进展</h4>
      <div class="concept-changes">
        <div 
          v-for="concept in summary.whatChanged.concepts" 
          :key="concept.name"
          class="concept-row"
        >
          <div class="concept-name">{{ concept.name }}</div>
          <div class="mastery-bar">
            <div class="bar-bg">
              <div 
                class="bar-before" 
                :style="{ width: concept.masteryBefore + '%' }"
              ></div>
            </div>
            <span class="bar-value">{{ concept.masteryBefore }}%</span>
          </div>
          <div class="arrow">→</div>
          <div class="mastery-bar">
            <div class="bar-bg">
              <div 
                class="bar-after" 
                :style="{ width: concept.masteryAfter + '%' }"
                :class="getImprovementClass(concept.masteryAfter - concept.masteryBefore)"
              ></div>
            </div>
            <span class="bar-value">{{ concept.masteryAfter }}%</span>
          </div>
          <div class="improvement" :class="getImprovementClass(concept.masteryAfter - concept.masteryBefore)">
            {{ getImprovementText(concept.masteryAfter - concept.masteryBefore) }}
          </div>
        </div>
      </div>
    </div>

    <!-- 验证结果 -->
    <div class="section" v-if="summary.verification">
      <h4>✅ 验证结果</h4>
      <div class="verification-grid">
        <div class="stat-box">
          <div class="stat-icon">📝</div>
          <div class="stat-value">{{ summary.verification.exercisesCompleted }}</div>
          <div class="stat-label">完成练习</div>
        </div>
        <div class="stat-box">
          <div class="stat-icon">✓</div>
          <div class="stat-value">{{ summary.verification.exercisesCorrect }}</div>
          <div class="stat-label">正确数量</div>
        </div>
        <div class="stat-box">
          <div class="stat-icon">🎯</div>
          <div class="stat-value">{{ (summary.verification.accuracy * 100).toFixed(0) }}%</div>
          <div class="stat-label">准确率</div>
        </div>
        <div class="stat-box">
          <div class="stat-icon">⭐</div>
          <div class="stat-value">{{ summary.verification.score.toFixed(1) }}</div>
          <div class="stat-label">得分</div>
        </div>
      </div>
      <div class="pass-badge" :class="{ passed: summary.verification.passed }">
        {{ summary.verification.passed ? '通过' : '未通过' }}
      </div>
    </div>

    <!-- 风险识别 -->
    <div class="section" v-if="summary.risks && summary.risks.length > 0">
      <h4>⚠️ 风险识别</h4>
      <div class="risk-list">
        <div 
          v-for="risk in summary.risks" 
          :key="risk.type"
          class="risk-item"
          :class="risk.severity"
        >
          <div class="risk-icon">{{ getRiskIcon(risk.severity) }}</div>
          <div class="risk-content">
            <div class="risk-title">{{ getRiskTitle(risk.type) }}</div>
            <div class="risk-desc">{{ risk.description }}</div>
            <div class="risk-rec" v-if="risk.recommendation">
              建议: {{ risk.recommendation }}
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 后续建议 -->
    <div class="section" v-if="summary.followUp">
      <h4>🎯 后续建议</h4>
      
      <div class="suggestion-group" v-if="summary.followUp.immediate.length > 0">
        <h5>立即执行</h5>
        <ul class="suggestion-list">
          <li v-for="(item, index) in summary.followUp.immediate" :key="index">
            {{ item }}
          </li>
        </ul>
      </div>

      <div class="suggestion-group" v-if="summary.followUp.shortTerm.length > 0">
        <h5>短期目标 (1-2周)</h5>
        <ul class="suggestion-list">
          <li v-for="(item, index) in summary.followUp.shortTerm" :key="index">
            {{ item }}
          </li>
        </ul>
      </div>

      <div class="suggestion-group" v-if="summary.followUp.longTerm.length > 0">
        <h5>长期规划 (1个月+)</h5>
        <ul class="suggestion-list">
          <li v-for="(item, index) in summary.followUp.longTerm" :key="index">
            {{ item }}
          </li>
        </ul>
      </div>
    </div>

    <!-- 成就 -->
    <div class="section" v-if="summary.achievements && summary.achievements.length > 0">
      <h4>🏆 成就解锁</h4>
      <div class="achievements">
        <div 
          v-for="achievement in summary.achievements" 
          :key="achievement.type"
          class="achievement-badge"
        >
          <div class="achievement-icon">{{ getAchievementIcon(achievement.type) }}</div>
          <div class="achievement-text">{{ achievement.description }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
interface ConceptChange {
  name: string
  masteryBefore: number
  masteryAfter: number
  improvement: number
}

interface Verification {
  exercisesCompleted: number
  exercisesCorrect: number
  accuracy: number
  passed: boolean
  score: number
}

interface Risk {
  type: string
  description: string
  severity: 'low' | 'medium' | 'high'
  resolved: boolean
  recommendation?: string
}

interface FollowUp {
  immediate: string[]
  shortTerm: string[]
  longTerm: string[]
}

interface Achievement {
  type: string
  description: string
}

interface LearningSummary {
  summaryId: string
  studentId: string
  sessionId: string
  tutorAgentId: string
  topic: string
  completedAt: Date
  whatChanged: {
    concepts: ConceptChange[]
    duration: number
    phase: string
  }
  verification?: Verification
  risks: Risk[]
  followUp: FollowUp
  achievements: Achievement[]
}

const props = defineProps<{
  summary: LearningSummary
}>()

function formatDate(date: Date): string {
  const d = new Date(date)
  return d.toLocaleDateString('zh-CN', { 
    year: 'numeric', 
    month: 'long', 
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

function getImprovementClass(improvement: number): string {
  if ( improvement > 20) return 'excellent'
  if (improvement > 10) return 'good'
  if (improvement > 0) return 'normal'
  if (improvement > -10) return 'warning'
  return 'danger'
}

function getImprovementText(improvement: number): string {
  if (improvement > 0) return `+${improvement}%`
  return `${improvement}%`
}

function getRiskIcon(severity: string): string {
  switch (severity) {
    case 'high': return '🔴'
    case 'medium': return '🟡'
    case 'low': return '🟢'
    default: return '⚪'
  }
}

function getRiskTitle(type: string): string {
  const titles: Record<string, string> = {
    'concept_regression': '概念退步',
    'slow_progress': '进步缓慢',
    'low_accuracy': '准确率低',
    'knowledge_gap': '知识漏洞',
    'time_overrun': '超时学习'
  }
  return titles[type] || type
}

function getAchievementIcon(type: string): string {
  const icons: Record<string, string> = {
    'first_step': '🎉',
    'perfect_score': '💯',
    'rapid_progress': '🚀',
    'streak_3': '🔥',
    'streak_7': '⭐',
    'mastery_100': '👑'
  }
  return icons[type] || '🏆'
}
</script>

<style scoped>
.learning-summary-card {
  background: white;
  border-radius: 16px;
  padding: 1.5rem;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  padding-bottom: 1rem;
  border-bottom: 2px solid #f0f0f0;
}

.card-header h3 {
  margin: 0;
  color: #1a1a1a;
  font-size: 1.5rem;
}

.date {
  color: #666;
  font-size: 0.9rem;
}

.topic-section {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.topic-badge {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 0.5rem 1rem;
  border-radius: 20px;
  font-weight: bold;
}

.duration {
  color: #666;
  font-size: 0.9rem;
}

.section {
  margin-bottom: 1.5rem;
  padding-top: 1rem;
  border-top: 1px solid #f0f0f0;
}

.section h4 {
  margin: 0 0 1rem 0;
  color: #1a1a1a;
  font-size: 1.1rem;
}

.section h5 {
  margin: 0.75rem 0 0.5rem 0;
  color: #333;
  font-size: 1rem;
}

/* 概念变化 */
.concept-changes {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.concept-row {
  display: grid;
  grid-template-columns: 120px 1fr 30px 1fr 80px;
  align-items: center;
  gap: 0.75rem;
}

.concept-name {
  font-weight: bold;
  color: #1a1a1a;
}

.mastery-bar {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.bar-bg {
  flex: 1;
  height: 24px;
  background: #f0f0f0;
  border-radius: 12px;
  overflow: hidden;
  position: relative;
}

.bar-before,
.bar-after {
  position: absolute;
  height: 100%;
  transition: width 0.5s ease;
}

.bar-before {
  background: linear-gradient(90deg, #ffecd2 0%, #fcb69f 100%);
}

.bar-after {
  background: linear-gradient(90deg, #a8edea 0%, #fed6e3 100%);
}

.bar-after.excellent {
  background: linear-gradient(90deg, #43e97b 0%, #38f9d7 100%);
}

.bar-after.good {
  background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
}

.bar-after.warning {
  background: linear-gradient(90deg, #ffecd2 0%, #fcb69f 100%);
}

.bar-after.danger {
  background: linear-gradient(90deg, #ff9a9e 0%, #fecfef 100%);
}

.bar-value {
  min-width: 40px;
  font-weight: bold;
  color: #1a1a1a;
  font-size: 0.9rem;
}

.arrow {
  text-align: center;
  color: #666;
  font-size: 1.2rem;
}

.improvement {
  font-weight: bold;
  text-align: center;
}

.improvement.excellent,
.improvement.good {
  color: #43e97b;
}

.improvement.normal {
  color: #667eea;
}

.improvement.warning {
  color: #fcb69f;
}

.improvement.danger {
  color: #ff6b6b;
}

/* 验证结果 */
.verification-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 1rem;
  margin-bottom: 1rem;
}

.stat-box {
  text-align: center;
  padding: 1rem;
  background: #f5f5f5;
  border-radius: 12px;
}

.stat-icon {
  font-size: 2rem;
  margin-bottom: 0.5rem;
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

.pass-badge {
  text-align: center;
  padding: 0.75rem;
  border-radius: 8px;
  font-weight: bold;
  background: #f8d7da;
  color: #721c24;
}

.pass-badge.passed {
  background: #d4edda;
  color: #155724;
}

/* 风险列表 */
.risk-list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.risk-item {
  display: flex;
  gap: 0.75rem;
  padding: 1rem;
  border-radius: 8px;
  border-left: 4px solid;
}

.risk-item.high {
  background: #fff3cd;
  border-color: #dc3545;
}

.risk-item.medium {
  background: #fff3cd;
  border-color: #ffc107;
}

.risk-item.low {
  background: #d4edda;
  border-color: #28a745;
}

.risk-icon {
  font-size: 1.5rem;
}

.risk-content {
  flex: 1;
}

.risk-title {
  font-weight: bold;
  color: #1a1a1a;
  margin-bottom: 0.25rem;
}

.risk-desc {
  color: #666;
  font-size: 0.9rem;
  margin-bottom: 0.5rem;
}

.risk-rec {
  color: #1976d2;
  font-size: 0.85rem;
  font-style: italic;
}

/* 建议列表 */
.suggestion-group {
  margin-bottom: 1rem;
}

.suggestion-list {
  margin: 0;
  padding-left: 1.5rem;
}

.suggestion-list li {
  margin-bottom: 0.5rem;
  color: #333;
  line-height: 1.6;
}

/* 成就 */
.achievements {
  display: flex;
  flex-wrap: wrap;
  gap: 1rem;
}

.achievement-badge {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.75rem 1rem;
  background: linear-gradient(135deg, #fff7e6 0%, #ffe5b4 100%);
  border-radius: 12px;
  border: 2px solid #ffd700;
}

.achievement-icon {
  font-size: 1.5rem;
}

.achievement-text {
  color: #1a1a1a;
  font-weight: bold;
}
</style>
