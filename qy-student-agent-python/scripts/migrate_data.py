"""
SQLite 到 MySQL 数据迁移脚本
将 TypeScript 版本的 SQLite 数据迁移到 Python 版本的 MySQL
"""
import sqlite3
import pymysql
import json
import os
from datetime import datetime
from src.config import settings


def migrate_sqlite_to_mysql():
    """执行数据迁移"""
    print("🔄 开始从 SQLite 迁移数据到 MySQL...")
    
    # SQLite 数据库路径
    sqlite_path = os.path.join(os.path.dirname(__file__), "..", "..", "qy-student-agent", "data", "tutor.db")
    
    if not os.path.exists(sqlite_path):
        print(f"❌ SQLite 数据库不存在: {sqlite_path}")
        return
    
    # 连接 SQLite
    sqlite_conn = sqlite3.connect(sqlite_path)
    sqlite_conn.row_factory = sqlite3.Row
    sqlite_cursor = sqlite_conn.cursor()
    
    # 连接 MySQL
    mysql_conn = pymysql.connect(
        host=settings.mysql_host,
        port=settings.mysql_port,
        user=settings.mysql_user,
        password=settings.mysql_password,
        database=settings.mysql_db,
        charset='utf8mb4'
    )
    mysql_cursor = mysql_conn.cursor()
    
    try:
        # 1. 迁移 students 表
        print("\n📦 迁移 students 表...")
        sqlite_cursor.execute("SELECT * FROM students")
        students = sqlite_cursor.fetchall()
        
        for student in students:
            mysql_cursor.execute("""
                INSERT INTO students (
                    student_id, name, level, learning_style, attention_span,
                    preferred_difficulty, total_sessions, total_learning_minutes,
                    average_score, streak_days, last_active_date, created_at, updated_at
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    name=VALUES(name),
                    level=VALUES(level),
                    total_sessions=VALUES(total_sessions),
                    total_learning_minutes=VALUES(total_learning_minutes),
                    average_score=VALUES(average_score),
                    updated_at=VALUES(updated_at)
            """, (
                student['student_id'],
                student['name'],
                student['level'],
                student['learning_style'],
                student['attention_span'],
                student['preferred_difficulty'],
                student['total_sessions'],
                student['total_learning_minutes'],
                student['average_score'],
                student['streak_days'],
                student['last_active_date'],
                student['created_at'],
                student['updated_at']
            ))
        
        print(f"✅ 迁移了 {len(students)} 个学生")
        
        # 2. 迁移 concepts 表
        print("\n📦 迁移 concepts 表...")
        sqlite_cursor.execute("SELECT * FROM concepts")
        concepts = sqlite_cursor.fetchall()
        
        concept_count = 0
        for concept in concepts:
            try:
                mysql_cursor.execute("""
                    INSERT INTO concepts (
                        student_id, concept_name, subject, mastery_level,
                        last_reviewed, next_review, common_mistakes, related_concepts,
                        times_practiced, times_correct, created_at, updated_at
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    concept['student_id'],
                    concept['concept_name'],
                    concept.get('subject', 'general'),
                    concept['mastery_level'],
                    concept['last_reviewed'],
                    concept.get('next_review'),
                    concept['common_mistakes'],
                    concept['related_concepts'],
                    concept['times_practiced'],
                    concept['times_correct'],
                    concept['created_at'],
                    concept['updated_at']
                ))
                concept_count += 1
            except Exception as e:
                print(f"⚠️  跳过概念 {concept['concept_name']}: {e}")
        
        print(f"✅ 迁移了 {concept_count} 个概念")
        
        # 3. 迁移 learning_history 表
        print("\n📦 迁移 learning_history 表...")
        sqlite_cursor.execute("SELECT * FROM learning_history")
        history = sqlite_cursor.fetchall()
        
        for record in history:
            mysql_cursor.execute("""
                INSERT INTO learning_history (
                    student_id, topic, subject, duration, phase, success,
                    score, concepts_mastered, concepts_need_review,
                    problems_attempted, problems_correct, notes, emotion_state, session_date
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                record['student_id'],
                record['topic'],
                record.get('subject', 'general'),
                record['duration'],
                record.get('phase'),
                record['success'],
                record.get('score'),
                record['concepts_mastered'],
                record['concepts_need_review'],
                record['problems_attempted'],
                record['problems_correct'],
                record.get('notes'),
                record.get('emotion_state'),
                record['session_date']
            ))
        
        print(f"✅ 迁移了 {len(history)} 条学习记录")
        
        # 4. 迁移 learning_flows 表(如果存在)
        try:
            sqlite_cursor.execute("SELECT * FROM learning_flows")
            flows = sqlite_cursor.fetchall()
            
            for flow in flows:
                mysql_cursor.execute("""
                    INSERT INTO learning_flows (
                        flow_id, student_id, topic, subject, current_phase,
                        learn_progress, learn_completed, practice_progress,
                        practice_completed, test_progress, test_completed,
                        started_at, last_accessed_at, completed_at
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    flow['flow_id'],
                    flow['student_id'],
                    flow['topic'],
                    flow.get('subject', 'general'),
                    flow['current_phase'],
                    flow.get('learn_progress', 0),
                    flow.get('learn_completed', 0),
                    flow.get('practice_progress', 0),
                    flow.get('practice_completed', 0),
                    flow.get('test_progress', 0),
                    flow.get('test_completed', 0),
                    flow.get('started_at'),
                    flow.get('last_accessed_at'),
                    flow.get('completed_at')
                ))
            
            print(f"✅ 迁移了 {len(flows)} 个学习流程")
        except Exception as e:
            print(f"⚠️  learning_flows 表不存在或迁移失败: {e}")
        
        # 提交所有更改
        mysql_conn.commit()
        
        print("\n" + "="*60)
        print("✅ 数据迁移完成!")
        print("="*60)
        
    except Exception as e:
        mysql_conn.rollback()
        print(f"\n❌ 数据迁移失败: {e}")
        raise
    finally:
        sqlite_conn.close()
        mysql_conn.close()


if __name__ == "__main__":
    migrate_sqlite_to_mysql()
