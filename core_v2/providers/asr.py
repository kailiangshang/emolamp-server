"""
语音识别模块 (ASR)
使用sherpa-onnx进行本地语音识别
"""

import os
import wave
import tempfile
from pathlib import Path
from typing import Optional, Tuple

from ..utils.logger import get_logger


class ASRProvider:
    """语音识别提供者"""
    
    def __init__(self, model_dir: str = "models/sherpa-onnx"):
        self.logger = get_logger()
        self.model_dir = Path(model_dir)
        self.recognizer = None
        self._initialized = False
    
    def initialize(self):
        """初始化ASR模型"""
        if self._initialized:
            return
        
        try:
            import sherpa_onnx
            
            # 查找模型文件
            model_path = self._find_model()
            if not model_path:
                self.logger.warning("未找到ASR模型，ASR功能将不可用")
                return
            
            # 创建识别器
            self.recognizer = sherpa_onnx.OfflineRecognizer(
                model_path=str(model_path / "model.onnx"),
                tokens_path=str(model_path / "tokens.txt"),
                num_threads=4,
                sample_rate=16000,
                feature_dim=80,
                decoding_method="greedy_search"
            )
            
            self._initialized = True
            self.logger.info(f"ASR模型初始化成功: {model_path}")
            
        except ImportError:
            self.logger.warning("sherpa_onnx库未安装，ASR功能将不可用")
        except Exception as e:
            self.logger.error(f"ASR初始化失败: {e}")
    
    def _find_model(self) -> Optional[Path]:
        """查找模型目录"""
        if not self.model_dir.exists():
            return None
        
        # 查找paraformer模型
        for p in self.model_dir.iterdir():
            if p.is_dir() and "paraformer" in p.name.lower():
                return p
        
        # 查找任何可用的模型
        for p in self.model_dir.iterdir():
            if p.is_dir() and (p / "model.onnx").exists():
                return p
        
        return None
    
    def recognize(self, audio_data: bytes, sample_rate: int = 16000) -> str:
        """识别语音
        
        Args:
            audio_data: 音频数据（PCM格式）
            sample_rate: 采样率
        
        Returns:
            识别的文本
        """
        if not self._initialized:
            self.initialize()
        
        if not self.recognizer:
            return ""
        
        try:
            import sherpa_onnx
            import numpy as np
            
            # 转换音频数据
            audio_array = np.frombuffer(audio_data, dtype=np.int16)
            
            # 创建流
            stream = self.recognizer.create_stream()
            stream.accept_waveform(sample_rate, audio_array)
            
            # 识别
            self.recognizer.decode(stream)
            result = stream.result.text
            
            return result.strip()
            
        except Exception as e:
            self.logger.error(f"语音识别失败: {e}")
            return ""
    
    def recognize_file(self, file_path: str) -> str:
        """识别音频文件"""
        if not self._initialized:
            self.initialize()
        
        try:
            import sherpa_onnx
            
            stream = self.recognizer.create_stream()
            stream.accept_wave_file(file_path)
            self.recognizer.decode(stream)
            
            return stream.result.text.strip()
            
        except Exception as e:
            self.logger.error(f"文件识别失败: {e}")
            return ""