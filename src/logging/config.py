"""
日志配置管理
支持从环境变量和配置文件加载日志配置
"""

import os
import logging
from typing import Dict, Any, Optional
from pathlib import Path

from . import setup_logging


def load_logging_config() -> Dict[str, Any]:
    """
    从环境变量加载日志配置
    
    Returns:
        Dict[str, Any]: 日志配置字典
    """
    config = {
        "log_level": os.getenv("LOG_LEVEL", "INFO"),
        "log_file": os.getenv("LOG_FILE"),
        "console_output": os.getenv("LOG_CONSOLE", "true").lower() == "true",
        "max_file_size": int(os.getenv("LOG_MAX_SIZE", "10")),  # MB
        "backup_count": int(os.getenv("LOG_BACKUP_COUNT", "5")),
    }
    
    # 设置默认日志文件路径
    if config["log_file"] is None:
        config["log_file"] = "logs/app.log"
    
    return config


def configure_logging_from_env() -> None:
    """
    根据环境变量配置日志系统
    """
    config = load_logging_config()
    
    # 确保日志目录存在
    if config["log_file"]:
        log_path = Path(config["log_file"])
        log_path.parent.mkdir(parents=True, exist_ok=True)
    
    # 配置日志
    setup_logging(
        log_level=config["log_level"],
        log_file=config["log_file"],
        console_output=config["console_output"]
    )
    
    # 记录配置信息
    logger = logging.getLogger("logging.config")
    logger.info(
        "Logging configured",
        extra={
            "log_level": config["log_level"],
            "log_file": config["log_file"],
            "console_output": config["console_output"]
        }
    )


def get_logging_config() -> Dict[str, Any]:
    """
    获取当前日志配置
    
    Returns:
        Dict[str, Any]: 当前日志配置
    """
    root_logger = logging.getLogger()
    
    config = {
        "level": logging.getLevelName(root_logger.level),
        "handlers": [],
    }
    
    for handler in root_logger.handlers:
        handler_info = {
            "type": type(handler).__name__,
            "level": logging.getLevelName(handler.level),
        }
        
        if isinstance(handler, logging.FileHandler):
            handler_info["filename"] = handler.baseFilename
        
        config["handlers"].append(handler_info)
    
    return config


# 环境变量配置示例
ENV_VAR_EXAMPLES = """
# 日志配置环境变量示例
export LOG_LEVEL=DEBUG           # 日志级别: DEBUG, INFO, WARNING, ERROR, CRITICAL
export LOG_FILE=logs/debug.log   # 日志文件路径
export LOG_CONSOLE=true         # 是否输出到控制台: true/false
export LOG_MAX_SIZE=10          # 日志文件最大大小(MB)
export LOG_BACKUP_COUNT=5       # 备份文件数量
"""


# 自动配置
if os.getenv("AUTO_CONFIGURE_LOGGING", "true").lower() == "true":
    configure_logging_from_env()