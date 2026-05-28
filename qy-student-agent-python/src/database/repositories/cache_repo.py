"""
缓存数据仓库
对应 TypeScript 版本的 content_cache 相关操作
"""
from sqlalchemy.orm import Session
from src.database.models import ContentCache
from typing import Optional, Any
import json
from datetime import datetime, timedelta


class CacheRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_cached_content(self, cache_key: str) -> Optional[Any]:
        """获取缓存内容"""
        cache = self.db.query(ContentCache).filter(
            ContentCache.cache_key == cache_key
        ).first()
        
        if cache:
            # 增加命中计数
            cache.hit_count += 1
            cache.updated_at = datetime.utcnow()
            self.db.commit()
            
            # 解析内容
            try:
                return json.loads(cache.content)
            except:
                return None
        
        return None

    def set_cached_content(self, cache_key: str, content_type: str, topic: str, 
                          params: dict, content: Any):
        """存储内容到缓存"""
        # 查找是否已存在
        cache = self.db.query(ContentCache).filter(
            ContentCache.cache_key == cache_key
        ).first()
        
        if cache:
            # 更新现有缓存
            cache.content = json.dumps(content, ensure_ascii=False)
            cache.hit_count += 1
            cache.updated_at = datetime.utcnow()
        else:
            # 创建新缓存
            cache = ContentCache(
                cache_key=cache_key,
                content_type=content_type,
                topic=topic,
                params=json.dumps(params, ensure_ascii=False),
                content=json.dumps(content, ensure_ascii=False),
                hit_count=1
            )
            self.db.add(cache)
        
        self.db.commit()

    def generate_cache_key(self, type: str, topic: str, params: dict = None) -> str:
        """生成缓存键"""
        params_str = json.dumps(params or {}, ensure_ascii=False)
        return f"{type}:{topic}:{params_str}"

    def clean_expired_cache(self, days: int = 7) -> int:
        """清理过期缓存（默认保留7天内的）"""
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        deleted = self.db.query(ContentCache).filter(
            ContentCache.updated_at < cutoff_date
        ).delete()
        
        self.db.commit()
        return deleted

    def get_cache_stats(self) -> dict:
        """获取缓存统计信息"""
        total = self.db.query(ContentCache).count()
        total_hits = self.db.query(
            self.db.query(ContentCache).with_entities(
                self.db.func.sum(ContentCache.hit_count)
            ).as_scalar()
        ).scalar() or 0
        
        # 按类型统计
        type_stats = self.db.query(
            ContentCache.content_type,
            self.db.func.count(ContentCache.id).label('count'),
            self.db.func.sum(ContentCache.hit_count).label('hits')
        ).group_by(ContentCache.content_type).all()
        
        return {
            "total": total,
            "totalHits": total_hits,
            "byType": [
                {
                    "type": stat.content_type,
                    "count": stat.count,
                    "hits": stat.hits or 0
                }
                for stat in type_stats
            ]
        }
