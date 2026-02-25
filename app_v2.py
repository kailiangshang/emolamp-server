#!/usr/bin/env python3
"""
EmoLamp Server - 精简版主程序
专为台灯设计的轻量化语音交互服务器
"""

import sys
import asyncio
import signal
import os
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core_v2.utils.config import Config
from core_v2.utils.logger import setup_logger, get_logger
from core_v2.utils.helpers import get_local_ip
from core_v2.server.websocket import WebSocketServer
from core_v2.server.http import HTTPServer
from core_v2.providers.asr import ASRProvider
from core_v2.providers.tts import TTSProvider
from core_v2.providers.vad import VADProvider
from core_v2.providers.llm import LLMProvider
from core_v2.providers.memory import MemoryProvider
from core_v2.lamp.light import LampLightController
from core_v2.lamp.motion import LampMotionController


class EmoLampServer:
    """EmoLamp服务器"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config = Config(config_path)
        self.logger = setup_logger(
            level=self.config.get("logging.level", "INFO"),
            log_dir=self.config.get("logging.log_dir", "logs")
        )
        
        # 初始化服务组件
        self.ws_server: WebSocketServer = None
        self.http_server: HTTPServer = None
        
        # 初始化提供者
        self.asr: ASRProvider = None
        self.tts: TTSProvider = None
        self.vad: VADProvider = None
        self.llm: LLMProvider = None
        self.memory: MemoryProvider = None
        
        # 初始化台灯控制器
        self.light: LampLightController = None
        self.motion: LampMotionController = None
        
        # 会话管理
        self.sessions: dict = {}
    
    async def initialize(self):
        """初始化所有组件"""
        self.logger.info("=" * 60)
        self.logger.info("EmoLamp Server - 精简版 v2.0")
        self.logger.info("=" * 60)
        
        # 初始化服务器
        server_config = self.config.server
        self.ws_server = WebSocketServer(
            host=server_config.get("host", "0.0.0.0"),
            port=server_config.get("port", 8000)
        )
        self.http_server = HTTPServer(
            host=server_config.get("host", "0.0.0.0"),
            port=server_config.get("http_port", 8003)
        )
        
        # 初始化提供者
        providers_config = self.config.providers
        
        # ASR
        asr_config = providers_config.get("asr", {})
        self.asr = ASRProvider(model_dir=asr_config.get("model_dir", "models/sherpa-onnx"))
        
        # TTS
        tts_config = providers_config.get("tts", {})
        self.tts = TTSProvider(voice=tts_config.get("voice", "zh-CN-XiaoxiaoNeural"))
        
        # VAD
        vad_config = providers_config.get("vad", {})
        self.vad = VADProvider(
            threshold=vad_config.get("threshold", 0.5),
            sample_rate=vad_config.get("sample_rate", 16000)
        )
        
        # LLM
        llm_config = providers_config.get("llm", {})
        self.llm = LLMProvider(
            api_key=llm_config.get("api_key"),
            model=llm_config.get("model", "gpt-3.5-turbo"),
            base_url=llm_config.get("api_base")
        )
        
        # Memory
        memory_config = self.config.get("memory", {})
        self.memory = MemoryProvider(max_history=memory_config.get("max_history", 10))
        
        # 台灯控制器
        self.light = LampLightController()
        self.motion = LampMotionController()
        
        # 注册消息处理器
        self._register_handlers()
        
        self.logger.info("所有组件初始化完成")
    
    def _register_handlers(self):
        """注册消息处理器"""
        self.ws_server.register_handler("audio", self._handle_audio)
        self.ws_server.register_handler("text", self._handle_text)
        self.ws_server.register_handler("lamp_control", self._handle_lamp_control)
        self.ws_server.register_handler("get_state", self._handle_get_state)
    
    async def _handle_audio(self, client, data: dict) -> dict:
        """处理音频消息"""
        audio_data = data.get("audio")
        if not audio_data:
            return {"type": "error", "message": "缺少音频数据"}
        
        # VAD检测
        if self.vad.is_speech(audio_data):
            # ASR识别
            text = self.asr.recognize(audio_data)
            if text:
                return await self._process_text(text)
        
        return {"type": "audio_processed", "speech_detected": False}
    
    async def _handle_text(self, client, data: dict) -> dict:
        """处理文本消息"""
        text = data.get("text", "")
        if not text:
            return {"type": "error", "message": "缺少文本数据"}
        
        return await self._process_text(text)
    
    async def _process_text(self, text: str) -> dict:
        """处理文本并生成回复"""
        # 添加到记忆
        self.memory.add("user", text)
        
        # 获取LLM回复
        messages = self.memory.get_history()
        response = await self.llm.chat(messages)
        
        # 添加到记忆
        self.memory.add("assistant", response)
        
        # 返回回复
        return {
            "type": "text_response",
            "text": response,
            "tts_url": None  # 可以生成TTS音频URL
        }
    
    async def _handle_lamp_control(self, client, data: dict) -> dict:
        """处理台灯控制命令"""
        results = {}
        
        # 灯光控制
        if "light" in data:
            results["light"] = self.light.handle_command(data["light"])
        
        # 动作控制
        if "motion" in data:
            results["motion"] = self.motion.handle_command(data["motion"])
        
        return {
            "type": "lamp_control_response",
            "results": results
        }
    
    async def _handle_get_state(self, client, data: dict) -> dict:
        """获取台灯状态"""
        return {
            "type": "state_response",
            "light": self.light.get_state(),
            "motion": self.motion.get_state(),
            "session": {
                "memory_count": len(self.memory)
            }
        }
    
    async def run(self):
        """运行服务器"""
        await self.initialize()
        
        # 输出连接信息
        local_ip = get_local_ip()
        ws_port = self.config.server.get("port", 8000)
        http_port = self.config.server.get("http_port", 8003)
        
        self.logger.info("")
        self.logger.info(f"WebSocket地址: ws://{local_ip}:{ws_port}/emolamp/v1/")
        self.logger.info(f"HTTP API地址: http://{local_ip}:{http_port}/")
        self.logger.info("")
        self.logger.info("按 Ctrl+C 停止服务器")
        self.logger.info("=" * 60)
        
        # 启动服务器
        ws_task = asyncio.create_task(self.ws_server.start())
        http_task = asyncio.create_task(self.http_server.start())
        
        try:
            await asyncio.gather(ws_task, http_task)
        except asyncio.CancelledError:
            self.logger.info("服务器正在关闭...")
        finally:
            await self.shutdown()
    
    async def shutdown(self):
        """关闭服务器"""
        self.logger.info("正在关闭服务器...")
        
        if self.ws_server:
            await self.ws_server.stop()
        
        self.logger.info("服务器已关闭")


async def main():
    """主函数"""
    server = EmoLampServer()
    
    loop = asyncio.get_running_loop()
    stop_event = asyncio.Event()
    
    def signal_handler():
        stop_event.set()
    
    if sys.platform != "win32":
        for sig in (signal.SIGINT, signal.SIGTERM):
            loop.add_signal_handler(sig, signal_handler)
    
    try:
        async def run_server():
            await server.run()
        
        server_task = asyncio.create_task(run_server())
        
        await stop_event.wait()
        server_task.cancel()
        
        try:
            await server_task
        except asyncio.CancelledError:
            pass
            
    except KeyboardInterrupt:
        pass
    finally:
        print("\n服务器已停止")


if __name__ == "__main__":
    asyncio.run(main())