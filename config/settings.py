import os
from config.config_loader import read_config, get_project_dir, load_config

default_config_file = "config.yaml"
config_file_valid = False

def check_config_file():
    global config_file_valid
    if config_file_valid:
        return
    
    """
    简化的配置检查，仅验证本地配置文件存在
    """
    custom_config_file = get_project_dir() + "data/." + default_config_file
    if not os.path.exists(custom_config_file):
        raise FileNotFoundError(
            "找不到data/.config.yaml文件，请确认配置文件是否存在"
        )
    
    # 加载配置验证基本结构
    config = load_config()
    required_sections = ["server", "selected_module"]
    for section in required_sections:
        if section not in config:
            raise ValueError(f"配置文件缺少必需的配置项: {section}")
    
    config_file_valid = True