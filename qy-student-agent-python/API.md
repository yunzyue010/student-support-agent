# QY Student Agent Python 版 - API 文档

## 基础信息

- **基础 URL**: `http://localhost:3000`
- **API 文档**: 启动后访问 `http://localhost:3000/docs` (Swagger UI)
- **API 文档**: 启动后访问 `http://localhost:3000/redoc` (ReDoc)

## API 端点列表

### 1. 健康检查

```
GET /health
```

**响应示例:**
```json
{
  "status": "ok",
  "timestamp": "2026-05-25T00:00:00Z",
  "version": "2.0.0"
}
```

---

### 2. 学生管理

#### 2.1 注册学生

```
POST /api/students/register
```

**请求体:**
```json
{
  "studentId": "student_001",
  "name": "张三",
  "level": "high",
  "learningStyle": "visual"
}
```

**响应:**
```json
{
  "success": true,
  "data": {
    "studentId": "student_001",
    "name": "张三",
    "level": "high",
    "learningStyle": "visual"
  }
}
```

#### 2.2 获取学生列表

```
GET /api/students
```

**响应:**
```json
{
  "success": true,
  "data": [
    {
      "student_id": "student_001",
      "name": "张三",
      "level": "high",
      "total_sessions": 10,
      "total_learning_minutes": 300,
      "average_score": 85.5,
      "created_at": "2026-05-20T00:00:00Z",
      "updated_at": "2026-05-25T00:00:00Z"
    }
  ]
}
```

#### 2.3 获取学生知识图谱

```
GET /api/students/{student_id}
```

**响应:**
```json
{
  "success": true,
  "data": {
    "studentId": "student_001",
    "name": "张三",
    "level": "high",
    "concepts": {
      "牛顿定律": {
        "conceptName": "牛顿定律",
        "subject": "physics",
        "masteryLevel": 85,
        "timesPracticed": 20,
        "timesCorrect": 17
      }
    },
    "learningHistory": [...],
    "preferences": {...},
    "statistics": {...}
  }
}
```

---

### 3. 教学 API

#### 3.1 教学（非流式）

```
POST /api/teach
```

**请求体:**
```json
{
  "studentId": "student_001",
  "request": "什么是牛顿第一定律？"
}
```

**响应:**
```json
{
  "success": true,
  "data": {
    "success": true,
    "content": "牛顿第一定律，也称为惯性定律...",
    "sessionId": "session_123456",
    "memoryContext": {...}
  }
}
```

#### 3.2 教学（流式 - SSE）

```
POST /api/teach/stream
```

**请求体:**
```json
{
  "studentId": "student_001",
  "request": "什么是牛顿第一定律？"
}
```

**SSE 事件流:**
```
event: message
data: {"type": "start", "message": "开始生成回复..."}

event: message
data: {"type": "chunk", "index": 1, "content": "牛顿第一定律..."}

event: message
data: {"type": "chunk", "index": 2, "content": "也称为惯性定律..."}

event: message
data: {"type": "done"}
```

---

### 4. 学习流程

#### 4.1 创建学习流程

```
POST /api/learning-flows
```

**请求体:**
```json
{
  "studentId": "student_001",
  "topic": "牛顿定律",
  "subject": "physics"
}
```

**响应:**
```json
{
  "success": true,
  "data": {
    "flowId": "flow_1234567890_0001",
    "studentId": "student_001",
    "topic": "牛顿定律",
    "subject": "physics",
    "currentPhase": "learn",
    "phaseProgress": {
      "learn": {"completed": false, "progress": 0},
      "practice": {"completed": false, "progress": 0},
      "test": {"completed": false, "progress": 0}
    },
    "startedAt": "2026-05-25T00:00:00Z"
  }
}
```

#### 4.2 获取未完成流程

```
GET /api/students/{student_id}/unfinished-flow?topic=xxx
```

#### 4.3 获取流程详情

```
GET /api/learning-flows/{flow_id}
```

#### 4.4 更新阶段进度

```
PUT /api/learning-flows/{flow_id}/progress
```

**请求体:**
```json
{
  "phase": "learn",
  "progress": 75,
  "data": {"currentTopic": "牛顿第一定律"}
}
```

#### 4.5 更新当前阶段

```
PUT /api/learning-flows/{flow_id}/phase
```

**请求体:**
```json
{
  "currentPhase": "practice"
}
```

#### 4.6 完成流程

