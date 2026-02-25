import importlib
import logging
import os
import sys
import time
import wave
import uuid
from abc import ABC, abstractmethod
from typing import Optional, Tuple, List
from core.providers.asr.base import ASRProviderBase
from config.logger import setup_logging

TAG = __name__
logger = setup_logging()

def create_instance(class_name: str, *args, **kwargs) -> ASRProviderBase:
    """工厂方法创建ASR实例"""
    # 将类名转换为小写以匹配目录名
    module_name = class_name.lower()
    if os.path.exists(os.path.join('core', 'providers', 'asr', f'{module_name}.py')):
        lib_name = f'core.providers.asr.{module_name}'
        if lib_name not in sys.modules:
            sys.modules[lib_name] = importlib.import_module(f'{lib_name}')
        # 获取正确的类名
        module = sys.modules[lib_name]
        class_obj = getattr(module, f'{class_name}Provider', None)
        if class_obj is None:
            # 如果找不到特定的Provider类，尝试使用通用名称
            class_obj = getattr(module, 'ASRProvider', None)
        if class_obj is None:
            raise ValueError(f"找不到合适的ASR类: {class_name}")
        return class_obj(*args, **kwargs)
    
    raise ValueError(f"不支持的ASR类型: {class_name}，请检查该配置的type是否设置正确")