<template>
  <div class="chat-container">
    <!-- 顶部标题 -->
    <div class="chat-header">
      <h2 style="margin: 0"><MessageOutlined style="margin-right: 8px" />智能教学对话</h2>
      <a-tag color="blue">{{ studentStore.currentStudent?.name || studentId }}</a-tag>
    </div>

    <!-- 快捷操作按钮 -->
    <div class="quick-actions">
      <a-space :size="[8, 8]" wrap>
        <a-button size="small" @click="navigateTo('learn')">
          <template #icon><BookOutlined /></template>
          学习新概念
        </a-button>
        <a-button size="small" @click="navigateTo('practice')">
          <template #icon><EditOutlined /></template>
          我要练习
        </a-button>
        <a-button size="small" @click="navigateTo('test')">
          <template #icon><FileTextOutlined /></template>
          进行测试
        </a-button>
        <a-button size="small" @click="navigateTo('review')">
          <template #icon><CreditCardOutlined /></template>
          复习卡片
        </a-button>
        <a-button size="small" @click="navigateTo('graph')">
          <template #icon><ApartmentOutlined /></template>
          知识图谱
        </a-button>
        <a-button size="small" @click="navigateTo('path')">
          <template #icon><CompassOutlined /></template>
          学习路径
        </a-button>
      </a-space>
    </div>

    <!-- 智能建议 -->
    <div v-if="suggestions.length > 0" class="suggestions">
      <a-alert
        type="info"
        show-icon
        style="margin-bottom: 8px"
      >
        <template #message>
          <span><BulbOutlined style="margin-right: 8px" />智能建议</span>
        </template>
        <template #description>
          <a-space direction="vertical" :size="4" style="width: 100%">
            <div 
              v-for="(suggestion, index) in suggestions" 
              :key="index"
              class="suggestion-item"
              @click="useSuggestion(suggestion)"
            >
              {{ suggestion }}
            </div>
          </a-space>
        </template>
      </a-alert>
    </div>
    
    <!-- 消息列表 -->
    <div class="messages" ref="messagesContainer">
      <a-empty 
        v-if="messages.length === 0" 
        description="开始你的学习之旅吧！输入问题开始教学 👇"
        style="padding: 60px 0"
      />
      
      <div 
        v-for="msg in messages" 
        :key="msg.id" 
        :class="['message', msg.role]"
      >
        <div class="message-bubble" :class="msg.role">
          <div v-if="msg.role === 'agent'" class="message-role"><RobotOutlined style="margin-right: 4px" />AI助教</div>
          <div class="message-content" v-html="formatContent(msg.content)"></div>
          <div v-if="msg.sentiment" class="message-sentiment">
            {{ msg.sentiment }}
          </div>
        </div>
      </div>
      
      <div v-if="loading" class="message agent">
        <div class="message-bubble agent">
          <a-spin size="small" />
          <span style="margin-left: 8px">思考中...</span>
        </div>
      </div>
    </div>

    <!-- 输入区域 -->
    <div class="input-area">
      <a-textarea
        v-model:value="inputMessage"
        placeholder="输入你的问题，例如：什么是函数？"
        @pressEnter="handleEnter"
        :disabled="loading"
        :auto-size="{ minRows: 1, maxRows: 4 }"
        :maxlength="500"
        show-count
        style="margin-bottom: 8px"
      />
      <div style="display: flex; align-items: center">
        <a-space>
          <a-button 
            @click="sendMessage" 
            :loading="loading" 
            type="primary"
            :disabled="!inputMessage.trim() || inputMessage.length > 500"
          >
            发送
          </a-button>
          <a-button @click="clearMessages" :disabled="messages.length === 0">
            清空对话
          </a-button>
        </a-space>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import { useStudentStore } from '@/stores/student.store'
import { marked } from 'marked'
import { 
  BookOutlined, 
  EditOutlined, 
  FileTextOutlined, 
  CreditCardOutlined, 
  ApartmentOutlined, 
  CompassOutlined, 
  BulbOutlined, 
  RobotOutlined 
} from '@ant-design/icons-vue'

const route = useRoute()
const router = useRouter()
const studentStore = useStudentStore()
// 默认匿名用户
const CURRENT_STUDENT_ID = 'anonymous'
const studentId = CURRENT_STUDENT_ID
const inputMessage = ref('')
const loading = ref(false)
const messages = ref<Array<{ 
  id: string
  role: string
  content: string
  sentiment?: string
}>>([])
const messagesContainer = ref<HTMLElement | null>(null)

