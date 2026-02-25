"""
配置管理模块
"""

import os
import yaml
from pathlib import Path
from typing import Any, Dict, Optional


class Config:
    """配置管理器"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = config_path
        self._config: Dict[str, Any] = {}
        self.load()
    
    def load(self) -> None:
        """加载配置文件"""
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self._config = yaml.safe_load(f) or {}
        else:
            self._config = self._default_config()
    
    def _default_config(self) -> Dict[str, Any]:
        """默认配置"""
        return {
            "server": {
                "host": "0.0.0.0",
                "port": 8000,
                "http_port": 8003,
            },
            "providers": {
                "asr": {
                    "type": "sherpa_onnx",
                    "model_dir": "models/sherpa-onnx",
                },
                "tts": {
                    "type": "edge_tts",
                    "voice": "zh-CN-XiaoxiaoNeural",
                },
                "llm": {
                    "type": "openai",
                    "api_key": os.getenv("OPENAI_API_KEY", ""),
                    "model": "gpt-3.5-turbo",
                },
                "vad": {
                    "type": "silero",
                    "threshold": 0.5,
                },
            },
            "memory": {
                "max_history": 10,
            },
            "logging": {
                "level": "INFO",
            },
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值"""
        keys = key.split('.')
        value = self._config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
            if value is None:
                return default
        return value
    
    def __getitem__(self, key: str) -> Any:
        return self._config[key]
    
    def __setitem__(self, key: str, value: Any) -> None:
        self._config[key] = value
    
    @property
    def server(self) -> Dict[str, Any]:
        return self._config.get("server", {})
    
    @property
    def providers(self) -> Dict[str, Any]:
        return self._config.get("providers", {})