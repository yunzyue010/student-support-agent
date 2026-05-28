"""
学生管理 API
对应 TypeScript 版本的 server.ts 中的学生相关路由
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.database.connection import get_db
from src.database.repositories.student_repo import StudentRepository
from src.models.student import RegisterStudentRequest, KnowledgeGraphResponse

router = APIRouter()


@router.post("/students/register")
async def register_student(req: RegisterStudentRequest, db: Session = Depends(get_db)):
    """注册学生"""
    try:
        repo = StudentRepository(db)
        
        # 检查学生是否已存在
        existing = repo.get_by_id(req.studentId)
        if existing:
            raise HTTPException(status_code=400, detail="学生已存在")
        
        # 创建学生
        student = repo.create(req.studentId, req.name, req.level, req.learningStyle)
        
        return {
            "success": True,
            "data": {
                "studentId": student.student_id,
                "name": student.name,
                "level": student.level,
                "learningStyle": student.learning_style
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/students")
async def list_students(db: Session = Depends(get_db)):
    """获取学生列表"""
    try:
        repo = StudentRepository(db)
        students = repo.list_all()
        
        return {
            "success": True,
            "data": [
                {
                    "student_id": s.student_id,
                    "name": s.name,
                    "level": s.level,
                    "total_sessions": s.total_sessions,
                    "total_learning_minutes": s.total_learning_minutes,
                    "average_score": s.average_score,
                    "created_at": s.created_at.isoformat() if s.created_at else None,
                    "updated_at": s.updated_at.isoformat() if s.updated_at else None
                }
                for s in students
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/students/{student_id}")
async def get_student(student_id: str, db: Session = Depends(get_db)):
    """获取学生知识图谱"""
    try:
        repo = StudentRepository(db)
        graph = repo.get_with_knowledge_graph(student_id)
        
        if not graph:
            raise HTTPException(status_code=404, detail=f"学生 {student_id} 不存在")
        
        return {
            "success": True,
            "data": graph
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
