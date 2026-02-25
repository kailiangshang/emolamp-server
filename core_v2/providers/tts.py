"""
语音合成模块 (TTS)
使用Edge TTS进行语音合成
"""

import asyncio
import tempfile
from pathlib import Path
from typing import Optional

from ..utils.logger import get_logger


class TTSProvider:
    """语音合成提供者"""
    
    def __init__(self, voice: str = "zh-CN-XiaoxiaoNeural"):
        self.logger = get_logger()
        self.voice = voice
        self._initialized = False
    
    def initialize(self):
        """初始化TTS"""
        if self._initialized:
            return
        
        try:
            import edge_tts
            self._initialized = True
            self.logger.info(f"TTS初始化成功，使用语音: {self.voice}")
        except ImportError:
            self.logger.warning("edge_tts库未安装，TTS功能将不可用")
    
    async def synthesize(self, text: str, output_path: Optional[str] = None) -> Optional[bytes]:
        """合成语音
        
        Args:
            text: 要合成的文本
            output_path: 输出文件路径（可选）
        
        Returns:
            音频数据（如果未指定输出路径）
        """
        if not self._initialized:
            self.initialize()
        
        if not text.strip():
            return None
        
        try:
            import edge_tts
            
            # 创建通信对象
            communicate = edge_tts.Communicate(text, self.voice)
            
            if output_path:
                # 保存到文件
                await communicate.save(output_path)
                return None
            else:
                # 返回音频数据
                with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
                    temp_path = f.name
                
                await communicate.save(temp_path)
                
                with open(temp_path, "rb") as f:
                    audio_data = f.read()
                
                os.unlink(temp_path)
                return audio_data
                
        except Exception as e:
            self.logger.error(f"语音合成失败: {e}")
            return None
    
    async def synthesize_to_file(self, text: str, output_path: str) -> bool:
        """合成语音到文件"""
        result = await self.synthesize(text, output_path)
        return result is None and Path(output_path).exists()