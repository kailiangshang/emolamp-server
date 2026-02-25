"""
语音活动检测模块 (VAD)
"""

import numpy as np
from typing import Tuple, Optional
from ..utils.logger import get_logger


class VADProvider:
    """语音活动检测提供者"""
    
    def __init__(self, threshold: float = 0.5, sample_rate: int = 16000):
        self.logger = get_logger()
        self.threshold = threshold
        self.sample_rate = sample_rate
        self.model = None
        self._initialized = False
    
    def initialize(self):
        """初始化VAD模型"""
        if self._initialized:
            return
        
        try:
            # 尝试使用silero-vad
            import torch
            
            model, utils = torch.hub.load(
                repo_or_dir="snakers4/silero-vad",
                model="silero_vad",
                force_reload=False,
                onnx=False
            )
            self.model = model
            self.model.eval()
            self._initialized = True
            self.logger.info("VAD初始化成功 (Silero VAD)")
            
        except Exception as e:
            self.logger.warning(f"Silero VAD初始化失败: {e}，使用简单能量检测")
            self._initialized = True
    
    def is_speech(self, audio_data: bytes) -> bool:
        """检测是否为语音
        
        Args:
            audio_data: 音频数据（PCM格式）
        
        Returns:
            是否为语音
        """
        if not self._initialized:
            self.initialize()
        
        if self.model:
            return self._detect_with_silero(audio_data)
        else:
            return self._detect_with_energy(audio_data)
    
    def _detect_with_silero(self, audio_data: bytes) -> bool:
        """使用Silero VAD检测"""
        try:
            import torch
            
            # 转换音频数据
            audio_array = np.frombuffer(audio_data, dtype=np.int16)
            audio_float = audio_array.astype(np.float32) / 32768.0
            audio_tensor = torch.from_numpy(audio_float)
            
            # 检测
            speech_prob = self.model(audio_tensor, self.sample_rate).item()
            return speech_prob > self.threshold
            
        except Exception as e:
            self.logger.error(f"Silero VAD检测失败: {e}")
            return self._detect_with_energy(audio_data)
    
    def _detect_with_energy(self, audio_data: bytes) -> bool:
        """使用能量检测"""
        try:
            audio_array = np.frombuffer(audio_data, dtype=np.int16)
            energy = np.abs(audio_array).mean()
            # 简单阈值判断
            return energy > 500
        except Exception:
            return False
    
    def detect_speech_segments(self, audio_data: bytes, 
                                frame_duration_ms: int = 30) -> list:
        """检测语音片段
        
        Returns:
            [(start_ms, end_ms), ...]
        """
        if not self._initialized:
            self.initialize()
        
        audio_array = np.frombuffer(audio_data, dtype=np.int16)
        
        frame_size = int(self.sample_rate * frame_duration_ms / 1000)
        num_frames = len(audio_array) // frame_size
        
        segments = []
        in_speech = False
        segment_start = 0
        
        for i in range(num_frames):
            start = i * frame_size
            end = start + frame_size
            frame = audio_array[start:end]
            
            is_speech = self.is_speech(frame.tobytes())
            
            if is_speech and not in_speech:
                segment_start = i * frame_duration_ms
                in_speech = True
            elif not is_speech and in_speech:
                segment_end = i * frame_duration_ms
                segments.append((segment_start, segment_end))
                in_speech = False
        
        if in_speech:
            segments.append((segment_start, num_frames * frame_duration_ms))
        
        return segments