// 智能建议
const suggestions = computed(() => {
  const suggestions: string[] = []
  
  if (studentStore.weakConcepts.length > 0) {
    suggestions.push(`你的薄弱概念是：${studentStore.weakConcepts.slice(0, 2).join('、')}，要重点复习吗？`)
  }
  
  if (studentStore.strongConcepts.length > 0) {
    suggestions.push(`你已经掌握了${studentStore.strongConcepts.length}个概念，要进行测试挑战吗？`)
  }
  
  if (messages.value.length === 0) {
    suggestions.push('今天想学习什么新概念？')
    suggestions.push('我可以帮你讲解、出题、或者生成复习卡片')
  }
  
  return suggestions
})

/**
 * 使用流式方式调用教学 API
 */
const useStreamTeach = (studentId: string, request: string, onChunk: (chunk: string) => void): Promise<void> => {
  return new Promise((resolve, reject) => {
    const eventSource = new EventSourcePolyfill(`/api/teach/stream`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      payload: JSON.stringify({ studentId, request }),
    })

    eventSource.onmessage = (event: MessageEvent) => {
      try {
        const data = JSON.parse(event.data)
        
        if (data.type === 'start') {
          console.log('开始生成回复...')
        } else if (data.type === 'chunk') {
          onChunk(data.content)
          
          // 滚动到底部
          nextTick(() => {
            scrollToBottom()
          })
        } else if (data.type === 'done') {
          eventSource.close()
          resolve()
        } else if (data.type === 'error') {
          eventSource.close()
          reject(new Error(data.message || data.data?.content || '生成失败'))
        }
      } catch (error) {
        console.error('解析流式数据失败:', error)
      }
    }

    eventSource.onerror = (_error) => {
      eventSource.close()
      reject(new Error('流式连接失败'))
    }
  })
}

// 简化的 EventSource 支持 POST 请求
class EventSourcePolyfill {
  private xhr: XMLHttpRequest
  private url: string
  private options: any
  private buffer: string = ''

  constructor(url: string, options: any = {}) {
    this.url = url
    this.options = options
    this.xhr = new XMLHttpRequest()
    this.connect()
  }

  private connect() {
    this.xhr.open(this.options.method || 'POST', this.url, true)
    
    if (this.options.headers) {
      Object.entries(this.options.headers).forEach(([key, value]: [string, any]) => {
        this.xhr.setRequestHeader(key, value)
      })
    }

    this.xhr.onreadystatechange = () => {
      if (this.xhr.readyState === XMLHttpRequest.LOADING || this.xhr.readyState === XMLHttpRequest.DONE) {
        const newText = this.xhr.responseText.slice(this.buffer.length)
        this.buffer = this.xhr.responseText
        
        const lines = newText.split('\n')
        let dataLine = ''
        
        lines.forEach(line => {
          if (line.startsWith('data: ')) {
            dataLine = line.slice(6)
            if (this.onmessage) {
              this.onmessage({ data: dataLine } as MessageEvent)
            }
          }
        })
        
        if (this.xhr.readyState === XMLHttpRequest.DONE) {
          if (this.xhr.status >= 400) {
            if (this.onerror) {
              this.onerror(new Error('Request failed'))
            }
          }
        }
      }
    }

    this.xhr.onerror = () => {
      if (this.onerror) {
        this.onerror(new Error('Network error'))
      }
    }

    this.xhr.send(this.options.payload || null)
  }

  onmessage: ((event: MessageEvent) => void) | null = null
  onerror: ((error: any) => void) | null = null

  close() {
    this.xhr.abort()
  }
}

// 快捷导航
const navigateTo = (mode: string) => {
  const routes: Record<string, string> = {
    learn: `/learn/${studentId}`,
    practice: `/practice/${studentId}`,
    test: `/test/${studentId}`,
    review: `/review/${studentId}`,
    graph: `/graph/${studentId}`,
    path: `/path/${studentId}`
  }
  
  if (routes[mode]) {
    router.push(routes[mode])
  }
}

// 使用建议
const useSuggestion = (suggestion: string) => {
  inputMessage.value = suggestion.replace(/^.*?[：:]\s*/, '')
}

// 处理回车
const handleEnter = (e: KeyboardEvent) => {
  if (!e.shiftKey) {
    e.preventDefault()
    sendMessage()
  }
}

