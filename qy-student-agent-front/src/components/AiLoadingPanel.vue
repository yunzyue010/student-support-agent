<template>
  <a-card :style="{ marginTop: marginTop }">
    <a-result
      status="info"
      :title="title"
      :sub-title="steps[currentStep] || '初始化中...'"
    >
      <template #icon>
        <div class="thinking-icon">
          <LoadingOutlined style="font-size: 48px; color: #1890ff" />
        </div>
      </template>
      <div class="processing-steps">
        <a-steps 
          :current="currentStep" 
          size="small" 
          direction="vertical"
          :items="steps.map((step, index) => ({
            title: step,
            status: index < currentStep ? 'finish' : index === currentStep ? 'process' : 'wait'
          }))"
        />
        
        <!-- 流式出题展示区域 -->
        <div v-if="showStreamingQuestions && generatedQuestions.length > 0" class="streaming-questions">
          <a-divider style="margin: 16px 0">AI 正在出题</a-divider>
          <div class="questions-scroll-area">
            <transition-group name="question-slide">
              <div 
                v-for="(q, idx) in generatedQuestions" 
                :key="q.id || idx"
                class="question-card"
                :style="{ animationDelay: `${idx * 0.1}s` }"
              >
                <div class="question-number">第 {{ idx + 1 }} 题</div>
                <div class="question-text">{{ q.question }}</div>
                <div v-if="q.type" class="question-type">
                  <a-tag size="small" :color="getQuestionTypeColor(q.type)">
                    {{ getQuestionTypeText(q.type) }}
                  </a-tag>
                </div>
              </div>
            </transition-group>
            
            <!-- 打字光标效果 -->
            <div v-if="currentStep === 1 && !isComplete" class="typing-cursor">
              <span class="cursor-blink">|</span>
              <span class="typing-text">正在生成下一题...</span>
            </div>
          </div>
        </div>
        
        <a-divider />
        <div class="thinking-hint">
          <a-typography-text type="secondary">
            {{ hintText }}
          </a-typography-text>
        </div>
      </div>
    </a-result>
  </a-card>
</template>

<script setup lang="ts">
import { LoadingOutlined } from '@ant-design/icons-vue'

const props = withDefaults(defineProps<{
  /** 面板标题 */
  title: string
  /** 步骤文字数组 */
  steps: string[]
  /** 当前步骤索引 */
  currentStep: number
  /** 底部提示文字 */
  hintText?: string
  /** 上边距 */
  marginTop?: string
  /** 是否显示流式出题 */
  showStreamingQuestions?: boolean
  /** 已生成的题目列表 */
  generatedQuestions?: any[]
  /** 是否完成 */
  isComplete?: boolean
}>(), {
  hintText: 'AI 正在为你生成内容，请稍候...',
  marginTop: '24px',
  showStreamingQuestions: false,
  generatedQuestions: () => [],
  isComplete: false
})

const getQuestionTypeColor = (type: string) => {
  const colors: Record<string, string> = {
    choice: 'blue',
    fill: 'green',
    solve: 'orange',
    essay: 'purple'
  }
  return colors[type] || 'default'
}

const getQuestionTypeText = (type: string) => {
  const texts: Record<string, string> = {
    choice: '选择题',
    fill: '填空题',
    solve: '解答题',
    essay: '论述题'
  }
  return texts[type] || type
}
</script>

<style scoped>
.thinking-icon {
  animation: pulse 1.5s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.6; transform: scale(0.95); }
}

.processing-steps {
  max-width: 400px;
  margin: 0 auto;
  text-align: left;
}

.thinking-hint {
  text-align: center;
  animation: blink 2s ease-in-out infinite;
}

@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

/* 流式出题样式 */
.streaming-questions {
  margin-top: 16px;
  max-height: 300px;
  overflow-y: auto;
}

.questions-scroll-area {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.question-card {
  background: linear-gradient(135deg, #f5f7fa 0%, #e8eef5 100%);
  border-left: 3px solid #1890ff;
  border-radius: 8px;
  padding: 12px 16px;
  animation: slideInFade 0.5s ease-out forwards;
  opacity: 0;
  transform: translateX(-20px);
}

@keyframes slideInFade {
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

.question-number {
  font-size: 12px;
  color: #1890ff;
  font-weight: 600;
  margin-bottom: 6px;
}

.question-text {
  font-size: 14px;
  color: #262626;
  line-height: 1.6;
  margin-bottom: 8px;
}

.question-type {
  display: flex;
  justify-content: flex-end;
}

/* 打字光标效果 */
.typing-cursor {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  color: #8c8c8c;
  font-size: 13px;
}

.cursor-blink {
  font-size: 20px;
  color: #1890ff;
  animation: cursorBlink 1s step-end infinite;
  font-weight: bold;
}

@keyframes cursorBlink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0; }
}

.typing-text {
  animation: textPulse 1.5s ease-in-out infinite;
}

@keyframes textPulse {
  0%, 100% { opacity: 0.5; }
  50% { opacity: 1; }
}

/* 题目列表进入动画 */
.question-slide-enter-active {
  transition: all 0.5s ease-out;
}

.question-slide-enter-from {
  opacity: 0;
  transform: translateX(-30px) scale(0.95);
}

.question-slide-move {
  transition: transform 0.3s ease;
}

.question-slide-leave-active {
  transition: all 0.3s ease;
}

.question-slide-leave-to {
  opacity: 0;
  transform: translateX(30px);
}
</style>
