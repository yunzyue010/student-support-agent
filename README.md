# QY Student Agent — 智能教学助手系统

基于 **LangGraph + FastAPI + Vue 3** 构建的 AI 驱动智能教学助手，通过多 Agent 协作为学生提供个性化学习体验，支持概念讲解、练习生成、自测评估、学习路径规划等功能。

## 项目结构

```
student-support-agent/
├── qy-student-agent-python/   # 后端：FastAPI + LangGraph
└── qy-student-agent-front/    # 前端：Vue 3 + Vite
```

## 技术栈

| 层次 | 技术 |
|------|------|
| 前端 | Vue 3 · TypeScript · Vite · Ant Design Vue · ECharts · D3.js |
| 后端 | Python · FastAPI · LangGraph · LangChain |
| LLM  | 通义千问（DashScope API，兼容 OpenAI 接口） |
| 数据库 | MySQL 8.0+ |

## 核心功能

- **智能对话教学** — 基于 LangGraph 工作流，支持概念讲解、练习、测试、复习四种模式
- **学习流程管理** — 学→练→测 三阶段闭环，记录每个阶段进度
- **知识图谱** — 追踪每个学生的概念掌握度，自动识别薄弱环节
- **SSE 流式输出** — 教学回复实时打字机效果
- **学习数据看板** — 学习热力图、掌握度分布、历史统计

## 快速开始

### 环境要求

- Python 3.10+
- Node.js 18+
- MySQL 8.0+

### 1. 数据库初始化

```bash
# 创建数据库
mysql -u root -p -e "CREATE DATABASE qy_student_agent CHARACTER SET utf8mb4;"

# 执行初始化脚本
mysql -u root -p qy_student_agent < qy-student-agent-python/src/database/migrations/001_initial_schema.sql
```

### 2. 启动后端

```bash
cd qy-student-agent-python

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env，填写数据库密码和 DashScope API Key

# 启动服务（端口 3000）
python -m src.main
```

`.env` 关键配置项：

```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DB=qy_student_agent

DASHSCOPE_API_KEY=your_api_key   # 通义千问 API Key
LLM_MODEL=qwen-turbo
```

> 获取 DashScope API Key：[https://dashscope.aliyun.com](https://dashscope.aliyun.com)

### 3. 启动前端

```bash
cd qy-student-agent-front

# 安装依赖
npm install

# 启动开发服务器（端口 5173，自动代理 /api 到后端 3000）
npm run dev
```

浏览器访问：[http://localhost:5173](http://localhost:5173)

## API 文档

后端启动后，访问自动生成的交互式文档：

- Swagger UI：[http://localhost:3000/docs](http://localhost:3000/docs)
- ReDoc：[http://localhost:3000/redoc](http://localhost:3000/redoc)
- 健康检查：[http://localhost:3000/health](http://localhost:3000/health)

## 项目目录说明

### 后端 `qy-student-agent-python/`

```
src/
├── api/            # FastAPI 路由（students、teaching、learning_flows 等）
├── database/
│   ├── migrations/ # SQL 初始化脚本
│   ├── models.py   # SQLAlchemy 数据模型
│   └── repositories/ # 数据访问层
├── graphs/
│   └── teaching_graph.py  # LangGraph 教学工作流
├── services/
│   └── llm_service.py     # LLM 服务封装
├── tools/          # 工具模块（记忆管理、安全检查、权限等）
├── models/         # Pydantic 请求/响应模型
└── main.py         # 应用入口
```

### 前端 `qy-student-agent-front/`

```
src/
├── api/            # API 请求封装
├── views/          # 页面组件（对话、仪表盘、学习模式等）
├── components/     # 通用组件（热力图、思维导图、记忆面板等）
├── stores/         # Pinia 状态管理
└── router/         # 路由配置
```

## 开发说明

### 前端构建

```bash
cd qy-student-agent-front
npm run build    # 构建生产包，输出到 dist/
npm run preview  # 预览生产构建
```

### 后端生产部署

```bash
# 关闭 debug 模式
DEBUG=false python -m src.main

# 或使用 uvicorn 直接启动
uvicorn src.main:app --host 0.0.0.0 --port 3000 --workers 4
```

## 许可证

MIT License
