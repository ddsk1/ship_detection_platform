#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
日志管理模块
"""

import sys
from pathlib import Path
from typing import Optional, Union
from loguru import logger


def setup_logger(
    log_file: Optional[Union[str, Path]] = None,
    level: str = "INFO",
    format_str: Optional[str] = None,
    rotation: str = "100 MB",
    retention: str = "30 days",
    compression: str = "zip"
) -> None:
    """
    配置日志系统
    
    Args:
        log_file: 日志文件路径，如果为None则只输出到控制台
        level: 日志级别 (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        format_str: 自定义日志格式
        rotation: 日志轮转规则
        retention: 日志保留时间
        compression: 压缩格式
    """
    # 移除默认的handler
    logger.remove()
    
    # 默认格式
    if format_str is None:
        format_str = (
            "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
            "<level>{message}</level>"
        )
    
    # 添加控制台输出
    logger.add(
        sys.stderr,
        format=format_str,
        level=level,
        colorize=True,
        backtrace=True,
        diagnose=True
    )
    
    # 添加文件输出
    if log_file is not None:
        log_file = Path(log_file)
        log_file.parent.mkdir(parents=True, exist_ok=True)
        
        logger.add(
            log_file,
            format=format_str,
            level=level,
            rotation=rotation,
            retention=retention,
            compression=compression,
            encoding="utf-8",
            backtrace=True,
            diagnose=True
        )
        
        logger.info(f"日志文件: {log_file}")


def get_logger(name: Optional[str] = None):
    """
    获取logger实例
    
    Args:
        name: logger名称
    
    Returns:
        logger实例
    """
    if name is not None:
        return logger.bind(name=name)
    return logger


class LoggerContext:
    """日志上下文管理器"""
    
    def __init__(self, name: str):
        self.name = name
        self.logger = get_logger(name)
    
    def __enter__(self):
        self.logger.info(f"开始 {self.name}")
        return self.logger
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            self.logger.error(f"{self.name} 出错: {exc_val}")
        else:
            self.logger.info(f"完成 {self.name}")
        return False


def log_function_call(func):
    """函数调用日志装饰器"""
    from functools import wraps
    
    @wraps(func)
    def wrapper(*args, **kwargs):
        func_logger = get_logger(func.__module__)
        func_logger.debug(f"调用 {func.__name__}(args={args}, kwargs={kwargs})")
        try:
            result = func(*args, **kwargs)
            func_logger.debug(f"{func.__name__} 返回: {result}")
            return result
        except Exception as e:
            func_logger.exception(f"{func.__name__} 异常: {e}")
            raise
    
    return wrapper


if __name__ == "__main__":
    # 测试日志系统
    setup_logger(log_file="logs/test.log", level="DEBUG")
    
    logger.debug("这是调试信息")
    logger.info("这是普通信息")
    logger.warning("这是警告信息")
    logger.error("这是错误信息")
    
    # 测试上下文
    with LoggerContext("测试任务") as log:
        log.info("执行测试任务")
    
    # 测试装饰器
    @log_function_call
    def test_function(x, y):
        return x + y
    
    result = test_function(1, 2)
    print(f"结果: {result}")
