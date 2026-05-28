"""
FastAPI 主应用入口
对应 TypeScript 版本的 server.ts
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.api import students, teaching, learning_flows, stats, sessions, tools
from src.database.connection import init_db
from src.config import settings
from src.services.llm_service import llm_service
from datetime import datetime, timezone
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理（替代已弃用的 on_event）"""
    # 启动
    logger.info("\n" + "="*60)
    logger.info("🎓 智能教学助手服务器(Python版)已启动")
    logger.info(f"📍 服务地址: http://{settings.host}:{settings.port}")
    logger.info(f"📊 健康检查: http://{settings.host}:{settings.port}/health")
    logger.info("📝 API文档:")
    logger.info(f"   Swagger UI: http://{settings.host}:{settings.port}/docs")
    logger.info(f"   ReDoc: http://{settings.host}:{settings.port}/redoc")
    logger.info("="*60 + "\n")

    try:
        init_db()
    except Exception as e:
        logger.warning(f"⚠️  数据库初始化失败(可手动执行迁移): {e}")

    try:
        llm_service.initialize()
    except Exception as e:
        logger.warning(f"⚠️  LLM 服务初始化失败: {e}")

    yield

    # 关闭
    logger.info("\n👋 正在关闭服务器...")


# 创建 FastAPI 应用
app = FastAPI(
    title="QY Student Agent - Python版",
    description="基于 FastAPI + LangGraph 的智能教学助手系统",
    version="2.0.0",
    lifespan=lifespan
)

# CORS 配置(保持与前端 Vue 对接)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境需限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(students.router, prefix="/api", tags=["students"])
app.include_router(teaching.router, prefix="/api", tags=["teaching"])
app.include_router(learning_flows.router, prefix="/api", tags=["learning-flows"])
app.include_router(stats.router, prefix="/api", tags=["stats-reports"])
app.include_router(sessions.router, prefix="/api", tags=["sessions"])
app.include_router(tools.router, prefix="/api", tags=["tools"])


# 健康检查
@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "version": "2.0.0"
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "src.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
