# 🎓 智能教学助手系统 (QY Student Agent)

基于 Claude Code 架构模式设计的企业级智能教学助手系统。

## 📋 项目简介

这是一个采用**多 Agent 协作架构**的智能教学系统，通过协调不同类型的教学 Agent（讲师、解题教练、考官等）为学生提供个性化、自适应的学习体验。

### 核心设计理念

1. **Role-Based Agent Pattern** - 角色化 Agent 设计
2. **Coordinator-Worker Pattern** - 协调器-工作器模式
3. **Permission & Safety Pattern** - 权限与安全控制
4. **Progressive Learning Path** - 渐进式学习路径
5. **Memory & Context Pattern** - 记忆与上下文管理
6. **Experience as Asset Pattern** - 执行即经验（QoderWake）

### ✨ 最新升级（Phase 1-8）

基于QoderWake的"数字员工"理念，教学助手已从"工具"升级为"有记忆、有经验、有个性的数字教师团队"：

- ✅ **Phase 1**: 多Agent记忆系统 - 短期/长期记忆，经验积累
- ✅ **Phase 2**: 教师履历系统 - 持久化身份，成长轨迹
- ✅ **Phase 3**: 结构化学习总结 - Delivery Summary，成就系统
- ✅ **Phase 4**: 任务派发系统 - 四种触发方式，智能调度
- ✅ **Phase 5**: 安全权限中心 - 工具权限，内容过滤
- ✅ **Phase 7**: 前端可视化 - 教师团队面板，学习热力图
- ✅ **Phase 8**: API与配置 - RESTful API，环境配置

## 🏗️ 架构设计

### 系统架构图

```
┌─────────────────────────────────────────────────────────┐
│                   智能教学助手引擎                        │
│                  (IntelligentTutorSystem)                 │
└────────────┬────────────────────────────────┬────────────┘
             │                                │
             ▼                                ▼
┌─────────────────────┐          ┌──────────────────────┐
│  学习协调器          │          │  记忆管理系统         │
│  (Coordinator)      │          │  (MemoryManager)      │
│                     │          │                      │
│  - 需求分析          │          │  - 知识图谱           │
│  - 计划编排          │          │  - 学习历史           │
│  - 结果综合          │          │  - 长期记忆           │
└────────┬────────────┘          └──────────┬───────────┘
         │                                  │
         ▼                                  ▼
┌─────────────────────────────────────────────────────────┐
│                    教学 Agent 层                          │
├──────────┬──────────┬──────────┬──────────┬─────────────┤
│ 讲师     │ 解题教练 │ 考官     │ 复习助手 │ 同伴辅导     │
│ Lecturer │Solver    │Examiner  │Reviewer  │PeerTutor    │
└──────────┴──────────┴──────────┴──────────┴─────────────┘
         │                                  │
         ▼                                  ▼
┌─────────────────────────────────────────────────────────┐
│                    教学工具层                             │
│  概念讲解 │ 练习生成 │ 作业批改 │ 测试生成 │ 提示提供    │
└─────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────┐
│                    安全检查层                             │
│  内容安全 │ 强度控制 │ 难度适配 │ 时间管理               │
└─────────────────────────────────────────────────────────┘
```

## 📁 项目结构

```
qy-student-agent/
├── src/
│   ├── types.ts              # 核心类型定义
│   ├── constants.ts          # 常量配置（系统提示词、工具定义等）
│   ├── memory-manager.ts     # 学生记忆管理器
│   ├── coordinator.ts        # 学习协调器
│   ├── safety-checker.ts     # 安全检查器
│   ├── tools.ts              # 教学工具系统
│   ├── tutor-engine.ts       # 主引擎（整合所有组件）
│   └── example.ts            # 使用示例
├── package.json
├── tsconfig.json
└── README.md
```

## 🚀 快速开始

### 安装依赖

```bash
npm install
```

### 运行示例

```bash
npm run example
```

### 基本使用

```typescript
import { createTutorSystem } from './tutor-engine';
import { StudentLevel } from './types';

// 1. 创建教学系统
const tutor = createTutorSystem();

// 2. 注册学生
await tutor.registerStudent({
  studentId: 'student_001',
  name: '小明',
  level: StudentLevel.High
});

// 3. 处理学习请求
const response = await tutor.handleStudentRequest(
  'student_001',
  '什么是函数？'
);

console.log(response.content);
```

## 🎯 核心功能

### 1. 多角色 Agent 系统

系统包含 7 种专业教学 Agent：

| Agent 类型 | 职责 | 使用场景 |
|-----------|------|---------|
| **讲师** (Lecturer) | 讲解概念 | 新知识学习 |
| **解题教练** (ProblemSolver) | 引导解题 | 练习辅导 |
| **考官** (Examiner) | 测试评估 | 知识检验 |
| **复习助手** (Reviewer) | 总结归纳 | 考前复习 |
| **实验助手** (LabAssistant) | 实践指导 | 实验课程 |
| **同伴辅导** (PeerTutor) | 互动答疑 | 日常交流 |
| **学业规划师** (Advisor) | 路径规划 | 长期学习 |

### 2. 智能协调编排

系统会根据学生请求自动编排教学流程：

```
学生请求："我想学习函数"
    ↓
协调器分析需求
    ↓
生成教学计划：
  ├─ 讲师讲解概念
  ├─ 解题教练提供练习
  └─ 考官测试理解
    ↓
综合结果，生成学习报告
```

