# 模块开发文档 02：utils.py 工具模块

**模块名称：** utils.py  
**开发日期：** 2025年11月17日  
**开发状态：** ✅ 已完成并测试通过  

---

## 1. 模块概述

`utils.py` 是系统的工具模块，提供通用的辅助函数，包括日志系统、时间处理、数据安全访问等功能。该模块为其他模块提供基础服务支持。

### 1.1 设计目标

- **统一日志管理**：提供全局统一的日志记录器，支持控制台和文件双输出
- **时间处理工具**：提供多种时间格式化和解析函数，简化时间相关操作
- **业务逻辑支持**：提供早起打卡判断等业务相关的工具函数
- **数据安全访问**：提供安全的字段获取函数，避免 KeyError 和 None 值问题

---

## 2. 核心功能详解

### 2.1 日志系统

#### `setup_logging(log_level=None, log_file=None)`

配置并返回日志记录器。

**参数：**
- `log_level` (str, 可选): 日志级别，默认使用 `config.LOG_LEVEL`
- `log_file` (str, 可选): 日志文件路径，默认使用 `config.LOG_FILE`

**返回：**
- `logging.Logger`: 配置好的日志记录器

**特性：**
- ✅ 同时输出到控制台和文件
- ✅ 支持中文字符（UTF-8 编码）
- ✅ 避免重复添加 handler
- ✅ 使用 config 中的格式配置

**使用示例：**
```python
from utils import logger

logger.info("这是一条信息日志")
logger.warning("这是一条警告日志")
logger.error("这是一条错误日志")
```

#### 全局 logger 对象

模块自动初始化了一个全局 logger，可以直接导入使用：
```python
from utils import logger
logger.info("直接使用全局 logger")
```

---

### 2.2 时间格式化函数

#### `format_datetime(dt, fmt="%Y-%m-%d %H:%M:%S")`

将 datetime 对象格式化为完整的日期时间字符串。

**参数：**
- `dt` (datetime): datetime 对象
- `fmt` (str): 格式字符串

**返回：** str (格式化后的字符串)

**示例：**
```python
from datetime import datetime
dt = datetime(2024, 11, 17, 14, 30, 45)
result = format_datetime(dt)  # "2024-11-17 14:30:45"
```

#### `format_date(dt)`

将 datetime 对象格式化为日期字符串（只保留日期部分）。

**返回格式：** "YYYY-MM-DD"

**示例：**
```python
result = format_date(dt)  # "2024-11-17"
```

#### `format_time(dt)`

将 datetime 对象格式化为时间字符串（只保留时间部分）。

**返回格式：** "HH:MM:SS"

**示例：**
```python
result = format_time(dt)  # "14:30:45"
```

---

### 2.3 时间解析函数

#### `parse_datetime(datetime_str, fmt="%Y-%m-%d %H:%M:%S")`

将字符串解析为 datetime 对象。

**参数：**
- `datetime_str` (str): 时间字符串
- `fmt` (str): 格式字符串

**返回：** datetime 对象

**异常：** 如果字符串格式不正确，抛出 ValueError

**示例：**
```python
dt = parse_datetime("2024-11-17 08:30:00")
```

---

### 2.4 飞书时间戳转换函数

#### `parse_feishu_timestamp(timestamp_ms)`

将飞书 API 返回的时间戳（毫秒）转换为 datetime 对象。

**参数：**
- `timestamp_ms` (int): 飞书时间戳（毫秒）

**返回：** datetime 对象

**示例：**
```python
dt = parse_feishu_timestamp(1700200000000)
```

#### `datetime_to_feishu_timestamp(dt)`

将 datetime 对象转换为飞书时间戳（毫秒）。

**参数：**
- `dt` (datetime): datetime 对象

**返回：** int (飞书时间戳，毫秒)

**示例：**
```python
timestamp = datetime_to_feishu_timestamp(datetime.now())
```

---

### 2.5 业务逻辑函数

#### `is_early_bird(submit_time, cutoff_time_str=None)`

判断提交时间是否属于早起打卡。

**参数：**
- `submit_time` (datetime): 提交时间
- `cutoff_time_str` (str, 可选): 截止时间字符串（格式："HH:MM"），默认使用 `config.EARLY_BIRD_CUTOFF_TIME`

**返回：** bool (True 表示是早起打卡)

**判断规则：**
- 提交时间 ≤ 截止时间 → 是早起打卡
- 提交时间 > 截止时间 → 不是早起打卡

**示例：**
```python
early_time = datetime.strptime("2024-11-17 07:30:00", "%Y-%m-%d %H:%M:%S")
is_early = is_early_bird(early_time)  # True

late_time = datetime.strptime("2024-11-17 08:00:00", "%Y-%m-%d %H:%M:%S")
is_early = is_early_bird(late_time)  # False
```

