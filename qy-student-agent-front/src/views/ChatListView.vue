<template>
  <div class="chat-list-container">
    <div class="page-header">
      <h2><MessageOutlined style="margin-right: 8px" />教学对话</h2>
    </div>
    
    <div class="content-area">
      <a-card>
        <template #title>
          <div style="font-size: 16px; font-weight: bold">选择学生开始教学</div>
        </template>
        
        <a-table 
          :columns="columns" 
          :data-source="students" 
          :loading="loading"
          :pagination="{ pageSize: 10 }"
          row-key="student_id"
        >
          <template #bodyCell="{ column, record }">
            <template v-if="column.key === 'level'">
              <a-tag>{{ getLevelText(record.level) }}</a-tag>
            </template>
            <template v-else-if="column.key === 'action'">
              <a-button type="primary" size="small" @click="startChat(record)">
                开始对话
              </a-button>
            </template>
          </template>
        </a-table>
        
        <a-empty v-if="!loading && students.length === 0" description="暂无学生，请先注册学生">
          <a-button type="primary" @click="$router.push('/students')">去注册学生</a-button>
        </a-empty>
      </a-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import { MessageOutlined } from '@ant-design/icons-vue'
import { studentApi } from '@/api/student.api'

const router = useRouter()
const students = ref<any[]>([])
const loading = ref(false)

const columns = [
  { title: '学生ID', dataIndex: 'student_id', key: 'student_id', width: 200 },
  { title: '姓名', dataIndex: 'name', key: 'name', width: 150 },
  { title: '级别', dataIndex: 'level', key: 'level', width: 120 },
  { title: '学习次数', dataIndex: 'total_sessions', key: 'total_sessions', width: 120 },
  { title: '学习时长(分)', dataIndex: 'total_learning_minutes', key: 'total_learning_minutes' },
  { title: '操作', key: 'action', width: 120 }
]

onMounted(async () => {
  await loadStudents()
})

const loadStudents = async () => {
  loading.value = true
  try {
    const response: any = await studentApi.getStudents()
    students.value = response.data || []
  } catch (error) {
    message.error('加载学生列表失败')
  } finally {
    loading.value = false
  }
}

const startChat = (row: any) => {
  router.push(`/chat/${row.student_id}`)
}

const getLevelText = (level: string) => {
  const map: Record<string, string> = {
    elementary: '小学',
    middle: '初中',
    high: '高中',
    college: '大学',
  }
  return map[level] || level
}
</script>

<style scoped>
.chat-list-container {
  padding: 0;
  margin: 0;
  background: #fafafa;
  min-height: 100vh;
}

.page-header {
  padding: 16px 24px;
  background: white;
  border-bottom: 1px solid #e8e8e8;
}

.page-header h2 {
  margin: 0;
}

.content-area {
  padding: 24px;
}
</style>
