import os
import sys

# 添加项目根目录到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, "..", ".."))
sys.path.insert(0, project_root)

from config.logger import setup_logging
import importlib

logger = setup_logging()


def create_instance(class_name, *args, **kwargs):
    # 创建LLM实例
    # 将类名转换为小写以匹配目录名
    module_name = class_name.lower()
    if os.path.exists(os.path.join('core', 'providers', 'llm', module_name, f'{module_name}.py')):
        lib_name = f'core.providers.llm.{module_name}.{module_name}'
        if lib_name not in sys.modules:
            sys.modules[lib_name] = importlib.import_module(f'{lib_name}')
        # 获取正确的类名（通常是首字母大写的类名）
        module = sys.modules[lib_name]
        class_obj = getattr(module, f'{class_name}Provider', None)
        if class_obj is None:
            # 如果找不到特定的Provider类，尝试使用通用名称
            class_obj = getattr(module, 'LLMProvider', None)
        if class_obj is None:
            raise ValueError(f"找不到合适的LLM类: {class_name}")
        return class_obj(*args, **kwargs)
    
    raise ValueError(f"不支持的LLM类型: {class_name}，请检查该配置的type是否设置正确")