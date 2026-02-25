"""
WebSocket服务器
处理客户端连接和消息
"""

import asyncio
import json
import time
import uuid
from typing import Dict, Set, Optional, Callable, Any
from dataclasses import dataclass, field

try:
    import websockets
    from websockets.server import serve, WebSocketServerProtocol
except ImportError:
    websockets = None
    WebSocketServerProtocol = None

from ..utils.logger import get_logger


@dataclass
class Client:
    """客户端信息"""
    id: str
    websocket: Any
    connected_at: float = field(default_factory=time.time)
    last_active: float = field(default_factory=time.time)
    metadata: Dict[str, Any] = field(default_factory=dict)


class WebSocketServer:
    """WebSocket服务器"""
    
    def __init__(self, host: str = "0.0.0.0", port: int = 8000):
        if websockets is None:
            raise ImportError("websockets库未安装，请运行: pip install websockets")
        
        self.host = host
        self.port = port
        self.logger = get_logger()
        self.clients: Dict[str, Client] = {}
        self.message_handlers: Dict[str, Callable] = {}
        self._running = False
        self._server = None
        
        # 注册默认消息处理器
        self._register_default_handlers()
    
    def _register_default_handlers(self):
        """注册默认消息处理器"""
        self.message_handlers["ping"] = self._handle_ping
        self.message_handlers["hello"] = self._handle_hello
    
    async def start(self):
        """启动服务器"""
        self.logger.info(f"启动WebSocket服务器: ws://{self.host}:{self.port}/emolamp/v1/")
        self._running = True
        
        async with serve(
            self._handle_connection,
            self.host,
            self.port,
            ping_interval=30,
            ping_timeout=10
        ):
            self.logger.info("WebSocket服务器已启动")
            while self._running:
                await asyncio.sleep(1)
    
    async def stop(self):
        """停止服务器"""
        self.logger.info("正在停止WebSocket服务器...")
        self._running = False
        
        # 关闭所有客户端连接
        for client in self.clients.values():
            try:
                await client.websocket.close()
            except Exception:
                pass
        
        self.clients.clear()
        self.logger.info("WebSocket服务器已停止")
    
    async def _handle_connection(self, websocket, path: str):
        """处理客户端连接"""
        client_id = str(uuid.uuid4())[:8]
        client = Client(id=client_id, websocket=websocket)
        self.clients[client_id] = client
        
        self.logger.info(f"客户端 {client_id} 已连接 (路径: {path})")
        
        try:
            async for message in websocket:
                client.last_active = time.time()
                await self._handle_message(client, message)
        except websockets.exceptions.ConnectionClosed:
            self.logger.info(f"客户端 {client_id} 断开连接")
        except Exception as e:
            self.logger.error(f"处理客户端 {client_id} 消息时出错: {e}")
        finally:
            if client_id in self.clients:
                del self.clients[client_id]
    
    async def _handle_message(self, client: Client, message: str):
        """处理客户端消息"""
        try:
            data = json.loads(message)
            msg_type = data.get("type", "unknown")
            
            if msg_type in self.message_handlers:
                response = await self.message_handlers[msg_type](client, data)
                if response:
                    await self._send_message(client, response)
            else:
                self.logger.warning(f"未知消息类型: {msg_type}")
                
        except json.JSONDecodeError:
            self.logger.error(f"无效的JSON消息: {message[:100]}")
        except Exception as e:
            self.logger.error(f"处理消息时出错: {e}")
    
    async def _send_message(self, client: Client, data: Dict):
        """发送消息给客户端"""
        try:
            message = json.dumps(data, ensure_ascii=False)
            await client.websocket.send(message)
        except Exception as e:
            self.logger.error(f"发送消息失败: {e}")
    
    async def broadcast(self, data: Dict, exclude: Optional[Set[str]] = None):
        """广播消息给所有客户端"""
        message = json.dumps(data, ensure_ascii=False)
        exclude = exclude or set()
        
        for client_id, client in list(self.clients.items()):
            if client_id not in exclude:
                try:
                    await client.websocket.send(message)
                except Exception:
                    pass
    
    # 默认消息处理器
    async def _handle_ping(self, client: Client, data: Dict) -> Dict:
        """处理ping消息"""
        return {"type": "pong", "timestamp": time.time()}
    
    async def _handle_hello(self, client: Client, data: Dict) -> Dict:
        """处理hello消息"""
        client.metadata.update(data.get("metadata", {}))
        return {
            "type": "hello",
            "client_id": client.id,
            "message": "欢迎使用EmoLamp"
        }
    
    def register_handler(self, msg_type: str, handler: Callable):
        """注册消息处理器"""
        self.message_handlers[msg_type] = handler