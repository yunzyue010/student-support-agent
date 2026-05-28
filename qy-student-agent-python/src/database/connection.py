from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.config import settings

# 创建 MySQL 引擎
engine = create_engine(
    f"mysql+pymysql://{settings.mysql_user}:{settings.mysql_password}"
    f"@{settings.mysql_host}:{settings.mysql_port}/{settings.mysql_db}"
    f"?charset=utf8mb4",
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    echo=settings.debug
)

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """获取数据库会话(用于 FastAPI Depends)"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """初始化数据库(创建所有表)"""
    from src.database.models import Base
    Base.metadata.create_all(bind=engine)
    print("✅ 数据库已初始化")
