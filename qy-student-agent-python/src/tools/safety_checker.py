"""
安全检查器
对应 TypeScript 版本的 safety-checker.ts
"""
from typing import Dict, Any
import re


class SafetyChecker:
    """内容安全检查器"""
    
    # 敏感词列表（示例，实际应该更完整）
    SENSITIVE_PATTERNS = [
        r'暴力', r'色情', r'赌博', r'毒品',
        r'作弊', r'作弊器', r'答案泄露',
        r'辱骂', r'脏话', r'歧视'
    ]
    
    # 不当行为模式
    INAPPROPRIATE_PATTERNS = [
        r'帮我写作业', r'帮我考试', r'替考',
        r'抄袭', r'复制答案'
    ]
    
    @classmethod
    def check_content(cls, content: str) -> Dict[str, Any]:
        """检查内容是否安全"""
        issues = []
        is_safe = True
        
        # 检查敏感词
        for pattern in cls.SENSITIVE_PATTERNS:
            if re.search(pattern, content, re.IGNORECASE):
                is_safe = False
                issues.append(f"包含敏感内容: {pattern}")
        
        # 检查不当行为
        for pattern in cls.INAPPROPRIATE_PATTERNS:
            if re.search(pattern, content, re.IGNORECASE):
                is_safe = False
                issues.append(f"检测到不当行为: {pattern}")
        
        # 检查长度限制（防止过长输入）
        if len(content) > 5000:
            is_safe = False
            issues.append("输入内容过长")
        
        # 检查重复字符（防止恶意输入）
        if re.search(r'(.)\1{20,}', content):
            is_safe = False
            issues.append("检测到异常重复字符")
        
        return {
            "approved": is_safe,
            "issues": issues,
            "reason": "; ".join(issues) if issues else None
        }
    
    @classmethod
    def check_student_request(cls, request: str) -> Dict[str, Any]:
        """检查学生请求"""
        return cls.check_content(request)
    
    @classmethod
    def check_teacher_response(cls, response: str) -> Dict[str, Any]:
        """检查教师回复"""
        return cls.check_content(response)
    
    @classmethod
    def sanitize_content(cls, content: str) -> str:
        """清理内容（移除潜在有害部分）"""
        # 移除可能的 HTML 标签
        content = re.sub(r'<[^>]+>', '', content)
        
        # 移除特殊字符（保留中文、英文、数字、常用标点）
        # 这个比较严格，根据需要调整
        # content = re.sub(r'[^\w\s\u4e00-\u9fa5，。！？；：""''（）【】《》、\n\r]', '', content)
        
        return content.strip()
