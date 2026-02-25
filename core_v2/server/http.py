"""
HTTP服务器
处理OTA更新和API请求
"""

import os
import json
import asyncio
from pathlib import Path
from typing import Dict, Optional

try:
    from aiohttp import web
except ImportError:
    web = None

from ..utils.logger import get_logger
from ..utils.helpers import get_local_ip


class HTTPServer:
    """HTTP服务器"""
    
    def __init__(self, host: str = "0.0.0.0", port: int = 8003):
        if web is None:
            raise ImportError("aiohttp库未安装，请运行: pip install aiohttp")
        
        self.host = host
        self.port = port
        self.logger = get_logger()
        self.app = web.Application()
        self._setup_routes()
    
    def _setup_routes(self):
        """设置路由"""
        # OTA相关
        self.app.router.add_get("/emolamp/ota/", self._handle_ota_list)
        self.app.router.add_get("/emolamp/ota/download/{filename}", self._handle_ota_download)
        
        # 健康检查
        self.app.router.add_get("/health", self._handle_health)
        
        # CORS支持
        self.app.router.add_options("/{path:.*}", self._handle_options)
    
    async def start(self):
        """启动服务器"""
        self.logger.info(f"启动HTTP服务器: http://{get_local_ip()}:{self.port}/")
        
        runner = web.AppRunner(self.app)
        await runner.setup()
        
        site = web.TCPSite(runner, self.host, self.port)
        await site.start()
        
        self.logger.info("HTTP服务器已启动")
        
        # 保持运行
        while True:
            await asyncio.sleep(3600)
    
    # 路由处理器
    async def _handle_ota_list(self, request) -> 'web.Response':
        """处理OTA列表请求"""
        firmware_dir = Path("data/firmware")
        if not firmware_dir.exists():
            return web.json_response({"firmwares": []})
        
        firmwares = []
        for f in firmware_dir.glob("*.bin"):
            firmwares.append({
                "name": f.name,
                "size": f.stat().st_size,
                "modified": f.stat().st_mtime
            })
        
        return web.json_response({"firmwares": firmwares})
    
    async def _handle_ota_download(self, request) -> 'web.Response':
        """处理OTA下载请求"""
        filename = request.match_info.get("filename", "")
        file_path = Path("data/firmware") / filename
        
        if not file_path.exists():
            return web.json_response({"error": "文件不存在"}, status=404)
        
        return web.FileResponse(file_path)
    
    async def _handle_health(self, request) -> 'web.Response':
        """健康检查"""
        return web.json_response({"status": "ok", "service": "emolamp-server"})
    
    async def _handle_options(self, request) -> 'web.Response':
        """处理CORS预检请求"""
        response = web.Response()
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type"
        return response