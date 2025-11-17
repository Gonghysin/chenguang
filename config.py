"""
配置模块 (config.py)
存储系统所有配置参数
从 .env 文件加载敏感信息
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# 加载 .env 文件
env_path = Path(__file__).parent / '.env'
load_dotenv(dotenv_path=env_path)

# ==================== 飞书应用凭证 ====================
# 从环境变量读取（敏感信息不再硬编码）
APP_ID = os.getenv('APP_ID')
APP_SECRET = os.getenv('APP_SECRET')

# 验证必需的环境变量
if not APP_ID or not APP_SECRET:
    raise ValueError(
        "缺少必需的环境变量！\n"
        "请确保:\n"
        "1. 项目根目录存在 .env 文件\n"
        "2. .env 文件中包含 APP_ID 和 APP_SECRET\n"
        "3. 如果没有 .env 文件，请复制 env.example 为 .env 并填入真实值"
    )

# ==================== 飞书 API 端点 ====================
# 飞书开放平台 API 基础 URL
FEISHU_API_BASE_URL = "https://open.feishu.cn/open-apis"

# 获取 Tenant Access Token 的 URL
FEISHU_TOKEN_URL = f"{FEISHU_API_BASE_URL}/auth/v3/tenant_access_token/internal/"

# 多维表格 API URL 模板
FEISHU_BITABLE_BASE_URL = f"{FEISHU_API_BASE_URL}/bitable/v1"

# ==================== 多维表格配置 ====================
# 多维表格的 App Token (Base ID)
BITABLE_APP_TOKEN = os.getenv('BITABLE_APP_TOKEN')

if not BITABLE_APP_TOKEN:
    raise ValueError(
        "缺少 BITABLE_APP_TOKEN 环境变量！\n"
        "请在 .env 文件中添加 BITABLE_APP_TOKEN"
    )

# 各个表格的 Table ID（从环境变量读取）
TABLE_IDS = {
    "活动项目库": os.getenv('TABLE_ID_PROJECT_LIBRARY', 'tblJqRglC2pGX8mK'),
    "原始打卡记录": os.getenv('TABLE_ID_RAW_RECORDS', 'tbl6dA8Qnny5aGWB'),
    "每日打卡明细": os.getenv('TABLE_ID_DAILY_DETAILS', 'tbl13p4Vcm1SlVrJ'),
    "每日汇总表": os.getenv('TABLE_ID_DAILY_SUMMARY', 'tblQZnGfzhbeKh8u'),
    "学生总分表": os.getenv('TABLE_ID_STUDENT_TOTAL', 'tblclTVdt7t2R1gH'),
}

# ==================== 业务规则配置 ====================
# 早起打卡的截止时间（24小时制，格式："HH:MM"）
EARLY_BIRD_CUTOFF_TIME = "07:40"

# 早起额外加分值
EARLY_BIRD_BONUS_SCORE = 1  # 可根据实际需求调整

# ==================== API 调用配置 ====================
# Access Token 缓存时间（秒），飞书 Token 有效期为 2 小时（7200秒）
# 我们提前 10 分钟刷新，即 7200 - 600 = 6600 秒
TOKEN_CACHE_DURATION = 6600

# API 请求重试次数
API_RETRY_TIMES = 3

# API 请求超时时间（秒）
API_TIMEOUT = 30

# 分页查询每页记录数
PAGE_SIZE = 100

# ==================== 日志配置 ====================
# 日志级别：DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_LEVEL = "INFO"

# 日志文件路径
LOG_FILE = "chenguang_checkin.log"

# 日志格式
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# 日志日期格式
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# ==================== 定时任务配置 ====================
# 定时拉取间隔（分钟）- 如果使用定时拉取模式
POLLING_INTERVAL_MINUTES = 5

# ==================== Webhook 配置 ====================
# Webhook 服务器监听端口
WEBHOOK_PORT = 8000

# Webhook 接口路径
WEBHOOK_PATH = "/webhook"

# ==================== 数据一致性监控配置 ====================
# 是否启用数据一致性监控（每小时自动检查表格数据完整性）
ENABLE_INTEGRITY_MONITOR = True

# 监控检查间隔（秒），默认1小时 = 3600秒
INTEGRITY_CHECK_INTERVAL = 3600

# 是否自动修复发现的问题（False则仅报告，不修复）
AUTO_FIX_INTEGRITY_ISSUES = True

# 监控检查项配置
INTEGRITY_CHECKS = {
    # 每日汇总表：每个学生每天只应该有1条记录
    "daily_summary_duplicates": True,
    
    # 学生总分表：每个学生只应该有1条记录
    "student_total_duplicates": True,
    
    # 每日明细表：不应该出现项目为空的条目
    "detail_empty_project": True,
    
    # 每日明细表：不应该出现学号为空的条目
    "detail_empty_student": True,
    
    # 孤儿记录检查：明细表中的原始记录关联是否有效
    "orphan_records": False,  # 暂时关闭，检查开销较大
    
    # 每日明细表：同一学生同一天同一项目重复检查（关键修复！）
    "detail_duplicate_projects": True,
}

# 监控日志文件
INTEGRITY_LOG_FILE = "integrity_check.log"

# 飞书API速率限制（参考文档）
# QPS: 每秒最多10次请求
# QPM: 每分钟最多1000次请求
FEISHU_API_QPS_LIMIT = 10
FEISHU_API_QPM_LIMIT = 1000

