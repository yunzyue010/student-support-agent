"""
学习总结生成器
对应 TypeScript 版本的 learning-summary-generator.ts
"""
from typing import Dict, Any, List
from datetime import datetime
from langchain_openai import ChatOpenAI
from src.config import settings


class LearningSummaryGenerator:
    """学习总结生成器"""
    
    def __init__(self):
        self.llm = None
    
    def _get_llm(self):
        """获取 LLM 实例"""
        if not self.llm:
            self.llm = ChatOpenAI(
                model=settings.llm_model,
                openai_api_key=settings.dashscope_api_key,
                openai_api_base=settings.openai_api_base,
                temperature=0.7,
                max_tokens=2000
            )
        return self.llm
    
    def generate_summary(self, student_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        生成学习总结
        
        Args:
            student_data: 学生学习数据，包含：
                - studentId: 学生ID
                - name: 学生姓名
                - level: 学生级别
                - period: 统计周期
                - statistics: 统计数据
                - conceptAnalysis: 概念分析
                - recentActivity: 近期活动
                - achievements: 成就
        
        Returns:
            学习总结报告
        """
        llm = self._get_llm()
        
        # 构建提示词
        prompt = self._build_summary_prompt(student_data)
        
        # 调用 LLM 生成总结
        response = llm.invoke(prompt)
        summary_text = response.content
        
        # 解析总结内容
        return {
            "studentId": student_data.get("studentId"),
            "studentName": student_data.get("studentName"),
            "period": student_data.get("period", "week"),
            "generatedAt": datetime.utcnow().isoformat(),
            "summary": summary_text,
            "highlights": self._extract_highlights(student_data),
            "recommendations": self._generate_recommendations(student_data)
        }
    
    def _build_summary_prompt(self, data: Dict[str, Any]) -> str:
        """构建总结提示词"""
        stats = data.get("statistics", {})
        concepts = data.get("conceptAnalysis", {})
        achievements = data.get("achievements", {})
        
        prompt = f"""
请为以下学生生成学习总结报告：

学生信息：
- 学生ID: {data.get('studentId')}
- 姓名: {data.get('studentName')}
- 级别: {data.get('level')}
- 统计周期: {data.get('period', 'week')}

学习统计：
- 总学习时间: {stats.get('totalStudyTime', 0)} 分钟
- 总会话数: {stats.get('totalSessions', 0)}
- 总概念数: {stats.get('totalConcepts', 0)}
- 已掌握概念: {stats.get('masteredConcepts', 0)}
- 薄弱概念: {stats.get('weakConcepts', 0)}
- 平均掌握度: {stats.get('averageMastery', 0)}%

成就：
- 连续学习天数: {achievements.get('streakDays', 0)}
- 总学习小时: {achievements.get('totalHours', 0)}
- 测试通过率: {achievements.get('testPassRate', 0)}%

要求：
1. 用鼓励性语言总结学习进展
2. 指出亮点和进步
3. 提出改进建议
4. 控制在500字以内
5. 结构清晰，分段落

请按以下格式输出：
【学习总结】
（总体评价）

【亮点】
（具体进步和成就）

【建议】
（改进方向和下一步计划）
"""
        return prompt
    
    def _extract_highlights(self, data: Dict[str, Any]) -> List[str]:
        """提取学习亮点"""
        highlights = []
        achievements = data.get("achievements", {})
        stats = data.get("statistics", {})
        
        if achievements.get("streakDays", 0) >= 7:
            highlights.append(f"连续学习{achievements['streakDays']}天，建立了良好的学习习惯！")
        
        if achievements.get("testPassRate", 0) >= 80:
            highlights.append(f"测试通过率达到{achievements['testPassRate']}%，表现优秀！")
        
        if achievements.get("masteredConcepts", 0) >= 5:
            highlights.append(f"已掌握{achievements['masteredConcepts']}个概念，知识基础扎实！")
        
        if stats.get("totalStudyTime", 0) >= 300:
            highlights.append(f"累计学习{stats['totalStudyTime']}分钟，学习态度认真！")
        
        return highlights
    
    def _generate_recommendations(self, data: Dict[str, Any]) -> List[str]:
        """生成学习建议"""
        recommendations = []
        concepts = data.get("conceptAnalysis", {})
        stats = data.get("statistics", {})
        
        # 基于薄弱概念的建议
        weak_concepts = concepts.get("weak", [])
        if weak_concepts:
            concept_names = [c.get("name") for c in weak_concepts[:3]]
            recommendations.append(f"重点复习薄弱概念：{', '.join(concept_names)}")
        
        # 基于学习时间的建议
        total_time = stats.get("totalStudyTime", 0)
        if total_time < 60:
            recommendations.append("建议增加学习时间，每天至少30分钟")
        elif total_time > 300:
            recommendations.append("学习时间充足，注意适当休息")
        
        # 基于掌握度的建议
        avg_mastery = stats.get("averageMastery", 0)
        if avg_mastery < 60:
            recommendations.append("建议放慢进度，巩固基础知识")
        elif avg_mastery >= 80:
            recommendations.append("基础扎实，可以尝试进阶学习")
        
        # 通用建议
        recommendations.append("保持连续学习，建立学习习惯")
        recommendations.append("多做练习，巩固所学知识")
        
        return recommendations[:5]  # 最多返回5条建议


# 全局实例
summary_generator = LearningSummaryGenerator()
