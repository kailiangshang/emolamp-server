# EmoLamp Server

这是为EmoLamp智能台灯专门优化的服务端项目，基于xiaozhi-esp32-server的核心功能，但进行了精简和定制化改造。

## 项目特点

- ✅ 保留完整的AI语音处理流水线（VAD、ASR、LLM、TTS）
- ✅ 移除了复杂的管理后台组件
- ✅ 简化配置管理，使用纯本地配置
- ✅ 与EmoLamp客户端完全兼容
- ✅ 支持MCP工具调用协议
- ✅ 模块化Provider架构，易于扩展

## 目录结构

```
emolamp-server/
├── app.py              # 主程序入口
├── config.yaml         # 配置文件
├── requirements.txt    # 依赖包
├── core/              # 核心模块
│   ├── websocket_server.py  # WebSocket服务器
│   ├── connection.py        # 连接处理器
│   ├── providers/           # AI能力提供者
│   ├── handle/              # 消息处理器
│   └── utils/               # 工具函数
├── config/            # 配置管理
└── plugins_func/      # 服务端插件
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置服务

编辑 `config.yaml` 文件，配置你的AI服务密钥：

```yaml
LLM:
  OpenAI:
    api_key: "your-openai-api-key-here"
```

### 3. 启动服务

```bash
python app.py
```

服务将在以下地址启动：
- WebSocket: `ws://localhost:8000/xiaozhi/v1/`
- HTTP API: `http://localhost:8003/`

## 与EmoLamp客户端连接

确保EmoLamp客户端配置指向此服务器：

```json
{
  "server": {
    "host": "localhost",
    "port": 8000
  }
}
```

## 功能特性

### 核心AI能力
- **VAD**: 语音活动检测 (SileroVAD)
- **ASR**: 语音识别 (FunASR)
- **LLM**: 大语言模型 (OpenAI兼容)
- **TTS**: 语音合成 (EdgeTTS)
- **Memory**: 对话记忆管理
- **Intent**: 意图识别

### 工具系统
支持通过MCP协议调用各种工具：
- 服务端插件 (天气、新闻等)
- 设备端MCP工具 (EmoLamp硬件控制)
- 第三方MCP服务

## 开发指南

### 添加新的AI提供商

在对应的provider目录下创建新实现：

```python
# core/providers/asr/my_asr.py
from .base import BaseASR

class MyASR(BaseASR):
    def __init__(self, config):
        super().__init__(config)
        
    async def transcribe(self, audio_data):
        # 实现转录逻辑
        pass
```

然后在config.yaml中启用：
```yaml
selected_module:
  ASR: "MyASR"

ASR:
  MyASR:
    # 配置参数
```

### 添加服务端插件

在 `plugins_func/functions/` 目录下创建插件文件：

```python
# plugins_func/functions/my_plugin.py
from plugins_func.register import register_action

@register_action("my_function")
def my_function(parameters):
    """插件功能描述"""
    # 实现逻辑
    return {"result": "success"}
```

## 注意事项

1. 此项目专注于为EmoLamp提供服务，移除了与ESP32相关的特定功能
2. 配置文件采用简化版本，去除了manager-api相关配置
3. 保持与原始xiaozhi协议的完全兼容性
4. 建议在生产环境中修改默认的auth_key

## 许可证

Apache 2.0 License