### 3. 知识图谱与记忆

系统为每个学生维护完整的知识图谱：

```typescript
interface StudentKnowledgeGraph {
  concepts: {
    [concept: string]: {
      masteryLevel: number;      // 掌握度 0-100
      timesPracticed: number;    // 练习次数
      commonMistakes: string[];  // 常见错误
    }
  };
  learningHistory: LearningHistory[];
  longTermMemory: {
    strengths: string[];
    weaknesses: string[];
  };
}
```

### 4. 安全检查系统

多层安全检查确保学习质量：

- ✅ **内容安全**：防止作弊、代写等行为
- ✅ **强度控制**：避免过度学习
- ✅ **难度适配**：确保内容适合学生水平
- ✅ **时间管理**：合理分配学习时间

### 5. 教学工具集

提供 15+ 种教学工具：

| 工具 | 功能 |
|------|------|
| explain_concept | 概念讲解 |
| generate_practice | 生成练习 |
| grade_assignment | 批改作业 |
| generate_test | 生成测试 |
| provide_hint | 提供提示 |
| summarize | 总结要点 |
| create_mind_map | 创建思维导图 |
| ... | ... |

## 💡 使用场景

### 场景 1：概念学习

```typescript
const response = await tutor.handleStudentRequest(
  'student_001',
  '什么是面向对象编程？'
);
```

**系统行为**：
1. 讲师 Agent 讲解概念
2. 提供生活类比和代码示例
3. 生成练习题巩固理解

### 场景 2：练习辅导

```typescript
const response = await tutor.handleStudentRequest(
  'student_001',
  '我想练习二次方程的题目'
);
```

**系统行为**：
1. 解题教练 Agent 生成分层练习题
2. 逐步引导学生思考
3. 提供提示而非直接答案

### 场景 3：测试评估

```typescript
const response = await tutor.handleStudentRequest(
  'student_001',
  '给我出个函数测试'
);
```

**系统行为**：
1. 考官 Agent 生成测试卷
2. 自动批改并评分
3. 分析薄弱环节

### 场景 4：复习总结

```typescript
const response = await tutor.handleStudentRequest(
  'student_001',
  '帮我复习三角函数'
);
```

**系统行为**：
1. 复习助手 Agent 总结要点
2. 创建思维导图
3. 生成自测题

## 🔧 扩展开发

### 添加新的 Agent 角色

```typescript
// 在 constants.ts 中添加
export const AGENT_SYSTEM_PROMPTS = {
  // ... 现有 Agent
  MyCustomAgent: `你的系统提示词...`
};

// 在 types.ts 中添加
export enum TutorAgentType {
  // ... 现有类型
  MyCustomAgent = 'my_custom_agent'
}
```

### 添加新的教学工具

```typescript
// 在 tools.ts 中添加
function createMyCustomTool(): TeachingTool {
  return {
    name: 'my_custom_tool',
    description: '工具描述',
    inputSchema: { /* ... */ },
    execute: async (input, context) => {
      // 工具逻辑
      return { /* 结果 */ };
    }
  };
}
```

### 自定义安全检查规则

```typescript
// 在 safety-checker.ts 中修改
private checkContentSafety(request: string): SafetyCheckResult {
  // 添加自定义检查逻辑
}
```

## 📊 学习报告示例

```json
{
  "studentId": "student_001",
  "topic": "综合",
  "period": "week",
  "conceptsMasterd": [
    {
      "concept": "函数",
      "masteryLevel": 85,
      "improvement": 15
    }
  ],
  "statistics": {
    "totalSessions": 5,
    "totalTime": 150,
    "averageScore": 82,
    "accuracy": 0.78
  },
  "strengths": ["函数定义", "参数传递"],
  "weaknesses": ["递归"],
  "recommendations": [
    "重点复习：递归",
    "增加学习频率"
  ],
  "nextSteps": [
    "复习并练习：递归",
    "学习下一个主题"
  ]
}
```

## 🎓 教育理论基础

本系统基于以下教育理论设计：

1. **建构主义学习理论** - 学生主动建构知识
2. **最近发展区理论** - 在适当挑战中成长
3. **掌握学习理论** - 确保每个概念都掌握
4. **多元智能理论** - 适配不同学习风格
5. **形成性评价** - 持续反馈和改进

## 🚧 未来规划

- [ ] 集成真实 AI API（OpenAI、Claude 等）
- [ ] 实现情感计算（检测学生情绪）
- [ ] 添加语音交互功能
- [ ] 支持更多学科
- [ ] 移动端适配
- [ ] 协作学习功能
- [ ] 游戏化学习元素
- [ ] 家长端应用

## 📝 开发指南

### 技术栈

- TypeScript
- Node.js
- 未来计划：React（前端）、PostgreSQL（数据库）

### 代码规范

- 使用 ESLint + Prettier
- 遵循 TypeScript 严格模式
- 编写单元测试

### 贡献指南

1. Fork 项目
2. 创建特性分支
3. 提交变更
4. 推送到分支
5. 创建 Pull Request

## 📄 许可证

MIT License

## 👥 团队

QY Education Technology

---

**开始使用智能教学助手，让每个学生的学习之旅更加高效和愉快！** 🎉
