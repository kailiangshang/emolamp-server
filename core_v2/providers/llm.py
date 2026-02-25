"""
大语言模型模块 (LLM)
使用OpenAI API
"""

import os
from typing import List, Dict, Optional, AsyncGenerator

from ..utils.logger import get_logger


class LLMProvider:
    """大语言模型提供者"""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "gpt-3.5-turbo",
        base_url: Optional[str] = None,
        system_prompt: Optional[str] = None
    ):
        self.logger = get_logger()
        self.api_key = api_key or os.getenv("OPENAI_API_KEY", "")
        self.model = model
        self.base_url = base_url
        self.system_prompt = system_prompt or self._default_system_prompt()
        self.client = None
        self._initialized = False
    
    def _default_system_prompt(self) -> str:
        """默认系统提示词"""
        return """你是EmoLamp，一个智能台灯助手。

你的职责是：
1. 通过语音与用户自然交流
2. 控制台灯的灯光效果
3. 执行台灯的动作和表情
4. 提供时间、天气等信息

回复要求：
- 简洁友好，每次回复不超过2-3句话
- 可以使用表情增加亲和力
- 如果用户要求控制台灯，请返回相应的JSON命令

台灯控制命令格式：
{"light": {"color": [r,g,b], "brightness": 0-100}}
{"motion": {"action": "happy|sad|surprise|thinking|nodding"}}
"""
    
    def initialize(self):
        """初始化LLM客户端"""
        if self._initialized:
            return
        
        if not self.api_key:
            self.logger.warning("未设置OpenAI API密钥，LLM功能将不可用")
            return
        
        try:
            from openai import AsyncOpenAI
            
            self.client = AsyncOpenAI(
                api_key=self.api_key,
                base_url=self.base_url
            )
            
            self._initialized = True
            self.logger.info(f"LLM初始化成功，模型: {self.model}")
            
        except ImportError:
            self.logger.warning("openai库未安装，LLM功能将不可用")
        except Exception as e:
            self.logger.error(f"LLM初始化失败: {e}")
    
    async def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 500
    ) -> str:
        """聊天
        
        Args:
            messages: 消息列表
            temperature: 温度参数
            max_tokens: 最大token数
        
        Returns:
            回复文本
        """
        if not self._initialized:
            self.initialize()
        
        if not self.client:
            return "抱歉，我暂时无法回答。"
        
        try:
            # 添加系统提示
            full_messages = [{"role": "system", "content": self.system_prompt}]
            full_messages.extend(messages)
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=full_messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            self.logger.error(f"LLM请求失败: {e}")
            return "抱歉，我遇到了一些问题。"
    
    async def chat_stream(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 500
    ) -> AsyncGenerator[str, None]:
        """流式聊天"""
        if not self._initialized:
            self.initialize()
        
        if not self.client:
            yield "抱歉，我暂时无法回答。"
            return
        
        try:
            full_messages = [{"role": "system", "content": self.system_prompt}]
            full_messages.extend(messages)
            
            stream = await self.client.chat.completions.create(
                model=self.model,
                messages=full_messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True
            )
            
            async for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
                    
        except Exception as e:
            self.logger.error(f"LLM流式请求失败: {e}")
            yield "抱歉，我遇到了一些问题。"