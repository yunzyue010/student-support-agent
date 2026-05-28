"""
权限管理器
对应 TypeScript 版本的 permission-manager.ts
管理工具权限、内容安全策略和知识范围限制
"""
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field


@dataclass
class ToolPermission:
    """工具权限"""
    tool_name: str
    allowed_for: List[str] = field(default_factory=lambda: ["elementary", "middle", "high", "college", "professional"])
    description: str = ""


@dataclass
class ContentSafetyPolicy:
    """内容安全策略"""
    max_response_length: int = 5000
    allow_external_links: bool = False
    allow_code_execution: bool = False
    forbidden_topics: List[str] = field(default_factory=lambda: ["暴力", "色情", "赌博", "毒品"])
    content_filters: List[str] = field(default_factory=list)


@dataclass 
class KnowledgeScope:
    """知识范围限制"""
    allowed_subjects: List[str] = field(default_factory=lambda: ["math", "physics", "chemistry", "biology", "general"])
    max_difficulty: int = 5
    grade_level: str = "all"


@dataclass
class PermissionConfig:
    """权限配置"""
    tool_permissions: List[ToolPermission] = field(default_factory=list)
    content_policy: Optional[ContentSafetyPolicy] = None
    knowledge_scope: Optional[KnowledgeScope] = None
    max_daily_learning_time: int = 120  # 分钟
    max_concurrent_sessions: int = 3


class PermissionManager:
    """权限管理器"""
    
    def __init__(self):
        # 初始化默认权限配置
        self.default_permissions = self._create_default_config()
        self.custom_permissions: Dict[str, PermissionConfig] = {}
    
    def _create_default_config(self) -> PermissionConfig:
        """创建默认权限配置"""
        return PermissionConfig(
            tool_permissions=self._create_default_tool_permissions(),
            content_policy=self._create_default_content_policy(),
            knowledge_scope=self._create_default_knowledge_scope()
        )
    
    def _create_default_tool_permissions(self) -> List[ToolPermission]:
        """创建默认工具权限"""
        return [
            ToolPermission("explain_concept", ["elementary", "middle", "high", "college", "professional"], "概念讲解"),
            ToolPermission("practice", ["elementary", "middle", "high", "college", "professional"], "练习题"),
            ToolPermission("flashcards", ["middle", "high", "college", "professional"], "抽认卡"),
            ToolPermission("mindmap", ["high", "college", "professional"], "思维导图"),
            ToolPermission("recommend", ["high", "college", "professional"], "学习路径推荐"),
        ]
    
    def _create_default_content_policy(self) -> ContentSafetyPolicy:
        """创建默认内容安全策略"""
        return ContentSafetyPolicy(
            max_response_length=5000,
            allow_external_links=False,
            allow_code_execution=False,
            forbidden_topics=["暴力", "色情", "赌博", "毒品", "作弊"]
        )
    
    def _create_default_knowledge_scope(self) -> KnowledgeScope:
        """创建默认知识范围"""
        return KnowledgeScope(
            allowed_subjects=["math", "physics", "chemistry", "biology", "general"],
            max_difficulty=5,
            grade_level="all"
        )
    
    def get_permission_config(self, student_id: Optional[str] = None) -> PermissionConfig:
        """获取权限配置"""
        if student_id and student_id in self.custom_permissions:
            return self.custom_permissions[student_id]
        return self.default_permissions
    
    def set_custom_permissions(self, student_id: str, config: Dict[str, Any]):
        """设置自定义权限配置"""
        base_config = self.get_permission_config(student_id)
        
        # 更新配置
        if "tool_permissions" in config:
            base_config.tool_permissions = config["tool_permissions"]
        if "content_policy" in config:
            base_config.content_policy = ContentSafetyPolicy(**config["content_policy"])
        if "knowledge_scope" in config:
            base_config.knowledge_scope = KnowledgeScope(**config["knowledge_scope"])
        if "max_daily_learning_time" in config:
            base_config.max_daily_learning_time = config["max_daily_learning_time"]
        if "max_concurrent_sessions" in config:
            base_config.max_concurrent_sessions = config["max_concurrent_sessions"]
        
        self.custom_permissions[student_id] = base_config
    
    def check_tool_permission(self, tool_name: str, student_level: str = "high", 
                             student_id: Optional[str] = None) -> Dict[str, Any]:
        """检查工具权限"""
        config = self.get_permission_config(student_id)
        
        # 查找工具权限配置
        permission = next(
            (p for p in config.tool_permissions if p.tool_name == tool_name),
            None
        )
        
        if not permission:
            return {"allowed": True}  # 未配置则默认允许
        
        if student_level not in permission.allowed_for:
            level_name = self._get_level_name(student_level)
            return {
                "allowed": False,
                "reason": f'工具 "{tool_name}" 不适合{level_name}学生'
            }
        
        return {"allowed": True}
    
    def filter_content(self, content: str, student_id: Optional[str] = None) -> Dict[str, Any]:
        """过滤内容"""
        config = self.get_permission_config(student_id)
        policy = config.content_policy
        
        if not policy:
            return {"filtered": False, "clean_content": content}
        
        violations = []
        clean_content = content
        
        # 检查长度
        if len(content) > policy.max_response_length:
            violations.append("内容超过最大长度")
            clean_content = content[:policy.max_response_length] + "..."
        
        # 检查禁止主题
        for topic in policy.forbidden_topics:
            if topic in content:
                violations.append(f"包含禁止主题: {topic}")
        
        # 检查外部链接
        if not policy.allow_external_links and ("http://" in content or "https://" in content):
            violations.append("不允许包含外部链接")
            # 移除链接
            import re
            clean_content = re.sub(r'https?://\S+', '[链接已移除]', clean_content)
        
        return {
            "filtered": len(violations) > 0,
            "clean_content": clean_content,
            "violations": violations
        }
    
    def check_knowledge_scope(self, subject: str, difficulty: int, 
                             student_id: Optional[str] = None) -> Dict[str, Any]:
        """检查知识范围"""
        config = self.get_permission_config(student_id)
        scope = config.knowledge_scope
        
        if not scope:
            return {"allowed": True}
        
        # 检查学科
        if subject not in scope.allowed_subjects and "all" not in scope.allowed_subjects:
            return {
                "allowed": False,
                "reason": f"学科 '{subject}' 不在允许范围内"
            }
        
        # 检查难度
        if difficulty > scope.max_difficulty:
            return {
                "allowed": False,
                "reason": f"难度 {difficulty} 超过最大允许难度 {scope.max_difficulty}"
            }
        
        return {"allowed": True}
    
    def _get_level_name(self, level: str) -> str:
        """获取学生级别名称"""
        level_names = {
            "elementary": "小学",
            "middle": "初中",
            "high": "高中",
            "college": "大学",
            "professional": "专业"
        }
        return level_names.get(level, level)


# 全局权限管理器实例
permission_manager = PermissionManager()
