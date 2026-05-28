"""
LLM 服务封装
对应 TypeScript 版本的 llm-service.ts
提供统一的 LLM 调用接口
"""
from typing import Dict, Any, Optional, List
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from src.config import settings
import logging

logger = logging.getLogger(__name__)


class LLMService:
    """LLM 服务封装"""
    
    def __init__(self):
        self.llm = None
        self.initialized = False
    
    def initialize(self):
        """初始化 LLM 服务"""
        try:
            self.llm = ChatOpenAI(
                model=settings.llm_model,
                openai_api_key=settings.dashscope_api_key,
                openai_api_base=settings.openai_api_base,
                temperature=0.7,
                max_tokens=2000,
                streaming=False
            )
            self.initialized = True
            logger.info(f"✅ LLM 服务已初始化: {settings.llm_model}")
        except Exception as e:
            logger.error(f"❌ LLM 服务初始化失败: {e}")
            raise
    
    def get_llm(self, temperature: float = 0.7, max_tokens: int = 2000, 
                streaming: bool = False) -> ChatOpenAI:
        """获取 LLM 实例"""
        if not self.initialized:
            self.initialize()
        
        # 如果参数不同，创建新实例
        if temperature != 0.7 or max_tokens != 2000 or streaming:
            return ChatOpenAI(
                model=settings.llm_model,
                openai_api_key=settings.dashscope_api_key,
                openai_api_base=settings.openai_api_base,
                temperature=temperature,
                max_tokens=max_tokens,
                streaming=streaming
            )
        
        return self.llm
    
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """
        聊天接口
        
        Args:
            messages: 消息列表，格式 [{"role": "user", "content": "..."}]
            **kwargs: 额外参数 (temperature, max_tokens等)
        
        Returns:
            LLM 回复内容
        """
        llm = self.get_llm(
            temperature=kwargs.get("temperature", 0.7),
            max_tokens=kwargs.get("max_tokens", 2000),
            streaming=kwargs.get("streaming", False)
        )
        
        # 转换消息格式
        langchain_messages = []
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            
            if role == "system":
                langchain_messages.append(SystemMessage(content=content))
            else:
                langchain_messages.append(HumanMessage(content=content))
        
        # 调用 LLM
        response = llm.invoke(langchain_messages)
        return response.content
    
    def complete(self, prompt: str, **kwargs) -> str:
        """
        补全接口（单轮对话）
        
        Args:
            prompt: 提示词
            **kwargs: 额外参数
        
        Returns:
            LLM 回复
        """
        return self.chat([{"role": "user", "content": prompt}], **kwargs)
    
    def chat_with_system(self, system_prompt: str, user_message: str, **kwargs) -> str:
        """
        带系统提示的聊天
        
        Args:
            system_prompt: 系统提示
            user_message: 用户消息
            **kwargs: 额外参数
        
        Returns:
            LLM 回复
        """
        return self.chat([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ], **kwargs)
    
    def generate_json(self, prompt: str, schema: Dict = None, **kwargs) -> Dict[str, Any]:
        """
        生成 JSON 格式响应
        
        Args:
            prompt: 提示词
            schema: JSON Schema（可选）
            **kwargs: 额外参数
        
        Returns:
            解析后的 JSON 对象
        """
        # 添加 JSON 格式要求
        format_instruction = "\n\n请以 JSON 格式返回，不要包含其他内容。"
        if schema:
            format_instruction += f"\nJSON 格式：{schema}"
        
        full_prompt = prompt + format_instruction
        
        response = self.complete(full_prompt, **kwargs)
        
        # 尝试解析 JSON
        import json
        import re
        
        try:
            # 提取 JSON 部分
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                response = response.split("```")[1].split("```")[0].strip()
            
            return json.loads(response)
        except Exception as e:
            logger.warning(f"JSON 解析失败: {e}")
            return {"error": "JSON 解析失败", "raw_response": response}
    
    def batch_complete(self, prompts: List[str], **kwargs) -> List[str]:
        """
        批量补全
        
        Args:
            prompts: 提示词列表
            **kwargs: 额外参数
        
        Returns:
            回复列表
        """
        results = []
        for prompt in prompts:
            try:
                result = self.complete(prompt, **kwargs)
                results.append(result)
            except Exception as e:
                logger.error(f"批量补全失败: {e}")
                results.append("")
        
        return results


# 全局单例
llm_service = LLMService()
