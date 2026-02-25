"""
台灯动作控制
"""

from typing import Dict, Any, Optional
from ..utils.logger import get_logger


class LampMotionController:
    """台灯动作控制器"""
    
    # 预设动作
    MOTIONS = {
        "happy": {
            "description": "开心",
            "sequence": [
                {"neck": 80, "eyes": 90},
                {"neck": 100, "eyes": 90},
                {"neck": 80, "eyes": 90},
            ]
        },
        "sad": {
            "description": "难过",
            "sequence": [
                {"neck": 100, "eyes": 100},
            ]
        },
        "surprise": {
            "description": "惊讶",
            "sequence": [
                {"neck": 90, "eyes": 80},
                {"neck": 90, "eyes": 100},
            ]
        },
        "thinking": {
            "description": "思考",
            "sequence": [
                {"neck": 85, "eyes": 85},
            ]
        },
        "nodding": {
            "description": "点头",
            "sequence": [
                {"neck": 80, "eyes": 90},
                {"neck": 100, "eyes": 90},
                {"neck": 90, "eyes": 90},
            ]
        },
        "shaking": {
            "description": "摇头",
            "sequence": [
                {"neck": 90, "eyes": 80},
                {"neck": 90, "eyes": 100},
                {"neck": 90, "eyes": 90},
            ]
        },
    }
    
    def __init__(self):
        self.logger = get_logger()
        self.neck_angle = 90  # 颈部角度 (0-180)
        self.eyes_angle = 90  # 眼睛角度 (0-180)
        self.current_motion = None
    
    def move_neck(self, angle: int) -> Dict[str, Any]:
        """移动颈部"""
        self.neck_angle = max(0, min(180, angle))
        return self.get_state()
    
    def move_eyes(self, angle: int) -> Dict[str, Any]:
        """移动眼睛"""
        self.eyes_angle = max(0, min(180, angle))
        return self.get_state()
    
    def reset(self) -> Dict[str, Any]:
        """重置位置"""
        self.neck_angle = 90
        self.eyes_angle = 90
        self.current_motion = None
        return self.get_state()
    
    def play_motion(self, name: str) -> Optional[Dict[str, Any]]:
        """播放预设动作"""
        if name.lower() in self.MOTIONS:
            self.current_motion = name.lower()
            return {
                "motion": name.lower(),
                "description": self.MOTIONS[name.lower()]["description"],
                "current_state": self.get_state(),
            }
        return None
    
    def get_available_motions(self) -> Dict[str, str]:
        """获取可用动作列表"""
        return {k: v["description"] for k, v in self.MOTIONS.items()}
    
    def get_state(self) -> Dict[str, Any]:
        """获取当前状态"""
        return {
            "neck_angle": self.neck_angle,
            "eyes_angle": self.eyes_angle,
            "current_motion": self.current_motion,
        }
    
    def handle_command(self, command: Dict[str, Any]) -> Dict[str, Any]:
        """处理命令"""
        if "neck" in command:
            self.move_neck(command["neck"])
        
        if "eyes" in command:
            self.move_eyes(command["eyes"])
        
        if "action" in command:
            action = command["action"]
            if action == "reset":
                self.reset()
            elif action in self.MOTIONS:
                self.play_motion(action)
        
        return self.get_state()