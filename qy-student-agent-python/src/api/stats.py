"""
统计和报告 API
对应 TypeScript 版本的 stats 和 reports 路由
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from src.database.connection import get_db
from src.database.repositories.stats_repo import StatsRepository
from typing import Optional

router = APIRouter()


@router.get("/stats")
async def get_stats(
    student_id: Optional[str] = Query(None, alias="studentId"),
    period: Optional[str] = Query("week", regex="^(week|month|all)$"),
    db: Session = Depends(get_db)
):
    """获取统计数据"""
    try:
        repo = StatsRepository(db)
        stats = repo.get_student_stats(student_id, period)
        
        if not stats:
            raise HTTPException(status_code=404, detail="学生不存在")
        
        return {
            "success": True,
            "data": stats
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/reports/{student_id}")
async def generate_report(
    student_id: str,
    period: Optional[str] = Query("week", regex="^(week|month|all)$"),
    db: Session = Depends(get_db)
):
    """生成学习报告"""
    try:
        repo = StatsRepository(db)
        report = repo.generate_learning_report(student_id, period)
        
        if not report:
            raise HTTPException(status_code=404, detail=f"学生 {student_id} 不存在")
        
        return {
            "success": True,
            "data": report
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
