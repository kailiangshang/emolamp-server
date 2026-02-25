"""
记忆模块
本地短期记忆实现
"""

from typing import List, Dict, Optional
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime

from ..utils.logger import get_logger


@dataclass
class Message:
    """消息"""
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = field(default_factory=datetime.now)


class MemoryProvider:
    """记忆提供者"""
    
    def __init__(self, max_history: int = 10):
        self.logger = get_logger()
        self.max_history = max_history
        self.history: deque = deque(maxlen=max_history)
    
    def add(self, role: str, content: str):
        """添加消息"""
        message = Message(role=role, content=content)
        self.history.append(message)
    
    def get_history(self, limit: Optional[int] = None) -> List[Dict[str, str]]:
        """获取历史消息
        
        Returns:
            [{"role": "...", "content": "..."}, ...]
        """
        messages = list(self.history)
        if limit:
            messages = messages[-limit:]
        
        return [{"role": m.role, "content": m.content} for m in messages]
    
    def clear(self):
        """清空历史"""
        self.history.clear()
    
    def get_last_n(self, n: int = 3) -> List[Dict[str, str]]:
        """获取最近N条消息"""
        return self.get_history(limit=n)
    
    def __len__(self) -> int:
        return len(self.history)
    
    def __repr__(self) -> str:
        return f"MemoryProvider(messages={len(self.history)}, max={self.max_history})"