"""
内存管理模块
对应 TypeScript 版本的 memory-manager.ts 和 unified-memory-manager.ts
"""
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import json


class ShortTermMemory:
    """短期记忆 - 会话级别"""
    
    def __init__(self, max_messages: int = 50):
        self.max_messages = max_messages
        self.messages: List[Dict[str, Any]] = []
        self.session_context: Dict[str, Any] = {}
    
    def add_message(self, role: str, content: str, metadata: Optional[Dict] = None):
        """添加消息到短期记忆"""
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat(),
            "metadata": metadata or {}
        }
        self.messages.append(message)
        
        # 限制消息数量
        if len(self.messages) > self.max_messages:
            self.messages = self.messages[-self.max_messages:]
    
    def get_recent_messages(self, count: int = 10) -> List[Dict[str, Any]]:
        """获取最近的消息"""
        return self.messages[-count:]
    
    def get_context(self, key: str) -> Any:
        """获取会话上下文"""
        return self.session_context.get(key)
    
    def set_context(self, key: str, value: Any):
        """设置会话上下文"""
        self.session_context[key] = value
    
    def clear(self):
        """清空短期记忆"""
        self.messages = []
        self.session_context = {}


class LongTermMemory:
    """长期记忆 - 持久化到数据库"""
    
    def __init__(self):
        self.student_profiles: Dict[str, Dict[str, Any]] = {}
        self.learning_patterns: Dict[str, List[Dict[str, Any]]] = {}
    
    def update_student_profile(self, student_id: str, updates: Dict[str, Any]):
        """更新学生档案"""
        if student_id not in self.student_profiles:
            self.student_profiles[student_id] = {
                "studentId": student_id,
                "updatedAt": datetime.utcnow().isoformat(),
                "preferences": {},
                "learningStyle": "visual",
                "strengths": [],
                "weaknesses": [],
                "goals": []
            }
        
        # 合并更新
        self.student_profiles[student_id].update(updates)
        self.student_profiles[student_id]["updatedAt"] = datetime.utcnow().isoformat()
    
    def get_student_profile(self, student_id: str) -> Optional[Dict[str, Any]]:
        """获取学生档案"""
        return self.student_profiles.get(student_id)
    
    def record_learning_pattern(self, student_id: str, pattern: Dict[str, Any]):
        """记录学习模式"""
        if student_id not in self.learning_patterns:
            self.learning_patterns[student_id] = []
        
        pattern["timestamp"] = datetime.utcnow().isoformat()
        self.learning_patterns[student_id].append(pattern)
        
        # 只保留最近100条记录
        if len(self.learning_patterns[student_id]) > 100:
            self.learning_patterns[student_id] = self.learning_patterns[student_id][-100:]
    
    def get_learning_patterns(self, student_id: str, days: int = 30) -> List[Dict[str, Any]]:
        """获取学习模式（指定天数内）"""
        if student_id not in self.learning_patterns:
            return []
        
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        cutoff_iso = cutoff_date.isoformat()
        
        return [
            p for p in self.learning_patterns[student_id]
            if p.get("timestamp", "") >= cutoff_iso
        ]
    
    def get_student_insights(self, student_id: str) -> Dict[str, Any]:
        """获取学生洞察（基于学习模式分析）"""
        patterns = self.learning_patterns.get(student_id, [])
        
        if not patterns:
            return {
                "hasData": False,
                "suggestions": ["开始学习以获取个性化建议"]
            }
        
        # 分析薄弱环节
        weak_topics = []
        strong_topics = []
        for pattern in patterns:
            if pattern.get("score", 100) < 60:
                weak_topics.append(pattern.get("topic", ""))
            elif pattern.get("score", 0) >= 80:
                strong_topics.append(pattern.get("topic", ""))
        
        # 生成建议
        suggestions = []
        if weak_topics:
            suggestions.append(f"需要加强练习：{', '.join(set(weak_topics[:3]))}")
        if strong_topics:
            suggestions.append(f"可以进阶学习：{', '.join(set(strong_topics[:2]))}")
        
        # 最佳学习时间分析
        learning_times = [p.get("timeOfDay", "") for p in patterns if p.get("timeOfDay")]
        best_time = max(set(learning_times), key=learning_times.count) if learning_times else "未确定"
        
        return {
            "hasData": True,
            "totalSessions": len(patterns),
            "weakTopics": list(set(weak_topics)),
            "strongTopics": list(set(strong_topics)),
            "bestLearningTime": best_time,
            "suggestions": suggestions
        }


class UnifiedMemoryManager:
    """统一内存管理器"""
    
    def __init__(self):
        self.short_term: Dict[str, ShortTermMemory] = {}
        self.long_term = LongTermMemory()
    
    def get_session_memory(self, session_id: str) -> ShortTermMemory:
        """获取会话的短期记忆"""
        if session_id not in self.short_term:
            self.short_term[session_id] = ShortTermMemory()
        return self.short_term[session_id]
    
    def add_to_session_memory(self, session_id: str, role: str, content: str, metadata: Optional[Dict] = None):
        """添加到会话记忆"""
        memory = self.get_session_memory(session_id)
        memory.add_message(role, content, metadata)
    
    def get_session_context(self, session_id: str, key: str) -> Any:
        """获取会话上下文"""
        memory = self.get_session_memory(session_id)
        return memory.get_context(key)
    
    def set_session_context(self, session_id: str, key: str, value: Any):
        """设置会话上下文"""
        memory = self.get_session_memory(session_id)
        memory.set_context(key, value)
    
    def update_student_profile(self, student_id: str, updates: Dict[str, Any]):
        """更新学生长期记忆"""
        self.long_term.update_student_profile(student_id, updates)
    
    def get_student_profile(self, student_id: str) -> Optional[Dict[str, Any]]:
        """获取学生长期记忆"""
        return self.long_term.get_student_profile(student_id)
    
    def record_learning(self, student_id: str, learning_data: Dict[str, Any]):
        """记录学习数据到长期记忆"""
        self.long_term.record_learning_pattern(student_id, learning_data)
    
    def get_student_insights(self, student_id: str) -> Dict[str, Any]:
        """获取学生洞察"""
        return self.long_term.get_student_insights(student_id)
    
    def get_full_context(self, session_id: str, student_id: str) -> Dict[str, Any]:
        """获取完整的上下文（短期+长期）"""
        session_memory = self.get_session_memory(session_id)
        
        return {
            "shortTerm": {
                "recentMessages": session_memory.get_recent_messages(10),
                "context": session_memory.session_context
            },
            "longTerm": {
                "profile": self.get_student_profile(student_id),
                "insights": self.get_student_insights(student_id)
            }
        }
    
    def cleanup_session(self, session_id: str):
        """清理会话记忆"""
        if session_id in self.short_term:
            del self.short_term[session_id]
