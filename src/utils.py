"""
工具模块 (utils.py)
提供通用的辅助函数，包括日志配置、时间处理等
"""

import logging
import os
from datetime import datetime, time
from typing import Optional
import config


def setup_logging(log_level: Optional[str] = None, log_file: Optional[str] = None) -> logging.Logger:
    """
    配置并返回日志记录器
    
    Args:
        log_level: 日志级别（可选），默认使用 config.LOG_LEVEL
        log_file: 日志文件路径（可选），默认使用 config.LOG_FILE
    
    Returns:
        配置好的 Logger 对象
    """
    # 使用默认配置或传入的参数
    level = log_level or config.LOG_LEVEL
    file_path = log_file or config.LOG_FILE
    
    # 创建 logger
    logger = logging.getLogger("ChenguangCheckin")
    logger.setLevel(getattr(logging, level))
    
    # 避免重复添加 handler
    if logger.handlers:
        return logger
    
    # 创建控制台 handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, level))
    
    # 创建文件 handler
    file_handler = logging.FileHandler(file_path, encoding='utf-8')
    file_handler.setLevel(getattr(logging, level))
    
    # 创建 formatter
    formatter = logging.Formatter(
        fmt=config.LOG_FORMAT,
        datefmt=config.LOG_DATE_FORMAT
    )
    
    # 设置 formatter
    console_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)
    
    # 添加 handler 到 logger
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    
    return logger


def format_datetime(dt: datetime, fmt: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    格式化 datetime 对象为字符串
    
    Args:
        dt: datetime 对象
        fmt: 格式字符串，默认为 "YYYY-MM-DD HH:MM:SS"
    
    Returns:
        格式化后的时间字符串
    """
    return dt.strftime(fmt)


def format_date(dt: datetime) -> str:
    """
    格式化 datetime 对象为日期字符串（只保留日期部分）
    
    Args:
        dt: datetime 对象
    
    Returns:
        格式化后的日期字符串，格式为 "YYYY-MM-DD"
    """
    return dt.strftime("%Y-%m-%d")


def format_time(dt: datetime) -> str:
    """
    格式化 datetime 对象为时间字符串（只保留时间部分）
    
    Args:
        dt: datetime 对象
    
    Returns:
        格式化后的时间字符串，格式为 "HH:MM:SS"
    """
    return dt.strftime("%H:%M:%S")


def parse_datetime(datetime_str: str, fmt: str = "%Y-%m-%d %H:%M:%S") -> datetime:
    """
    将字符串解析为 datetime 对象
    
    Args:
        datetime_str: 时间字符串
        fmt: 格式字符串，默认为 "YYYY-MM-DD HH:MM:SS"
    
    Returns:
        datetime 对象
    
    Raises:
        ValueError: 如果字符串格式不正确
    """
    return datetime.strptime(datetime_str, fmt)


def is_early_bird(submit_time: datetime, cutoff_time_str: Optional[str] = None) -> bool:
    """
    判断提交时间是否属于早起打卡
    
    Args:
        submit_time: 提交时间（datetime 对象）
        cutoff_time_str: 截止时间字符串（格式："HH:MM"），可选，默认使用 config.EARLY_BIRD_CUTOFF_TIME
    
    Returns:
        True 表示是早起打卡，False 表示不是
    """
    cutoff = cutoff_time_str or config.EARLY_BIRD_CUTOFF_TIME
    
    # 解析截止时间
    hour, minute = map(int, cutoff.split(':'))
    cutoff_time = time(hour, minute)
    
    # 比较提交时间的时间部分
    submit_time_only = submit_time.time()
    
    return submit_time_only <= cutoff_time


def parse_feishu_timestamp(timestamp_ms: int) -> datetime:
    """
    将飞书 API 返回的时间戳（毫秒）转换为 datetime 对象
    
    Args:
        timestamp_ms: 飞书时间戳（毫秒）
    
    Returns:
        datetime 对象
    """
    return datetime.fromtimestamp(timestamp_ms / 1000.0)


def datetime_to_feishu_timestamp(dt: datetime) -> int:
    """
    将 datetime 对象转换为飞书时间戳（毫秒）
    
    Args:
        dt: datetime 对象
    
    Returns:
        飞书时间戳（毫秒）
    """
    return int(dt.timestamp() * 1000)


def safe_get_field(record: dict, field_name: str, default=None):
    """
    安全地从飞书记录的 fields 字段中获取值
    
    Args:
        record: 飞书 API 返回的记录字典
        field_name: 字段名称
        default: 默认值（如果字段不存在或为空）
    
    Returns:
        字段值或默认值
    """
    try:
        fields = record.get('fields', {})
        value = fields.get(field_name)
        
        # 如果值为 None 或空字符串，返回默认值
        if value is None or value == '':
            return default
        
        return value
    except (KeyError, AttributeError):
        return default


def clean_log_file(log_file: Optional[str] = None, max_size_mb: int = 10):
    """
    清理日志文件（如果文件过大）
    
    Args:
        log_file: 日志文件路径，默认使用 config.LOG_FILE
        max_size_mb: 最大文件大小（MB），超过此大小则清空文件
    """
    file_path = log_file or config.LOG_FILE
    
    if not os.path.exists(file_path):
        return
    
    # 获取文件大小（字节）
    file_size = os.path.getsize(file_path)
    max_size_bytes = max_size_mb * 1024 * 1024
    
    # 如果文件过大，清空文件
    if file_size > max_size_bytes:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(f"# 日志文件已于 {datetime.now()} 清空（文件过大）\n")


# 初始化全局 logger（供其他模块直接导入使用）
logger = setup_logging()


if __name__ == "__main__":
    # 测试代码
    print("测试 utils.py 模块")
    print("=" * 60)
    
    # 测试日志功能
    logger.info("这是一条 INFO 日志")
    logger.warning("这是一条 WARNING 日志")
    logger.error("这是一条 ERROR 日志")
    
    # 测试时间格式化
    now = datetime.now()
    print(f"\n当前时间: {format_datetime(now)}")
    print(f"当前日期: {format_date(now)}")
    print(f"当前时刻: {format_time(now)}")
    
    # 测试早起判断
    early_time = datetime.strptime("2024-11-17 07:30:00", "%Y-%m-%d %H:%M:%S")
    late_time = datetime.strptime("2024-11-17 08:00:00", "%Y-%m-%d %H:%M:%S")
    print(f"\n07:30 是否早起: {is_early_bird(early_time)}")
    print(f"08:00 是否早起: {is_early_bird(late_time)}")
    
    print("\n✓ utils.py 模块测试完成")

