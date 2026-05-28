"""
数据库迁移脚本
使用方法: python -m src.database.migrate
"""
import pymysql
import os
from src.config import settings


def run_migration():
    """执行数据库迁移"""
    print("🔄 开始数据库迁移...")
    
    # 读取 SQL 文件
    sql_file = os.path.join(os.path.dirname(__file__), "001_initial_schema.sql")
    with open(sql_file, 'r', encoding='utf-8') as f:
        sql_content = f.read()
    
    # 连接 MySQL
    try:
        connection = pymysql.connect(
            host=settings.mysql_host,
            port=settings.mysql_port,
            user=settings.mysql_user,
            password=settings.mysql_password,
            database=settings.mysql_db,
            charset='utf8mb4'
        )
        
        cursor = connection.cursor()
        
        # 分割并执行 SQL 语句
        statements = sql_content.split(';')
        for statement in statements:
            statement = statement.strip()
            if statement:
                try:
                    cursor.execute(statement)
                except Exception as e:
                    # 忽略已存在的表错误
                    if "already exists" not in str(e).lower():
                        print(f"⚠️  执行失败: {e}")
        
        connection.commit()
        print("✅ 数据库迁移完成!")
        
    except Exception as e:
        print(f"❌ 数据库迁移失败: {e}")
        raise
    finally:
        if 'connection' in locals():
            connection.close()


if __name__ == "__main__":
    run_migration()