---

### 2.6 数据安全访问函数

#### `safe_get_field(record, field_name, default=None)`

安全地从飞书记录的 fields 字段中获取值。

**参数：**
- `record` (dict): 飞书 API 返回的记录字典
- `field_name` (str): 字段名称
- `default`: 默认值（如果字段不存在或为空）

**返回：** 字段值或默认值

**特性：**
- ✅ 自动处理 KeyError
- ✅ 自动处理 None 值
- ✅ 空字符串返回默认值
- ✅ 值为 0 不会被当作空值

**示例：**
```python
record = {
    "fields": {
        "学号": "2021001",
        "姓名": "张三",
        "空字段": ""
    }
}

student_id = safe_get_field(record, "学号")  # "2021001"
missing = safe_get_field(record, "不存在", default="默认值")  # "默认值"
empty = safe_get_field(record, "空字段", default="默认值")  # "默认值"
```

---

### 2.7 日志文件管理函数

#### `clean_log_file(log_file=None, max_size_mb=10)`

清理日志文件（如果文件过大）。

**参数：**
- `log_file` (str, 可选): 日志文件路径，默认使用 `config.LOG_FILE`
- `max_size_mb` (int): 最大文件大小（MB），超过此大小则清空文件

**功能：**
- 检查日志文件大小
- 如果超过阈值，清空文件并记录清理时间

---

## 3. 测试结果

### 3.1 测试内容

| 测试项 | 测试结果 | 说明 |
|--------|----------|------|
| 日志功能 | ✅ 通过 | 日志同时输出到控制台和文件 |
| 时间格式化 | ✅ 通过 | format_datetime/date/time 正常工作 |
| 时间解析 | ✅ 通过 | parse_datetime 正常工作 |
| 早起打卡判断 | ✅ 通过 | 边界测试（07:40）通过 |
| 飞书时间戳转换 | ✅ 通过 | 毫秒级时间戳转换正常 |
| 安全字段获取 | ✅ 通过 | 处理空值、不存在字段、0 值等边界情况 |
| 日志文件清理 | ✅ 通过 | 函数正常运行 |

### 3.2 关键测试案例

**早起打卡边界测试：**
- ✅ 07:30 → True（早起）
- ✅ 07:40 → True（包含边界）
- ✅ 07:41 → False（不是早起）
- ✅ 20:00 → False（不是早起）

**安全字段获取测试：**
- ✅ 正常字段 → 返回值
- ✅ 值为 0 的字段 → 返回 0（不返回默认值）
- ✅ 空字符串字段 → 返回默认值
- ✅ 不存在的字段 → 返回默认值

---

## 4. 使用建议

### 4.1 导入方式

**推荐：导入全局 logger**
```python
from utils import logger

logger.info("使用全局 logger")
```

**或导入具体函数**
```python
from utils import format_date, is_early_bird

date_str = format_date(datetime.now())
```

### 4.2 最佳实践

1. **统一使用 utils.logger**
   - 所有模块应使用 utils.logger 而不是自己创建 logger
   - 确保日志格式和输出位置统一

2. **时间处理统一使用 utils 函数**
   - 不要在业务代码中直接使用 strftime/strptime
   - 使用 utils 提供的函数保持一致性

3. **安全访问飞书字段**
   - 访问飞书 API 返回的字段时，统一使用 `safe_get_field`
   - 避免因字段不存在导致程序崩溃

---

## 5. 依赖关系

### 5.1 依赖的模块
- ✅ `config.py` - 使用配置参数

### 5.2 被依赖的模块
- ✅ `feishu_api_client.py` - 使用 logger 和时间处理函数
- ✅ `data_processor.py` - 使用 logger、时间处理和早起判断函数
- ✅ `trigger_handler.py` - 使用 logger
- ✅ `main.py` - 使用 logger

---

## 6. 注意事项

1. **日志文件路径**
   - 日志文件默认保存在程序运行目录
   - 确保程序有写入权限

2. **时间戳精度**
   - 飞书时间戳使用毫秒级
   - Python datetime 默认使用秒级，转换时需要乘/除 1000

3. **早起判断边界**
   - 截止时间（07:40）被包含在早起范围内
   - 即 07:40:00 也算早起打卡

4. **safe_get_field 的特殊处理**
   - 值为 0 不会被当作空值
   - 空字符串会返回默认值
   - None 会返回默认值

---

## 7. 文件清单

**生成的文件：**
- ✅ `utils.py` - 工具模块源代码
- ✅ `chenguang_checkin.log` - 日志文件（运行时生成）

---

**模块状态：已完成 ✅**