// 清空对话
const clearMessages = () => {
  messages.value = []
  message.success('对话已清空')
}

// 滚动到底部
const scrollToBottom = () => {
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

const sendMessage = async () => {
  if (!inputMessage.value.trim() || loading.value) return

  const userMsg = {
    id: Date.now().toString(),
    role: 'student',
    content: inputMessage.value,
  }
  messages.value.push(userMsg)
  
  const currentInput = inputMessage.value
  inputMessage.value = ''
  loading.value = true

  // 创建 AI 消息占位符
  const agentMsgId = (Date.now() + 1).toString()
  const agentMsg = {
    id: agentMsgId,
    role: 'agent',
    content: '',
    sentiment: '😊'
  }
  messages.value.push(agentMsg)

  try {
    await useStreamTeach(studentId, currentInput, (chunk: string) => {
      const msg = messages.value.find(m => m.id === agentMsgId)
      if (msg) {
        msg.content += chunk
      }
    })
  } catch (error: any) {
    const errorMsg = {
      id: (Date.now() + 1).toString(),
      role: 'agent',
      content: '❌ ' + (error.response?.data?.error || '发送失败，请稍后重试'),
      sentiment: '😟'
    }
    messages.value.push(errorMsg)
    message.error('发送失败')
  } finally {
    loading.value = false
  }
  
  nextTick(() => {
    scrollToBottom()
  })
}

// 增强的 Markdown 渲染
const formatContent = (content: string) => {
  try {
    // 使用 marked 库渲染 Markdown
    const html = marked(content) as string
    
    // 添加代码高亮类
    return html
      .replace(/<pre><code class="language-(\w+)">/g, '<pre><code class="hljs language-$1">')
  } catch (_error) {
    // 降级处理
    return content
      .replace(/\n/g, '<br>')
      .replace(/# (.*)/g, '<h3>$1</h3>')
      .replace(/## (.*)/g, '<h4>$1</h4>')
      .replace(/\*\*(.*)\*\*/g, '<strong>$1</strong>')
  }
}

// 加载学生信息
onMounted(async () => {
  try {
    await studentStore.loadStudentDetail(studentId)
  } catch (_error) {
    console.error('加载学生信息失败')
  }
})
</script>

<style scoped>
.chat-container {
  height: 100vh;
  display: flex;
  flex-direction: column;
  padding: 0;
  margin: 0;
  background: #ffffff;
}

.chat-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 0;
  padding: 16px 24px;
  background: white;
  border-bottom: 1px solid #e8e8e8;
}

.quick-actions {
  margin-bottom: 0;
  padding: 12px 24px;
  background: white;
  border-bottom: 1px solid #e8e8e8;
}

.suggestions {
  margin-bottom: 0;
  padding: 12px 24px;
  background: white;
  border-bottom: 1px solid #e8e8e8;
}

.suggestion-item {
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 4px;
  transition: background 0.2s;
}

.suggestion-item:hover {
  background: #e6f7ff;
}

.messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px 24px;
  background: #fafafa;
}

.message {
  margin-bottom: 16px;
}

.message.student {
  text-align: right;
}

.message.agent {
  text-align: left;
}

.message-bubble {
  display: inline-block;
  padding: 12px 16px;
  border-radius: 12px;
  max-width: 75%;
  word-wrap: break-word;
  line-height: 1.6;
  position: relative;
}

.message-bubble.student {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.message-bubble.agent {
  background: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  border: 1px solid #f0f0f0;
}

.message-role {
  font-size: 12px;
  color: #999;
  margin-bottom: 4px;
  font-weight: 500;
}

.message-content {
  font-size: 14px;
}

.message-content :deep(h3) {
  margin: 12px 0 8px;
  font-size: 16px;
}

.message-content :deep(h4) {
  margin: 10px 0 6px;
  font-size: 15px;
}

.message-content :deep(pre) {
  background: #f6f8fa;
  padding: 12px;
  border-radius: 6px;
  overflow-x: auto;
  margin: 8px 0;
}

.message-content :deep(code) {
  background: #f6f8fa;
  padding: 2px 6px;
  border-radius: 4px;
  font-family: 'Courier New', monospace;
  font-size: 13px;
}

.message-sentiment {
  position: absolute;
  bottom: -20px;
  right: 0;
  font-size: 16px;
}

.input-area {
  margin-top: 0;
  padding: 16px 24px;
  background: white;
  border-top: 1px solid #e8e8e8;
}
</style>
