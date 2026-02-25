"""
台灯灯光控制
"""

from typing import Tuple, Optional, Dict, Any
from ..utils.logger import get_logger


class LampLightController:
    """台灯灯光控制器"""
    
    # 预设颜色
    PRESETS = {
        "warm": (255, 200, 100),
        "cool": (200, 220, 255),
        "red": (255, 0, 0),
        "green": (0, 255, 0),
        "blue": (0, 0, 255),
        "yellow": (255, 255, 0),
        "purple": (255, 0, 255),
        "cyan": (0, 255, 255),
        "white": (255, 255, 255),
    }
    
    # 预设动画
    ANIMATIONS = {
        "rainbow": "彩虹渐变",
        "breathing": "呼吸灯",
        "flash": "闪烁",
        "wave": "波浪",
    }
    
    def __init__(self):
        self.logger = get_logger()
        self.current_color = (255, 255, 255)
        self.current_brightness = 100
        self.current_animation = None
    
    def set_color(self, r: int, g: int, b: int) -> Dict[str, Any]:
        """设置颜色"""
        self.current_color = (
            max(0, min(255, r)),
            max(0, min(255, g)),
            max(0, min(255, b))
        )
        return self.get_state()
    
    def set_color_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """通过名称设置颜色"""
        if name.lower() in self.PRESETS:
            self.current_color = self.PRESETS[name.lower()]
            return self.get_state()
        return None
    
    def set_brightness(self, level: int) -> Dict[str, Any]:
        """设置亮度 (0-100)"""
        self.current_brightness = max(0, min(100, level))
        return self.get_state()
    
    def set_animation(self, name: str) -> Optional[Dict[str, Any]]:
        """设置动画"""
        if name.lower() in self.ANIMATIONS:
            self.current_animation = name.lower()
            return self.get_state()
        return None
    
    def turn_off(self) -> Dict[str, Any]:
        """关闭灯光"""
        self.current_brightness = 0
        return self.get_state()
    
    def turn_on(self, brightness: int = 100) -> Dict[str, Any]:
        """打开灯光"""
        self.current_brightness = max(0, min(100, brightness))
        return self.get_state()
    
    def get_state(self) -> Dict[str, Any]:
        """获取当前状态"""
        return {
            "color": {
                "r": self.current_color[0],
                "g": self.current_color[1],
                "b": self.current_color[2],
            },
            "brightness": self.current_brightness,
            "animation": self.current_animation,
            "is_on": self.current_brightness > 0,
        }
    
    def handle_command(self, command: Dict[str, Any]) -> Dict[str, Any]:
        """处理命令"""
        if "color" in command:
            color = command["color"]
            if isinstance(color, list):
                self.set_color(*color)
            elif isinstance(color, str):
                self.set_color_by_name(color)
        
        if "brightness" in command:
            self.set_brightness(command["brightness"])
        
        if "animation" in command:
            self.set_animation(command["animation"])
        
        if "action" in command:
            action = command["action"]
            if action == "off":
                self.turn_off()
            elif action == "on":
                self.turn_on(command.get("brightness", 100))
        
        return self.get_state()