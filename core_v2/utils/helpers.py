"""
工具函数模块
"""

import os
import socket
import asyncio
from typing import Optional


def get_local_ip() -> str:
    """获取本机IP地址"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def check_ffmpeg_installed() -> bool:
    """检查ffmpeg是否安装"""
    return os.system("ffmpeg -version > /dev/null 2>&1") == 0


async def run_command(cmd: str) -> tuple:
    """异步运行命令"""
    proc = await asyncio.create_subprocess_shell(
        cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )
    stdout, stderr = await proc.communicate()
    return proc.returncode, stdout.decode(), stderr.decode()