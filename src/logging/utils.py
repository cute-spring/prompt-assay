"""
日志工具函数
提供便捷的日志记录方法和上下文管理器
"""

import logging
import time
from contextlib import contextmanager
from typing import Any, Dict, Optional, Generator
from functools import wraps


def log_with_context(logger: logging.Logger, level: int = logging.INFO) -> callable:
    """
    装饰器：为函数添加日志记录，包括执行时间和上下文信息
    
    Args:
        logger: 日志记录器
        level: 日志级别
        
    Returns:
        callable: 装饰器函数
    """
    def decorator(func: callable) -> callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # 记录函数开始
            logger.log(
                level,
                f"Function {func.__name__} started",
                extra={
                    "log_function": func.__name__,
                    "log_module": func.__module__,
                    "log_args": str(args),
                    "log_kwargs": str(kwargs)
                }
            )
            
            start_time = time.time()
            
            try:
                result = func(*args, **kwargs)
                execution_time = time.time() - start_time
                
                # 记录函数成功完成
                logger.log(
                    level,
                    f"Function {func.__name__} completed successfully",
                    extra={
                    "log_function": func.__name__,
                    "execution_time": round(execution_time, 4),
                    "result_type": type(result).__name__
                }
                )
                
                return result
                
            except Exception as e:
                execution_time = time.time() - start_time
                
                # 记录函数失败
                logger.error(
                    f"Function {func.__name__} failed with error: {e}",
                    extra={
                    "log_function": func.__name__,
                    "execution_time": round(execution_time, 4),
                    "error_type": type(e).__name__,
                    "error_message": str(e)
                },
                    exc_info=True
                )
                raise
                
        return wrapper
    return decorator


@contextmanager
def log_execution_time(
    logger: logging.Logger, 
    operation: str,
    level: int = logging.INFO,
    **context: Any
) -> Generator[None, None, None]:
    """
    上下文管理器：记录代码块的执行时间
    
    Args:
        logger: 日志记录器
        operation: 操作描述
        level: 日志级别
        extra_context: 额外的上下文信息
        
    Yields:
        None
    """
    start_time = time.time()
    log_context = context.copy()
    log_context.update({"operation": operation})
    
    try:
        logger.log(
                level,
                f"Operation '{operation}' started",
                extra=log_context
            )
        
        yield
        
        execution_time = time.time() - start_time
        log_context.update({"execution_time": round(execution_time, 4)})
        
        logger.log(
            level,
            f"Operation '{operation}' completed successfully",
            extra=log_context
        )
        
    except Exception as e:
        execution_time = time.time() - start_time
        log_context.update({
            "execution_time": round(execution_time, 4),
            "error_type": type(e).__name__,
            "error_message": str(e)
        })
        
        logger.error(
            f"Operation '{operation}' failed with error: {e}",
            extra=log_context,
            exc_info=True
        )
        raise


def add_logging_context(logger: logging.Logger, **context: Any) -> None:
    """
    为当前日志记录添加上下文信息
    
    Args:
        logger: 日志记录器
        **context: 上下文键值对
    """
    # 创建一个带有额外上下文的过滤器
    class ContextFilter(logging.Filter):
        def __init__(self, context: Dict[str, Any]):
            super().__init__()
            self.context = context
        
        def filter(self, record: logging.LogRecord) -> bool:
            for key, value in self.context.items():
                setattr(record, key, value)
            return True
    
    # 移除现有的上下文过滤器
    for handler in logger.handlers:
        for filter in handler.filters:
            if isinstance(filter, ContextFilter):
                handler.removeFilter(filter)
    
    # 添加新的上下文过滤器
    context_filter = ContextFilter(context)
    for handler in logger.handlers:
        handler.addFilter(context_filter)


def create_child_logger(parent_logger: logging.Logger, suffix: str) -> logging.Logger:
    """
    创建子日志记录器
    
    Args:
        parent_logger: 父日志记录器
        suffix: 子记录器后缀
        
    Returns:
        logging.Logger: 子日志记录器
    """
    child_name = f"{parent_logger.name}.{suffix}" if parent_logger.name != "root" else suffix
    return logging.getLogger(child_name)