```
PUT /api/learning-flows/{flow_id}/complete
```

#### 4.7 放弃流程

```
PUT /api/learning-flows/{flow_id}/abandon
```

#### 4.8 获取活跃流程

```
GET /api/students/{student_id}/active-flows
```

---

### 5. 统计和报告

#### 5.1 获取统计数据

```
GET /api/stats?studentId=xxx&period=week|month|all
```

**参数:**
- `studentId` (可选): 学生ID，不传则返回全局统计
- `period` (可选): 时间周期，默认 `week`

**响应 (学生统计):**
```json
{
  "success": true,
  "data": {
    "totalSessions": 10,
    "totalMinutes": 300,
    "averageScore": 85.5,
    "streakDays": 5,
    "lastActiveDate": "2026-05-25T00:00:00Z",
    "recentActivity": [...],
    "topicStats": [...]
  }
}
```

**响应 (全局统计):**
```json
{
  "success": true,
  "data": {
    "totalStudents": 50,
    "totalSessions": 500,
    "recentSessions": 100,
    "period": "week"
  }
}
```

#### 5.2 生成学习报告

```
GET /api/reports/{student_id}?period=week|month|all
```

**响应:**
```json
{
  "success": true,
  "data": {
    "studentId": "student_001",
    "studentName": "张三",
    "period": "week",
    "generatedAt": "2026-05-25T00:00:00Z",
    "statistics": {
      "totalStudyTime": 300,
      "totalSessions": 10,
      "totalConcepts": 15,
      "masteredConcepts": 8,
      "weakConcepts": 3,
      "averageMastery": 75.5
    },
    "conceptAnalysis": {
      "weak": [...],
      "strong": [...],
      "all": [...]
    },
    "suggestions": [
      "重点复习薄弱概念：xxx、yyy",
      "可以进行进阶学习：zzz"
    ],
    "recentActivity": [...],
    "achievements": {
      "streakDays": 5,
      "totalHours": 5,
      "masteredConcepts": 8,
      "testPassRate": 80
    }
  }
}
```

---

### 6. 会话管理

#### 6.1 获取会话详情

```
GET /api/sessions/{session_id}
```

**响应:**
```json
{
  "success": true,
  "data": {
    "sessionId": "session_123",
    "studentId": "student_001",
    "topic": "牛顿定律",
    "currentPhase": "explanation",
    "progress": {...},
    "messages": [...],
    "startedAt": "2026-05-25T00:00:00Z",
    "lastActivityAt": "2026-05-25T00:10:00Z",
    "completedAt": null
  }
}
```

#### 6.2 关闭会话

```
POST /api/sessions/{session_id}/close
```

**响应:**
```json
{
  "success": true,
  "message": "会话已关闭",
  "data": {
    "sessionId": "session_123",
    "completedAt": "2026-05-25T00:30:00Z"
  }
}
```

#### 6.3 获取学生会话列表

```
GET /api/students/{student_id}/sessions?limit=20
```

**响应:**
```json
{
  "success": true,
  "data": [
    {
      "sessionId": "session_123",
      "topic": "牛顿定律",
      "currentPhase": "completed",
      "startedAt": "2026-05-25T00:00:00Z",
      "completedAt": "2026-05-25T00:30:00Z"
    }
  ]
}
```

---

### 7. 教学工具

#### 7.1 概念讲解

```
POST /api/tools/explain
```

**请求体:**
```json
{
  "topic": "牛顿第一定律",
  "level": "high",
  "includeAnalogy": true,
  "includeExamples": true,
  "forceRefresh": false
}
```

**响应:**
```json
{
  "success": true,
  "data": {
    "topic": "牛顿第一定律",
    "content": "概念定义：...\n核心要点：...\n...",
    "level": "high",
    "cached": false
  }
}
```

#### 7.2 生成练习题

```
POST /api/tools/practice
```

**请求体:**
```json
{
  "topic": "牛顿定律",
  "difficulty": 3,
  "count": 5,
  "questionType": "mixed",
  "forceRefresh": false
}
```

**响应:**
```json
{
  "success": true,
  "data": {
    "topic": "牛顿定律",
    "difficulty": 3,
    "questions": [
      {
        "type": "choice",
        "question": "牛顿第一定律又称为？",
        "options": ["A. 惯性定律", "B. 加速度定律", "C. 作用力定律", "D. 反作用力定律"],
        "answer": "A",
        "explanation": "牛顿第一定律描述了物体的惯性..."
      }
    ],
    "cached": false
  }
}
```

#### 7.3 创建抽认卡

```
POST /api/tools/flashcards
```

**请求体:**
```json
{
  "topic": "牛顿定律",
  "count": 10,
  "forceRefresh": false
}
```

**响应:**
```json
{
  "success": true,
  "data": {
    "topic": "牛顿定律",
    "cards": [
      {
        "front": "牛顿第一定律的内容是什么？",
        "back": "物体在不受外力作用时，保持静止或匀速直线运动状态",
        "difficulty": 3
      }
    ],
    "cached": false
  }
}
```

#### 7.4 创建思维导图

```
POST /api/tools/mindmap
```

**请求体:**
```json
{
  "topic": "牛顿定律",
  "depth": 3,
  "forceRefresh": false
}
```

**响应:**
```json
{
  "success": true,
  "data": {
    "topic": "牛顿定律",
    "mindmap": {
      "label": "牛顿定律",
      "children": [
        {
          "label": "第一定律",
          "children": [
            {"label": "惯性", "children": []},
            {"label": "参考系", "children": []}
          ]
        }
      ]
    },
    "cached": false
  }
}
```

#### 7.5 推荐学习路径

```
POST /api/tools/recommend
```

**请求体:**
```json
{
  "studentId": "student_001",
  "goal": "系统学习",
  "timeFrame": "month",
  "forceRefresh": false
}
```

**响应:**
```json
{
  "success": true,
  "data": {
    "studentId": "student_001",
    "goal": "系统学习",
    "timeFrame": "month",
    "phases": [
      {
        "name": "基础阶段",
        "duration": "1周",
        "topics": ["牛顿第一定律", "牛顿第二定律"],
        "objectives": ["理解基本概念", "掌握公式应用"],
        "milestones": ["完成基础练习"]
      }
    ],
    "suggestions": ["建议每天学习30分钟"],
    "cached": false
  }
}
```

---

## 错误响应格式

所有 API 错误统一返回以下格式：

```json
{
  "detail": "错误描述信息"
}
```

**常见 HTTP 状态码:**
- `200`: 成功
- `400`: 请求参数错误
- `404`: 资源不存在
- `500`: 服务器内部错误

---

## 认证

当前版本暂未实现认证机制，生产环境建议添加 JWT 或其他认证方式。

---

## 数据模型

### 学生水平 (level)
- `elementary`: 小学
- `middle`: 初中
- `high`: 高中
- `college`: 大学
- `professional`: 专业

### 学习风格 (learningStyle)
- `visual`: 视觉型
- `auditory`: 听觉型
- `kinesthetic`: 动觉型
- `reading`: 阅读型

### 学习流程阶段 (currentPhase)
- `learn`: 学习阶段
- `practice`: 练习阶段
- `test`: 测试阶段
- `completed`: 已完成
- `abandoned`: 已放弃

---

## 快速测试

### 使用 curl 测试

```bash
# 1. 健康检查
curl http://localhost:3000/health

# 2. 注册学生
curl -X POST http://localhost:3000/api/students/register \
  -H "Content-Type: application/json" \
  -d '{"studentId":"test_001","name":"测试学生","level":"high","learningStyle":"visual"}'

# 3. 获取学生列表
curl http://localhost:3000/api/students

# 4. 教学请求
curl -X POST http://localhost:3000/api/teach \
  -H "Content-Type: application/json" \
  -d '{"studentId":"test_001","request":"什么是牛顿第一定律？"}'

# 5. 获取统计
curl "http://localhost:3000/api/stats?studentId=test_001&period=week"

# 6. 生成报告
curl "http://localhost:3000/api/reports/test_001?period=week"

# 7. 概念讲解
curl -X POST http://localhost:3000/api/tools/explain \
  -H "Content-Type: application/json" \
  -d '{"topic":"牛顿第一定律","level":"high"}'
```

---

## 注意事项

1. **环境变量**: 确保 `.env` 文件配置正确，特别是数据库和 LLM 配置
2. **数据库**: 启动前需要执行数据库迁移 `python -m src.database.migrate`
3. **LLM API**: 需要配置通义千问 API Key 才能使用教学功能
4. **缓存**: 工具 API 的缓存功能待实现（标记为 TODO）
5. **安全检查**: 所有教学请求都会经过安全检查器过滤
