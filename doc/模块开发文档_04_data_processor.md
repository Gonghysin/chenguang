# 模块开发文档 04：data_processor.py 数据处理模块

**模块名称：** data_processor.py  
**开发日期：** 2025年11月17日  
**开发状态：** ✅ 已完成并测试通过  

---

## 1. 模块概述

`data_processor.py` 是系统的核心业务逻辑模块，负责处理原始打卡记录、实现项目去重、计算积分、更新多个表格。该模块实现了整个打卡系统最关键的数据处理流程。

### 1.1 设计目标

- **完整业务流程**：实现从原始记录到最终积分的完整处理流程
- **智能去重**：确保同一学生同一天同一项目只计一次分
- **早起判定**：自动判断并标记早起打卡
- **多表更新**：协调更新每日明细、每日汇总、学生总分三个表格
- **数据缓存**：缓存活动项目库，减少 API 调用
- **异常处理**：完善的错误处理和日志记录

---

## 2. 核心类设计

### 2.1 DataProcessor 类

主要的数据处理器类，封装所有业务逻辑。

#### 类属性

```python
class DataProcessor:
    client: FeishuAPIClient    # 飞书 API 客户端
    app_token: str             # 多维表格 App Token
    project_cache: dict        # 项目库缓存 {项目名: 分值}
```

#### 初始化

```python
def __init__(self):
    """
    初始化数据处理器
    - 获取飞书 API 客户端
    - 初始化项目缓存为 None
    """
```

---

## 3. 核心功能详解

### 3.1 项目库管理

#### `_load_project_cache() -> dict`

加载活动项目库到内存缓存。

**返回**：
- `dict`: {项目名称: 分值}

**特性**：
- ✅ 首次调用时从飞书加载
- ✅ 后续调用使用缓存
- ✅ 减少 API 调用次数
- ✅ 提高处理性能

**示例**：
```python
processor = DataProcessor()
project_cache = processor._load_project_cache()
# {'跑步': 1, '早读': 1, ...}
```

---

#### `get_project_score(project_name: str) -> int`

获取项目的基础分值。

**参数**：
- `project_name` (str): 项目名称

**返回**：
- `int`: 项目分值，如果项目不存在返回 0

**示例**：
```python
score = processor.get_project_score("跑步")
# 1
```

---

### 3.2 原始记录处理

#### `process_raw_record(raw_record: Dict) -> Dict`

处理一条原始打卡记录（核心方法）。

**参数**：
- `raw_record` (dict): 原始打卡记录（飞书 API 返回的格式）

**返回**：
```python
{
    "success": True/False,
    "record_id": "recXXXX",
    "student_id": "2021001",
    "checkin_date": "2024-11-17",
    "is_early": True/False,
    "processed_projects": [...]
}
```

**处理流程**：

1. **数据提取**
   - 提取学号、姓名、打卡项目、提交时间
   - 处理飞书多选字段的特殊格式
   
2. **数据验证**
   - 检查必填字段（学号、打卡项目）
   - 缺少必填字段则跳过处理
   
3. **时间处理**
   - 解析提交时间（毫秒时间戳）
   - 获取打卡日期（YYYY-MM-DD）
   - 判断是否早起打卡（≤ 07:40）
   
4. **项目处理**
   - 循环处理每个打卡项目
   - 调用 `_process_single_project` 处理单个项目
   
5. **更新汇总**
   - 调用 `_update_daily_summary` 更新每日汇总
   - 调用 `_update_student_total` 更新学生总分
   
6. **返回结果**
   - 返回处理结果和详细信息

**飞书多选字段处理**：

原始打卡记录中的"打卡项目"字段可能有多种格式：

```python
# 格式 1：对象列表（飞书关联字段）
[
    {'text': '跑步', 'record_ids': [...], ...},
    {'text': '早读', 'record_ids': [...], ...}
]

# 格式 2：简单文本列表
['跑步', '早读']

# 格式 3：单个文本
'跑步'
```

处理器会自动识别并转换为统一的列表格式。

---

### 3.3 项目去重处理

#### `_process_single_project(...) -> Dict`

处理单个打卡项目（实现去重逻辑）。

**参数**：
- `student_id` (str): 学号
- `student_name` (str): 姓名
- `checkin_date` (str): 打卡日期
- `project_name` (str): 项目名称
- `is_early` (bool): 是否早起打卡

**返回**：
```python
{
    "project": "跑步",
    "success": True,
    "action": "created" / "skipped",
    "score": 1,
    "record_id": "recXXXX"
}
```

**处理流程**：

1. **去重检查**
   - 调用 `_check_daily_detail_exists` 检查记录是否已存在
   - 检查维度：学号 + 日期 + 项目名称
   
2. **记录已存在**
   - 跳过处理，返回 skipped
   - 避免重复计分
   
3. **记录不存在**
   - 获取项目分值
   - 创建每日打卡明细记录
   - 返回 created

**去重规则**：

同一学生（学号）在同一天（日期）完成同一项目（项目名），只计算一次基础分。

**示例场景**：
```
张三 11月17日 07:30 提交打卡：跑步
张三 11月17日 18:00 提交打卡：跑步

结果：只在每日打卡明细中创建一条"跑步"记录
```

---

#### `_check_daily_detail_exists(...) -> bool`

检查每日打卡明细是否已存在。

**参数**：
- `student_id` (str): 学号
- `checkin_date` (str): 打卡日期
- `project_name` (str): 项目名称

**返回**：
- `bool`: 存在返回 True，不存在返回 False

**实现方式**：
- 获取每日打卡明细表的所有记录
- 遍历检查是否有匹配的记录
- 三个字段完全匹配才算存在

**优化建议**：
如果数据量很大，可以考虑：
1. 使用飞书 API 的筛选功能
2. 只获取当天或该学生的记录
3. 使用本地缓存加速查询

---

### 3.4 每日汇总更新

#### `_update_daily_summary(...)`

创建或更新每日汇总表记录。

**参数**：
- `student_id` (str): 学号
- `student_name` (str): 姓名
- `checkin_date` (str): 打卡日期
- `is_early` (bool): 是否有早起打卡

**处理流程**：

1. **查找现有记录**
   - 根据学号 + 日期查找汇总记录
   
2. **记录已存在**
   - 检查早起状态
   - 如果本次是早起且之前没记录，则更新为 True
   - 其他字段由飞书公式自动计算
   
3. **记录不存在**
   - 创建新的汇总记录
   - 设置学号、姓名、日期、早起状态

**早起状态更新规则**：
- 早起状态一旦设置为 True，不会改回 False
- 即使学生当天既有早起打卡，又有非早起打卡，早起状态仍为 True

---

### 3.5 学生总分更新

#### `_update_student_total(...)`

创建学生总分表记录（如果不存在）。

**参数**：
- `student_id` (str): 学号
- `student_name` (str): 姓名

**处理流程**：

1. **查找学生记录**
   - 根据学号查找学生总分记录
   
2. **记录已存在**
   - 无需操作（累计总分由飞书公式自动计算）
   
3. **记录不存在**
   - 创建新的学生记录
   - 设置学号、姓名
   - 累计总分字段为查找带回字段，自动汇总

**说明**：
- 累计总分由飞书表格的公式字段自动计算
- 本方法只负责确保学生记录存在
- 实际积分计算在飞书端完成

---

### 3.6 历史数据处理

#### `process_all_raw_records() -> Dict`

处理所有原始打卡记录（用于历史数据处理）。

**返回**：
```python
{
    "total": 100,      # 总记录数
    "success": 95,     # 成功处理数
    "failed": 3,       # 失败数
    "skipped": 2       # 跳过数
}
```

**处理流程**：

1. **获取所有原始记录**
   - 调用 `list_all_records` 获取所有记录
   
2. **逐条处理**
   - 循环调用 `process_raw_record` 处理每条记录
   - 显示处理进度
   
3. **统计结果**
   - 统计成功、失败、跳过的数量
   - 返回汇总信息

**使用场景**：
- 首次部署时处理历史数据
- 数据迁移
- 批量补录数据

**示例**：
```python
processor = get_data_processor()
result = processor.process_all_raw_records()
print(f"处理完成：成功 {result['success']} 条")
```

---

### 3.7 单例模式

#### `get_data_processor() -> DataProcessor`

获取全局数据处理器实例（单例模式）。

**返回**：
- `DataProcessor`: 全局唯一的处理器实例

**优势**：
- ✅ 共享项目库缓存
- ✅ 避免重复初始化
- ✅ 减少内存占用

**推荐用法**：
```python
from data_processor import get_data_processor

# 在任何地方获取处理器
processor = get_data_processor()
```

---

## 4. 业务规则实现

### 4.1 积分计算规则

```
当日总分 = 当日早起加分 + 当日基础项目总分

其中：
- 当日早起加分 = 是否有早起打卡 ? EARLY_BIRD_BONUS_SCORE : 0
- 当日基础项目总分 = Σ(当日所有独特项目的基础分)

学生累计总分 = Σ(所有日期的当日总分)
```

**实现位置**：
- 早起加分：在每日汇总表中记录"是否有早起打卡记录"
- 项目总分：通过每日打卡明细的去重实现
- 当日总分：飞书公式字段自动计算
- 累计总分：飞书查找带回字段自动汇总

### 4.2 去重逻辑实现

**去重维度**：学号 + 日期 + 项目名称

**去重方式**：
1. 在创建每日打卡明细前，先调用 `_check_daily_detail_exists` 检查
2. 如果已存在相同记录，跳过创建
3. 只有首次打卡会创建明细记录

**效果**：
- 防止同一项目重复计分
- 保证数据一致性
- 符合业务需求

### 4.3 早起判定逻辑

**判定时间**：07:40（含）之前

**判定方法**：
- 使用 `utils.is_early_bird(submit_time)` 判断
- 只看提交时间，不看日期

**早起加分规则**：
- 每天每位学生只加一次
- 即使多次早起打卡，早起加分也只计一次
- 早起状态在每日汇总表中记录

---

## 5. 数据流程图

```
原始打卡记录
      ↓
[process_raw_record]
      ↓
  提取字段值
      ↓
  判断早起 ────────────────┐
      ↓                    │
循环处理每个项目            │
      ↓                    │
[_process_single_project]  │
      ↓                    │
检查是否已存在 ─→ 已存在 → 跳过
      ↓                    │
    不存在                 │
      ↓                    │
获取项目分值               │
      ↓                    │
创建每日打卡明细           │
      ↓                    │
  项目处理完成             │
      ↓                    │
[_update_daily_summary]←──┘
      ↓
查找每日汇总记录
      ↓
存在 → 更新早起状态
不存在 → 创建新记录
      ↓
[_update_student_total]
      ↓
查找学生总分记录
      ↓
不存在 → 创建新记录
      ↓
  处理完成
```

---

## 6. 测试结果

### 6.1 基础功能测试

✅ **项目库缓存测试**
- 成功加载 5 个项目
- 缓存机制正常工作

✅ **获取项目分值测试**
- 已存在项目返回正确分值
- 不存在项目返回 0 分

✅ **去重检查测试**
- 不存在的记录返回 False

✅ **单例模式测试**
- 两次获取返回同一实例

✅ **数据完整性测试**
- 所有 5 个表格均可访问

### 6.2 实际数据测试

✅ **原始记录解析测试**
- 成功解析飞书多选字段格式
- 正确提取学号、姓名、项目列表

**测试记录示例**：
```
学号: U202514061
姓名: 梁子恒
项目: [{'text': '至少学习20个新单词', ...}]
解析后: ['至少学习20个新单词']
```

---

## 7. 使用示例

### 7.1 处理单条记录

```python
from data_processor import get_data_processor
from feishu_api_client import get_feishu_client
import config

processor = get_data_processor()
client = get_feishu_client()

# 获取一条原始打卡记录
records = client.list_records(
    config.BITABLE_APP_TOKEN,
    config.TABLE_IDS["原始打卡记录"],
    page_size=1
)

if records['items']:
    record = records['items'][0]
    result = processor.process_raw_record(record)
    
    if result['success']:
        print(f"处理成功: {result['student_id']}")
        print(f"打卡日期: {result['checkin_date']}")
        print(f"早起打卡: {result['is_early']}")
    else:
        print(f"处理失败: {result.get('reason')}")
```

### 7.2 处理历史数据

```python
from data_processor import get_data_processor

processor = get_data_processor()

# 处理所有历史记录
result = processor.process_all_raw_records()

print(f"总记录数: {result['total']}")
print(f"成功处理: {result['success']}")
print(f"失败数量: {result['failed']}")
print(f"跳过数量: {result['skipped']}")
```

### 7.3 查询项目分值

```python
from data_processor import get_data_processor

processor = get_data_processor()

# 查询项目分值
score = processor.get_project_score("跑步")
print(f"跑步项目的分值: {score}")

# 查看所有项目
project_cache = processor._load_project_cache()
for name, score in project_cache.items():
    print(f"{name}: {score} 分")
```

---

## 8. 错误处理

### 8.1 数据验证错误

**场景**：记录缺少必填字段

**处理**：
- 记录警告日志
- 跳过该记录
- 返回失败结果 `{"success": False, "reason": "缺少学号"}`

### 8.2 API 调用错误

**场景**：飞书 API 调用失败

**处理**：
- feishu_api_client 自动重试
- 记录错误日志
- 向上抛出异常

### 8.3 业务逻辑错误

**场景**：处理单个项目时出错

**处理**：
- 捕获异常
- 记录错误日志
- 继续处理其他项目
- 在结果中标记失败

---

## 9. 性能优化

### 9.1 项目库缓存

**优化点**：将活动项目库加载到内存

**效果**：
- 避免每次处理都查询飞书 API
- 减少 API 调用次数
- 显著提升处理速度

### 9.2 批量处理建议

对于大量历史数据的处理：

```python
# 可以考虑分批处理
def process_in_batches(batch_size=100):
    processor = get_data_processor()
    client = get_feishu_client()
    
    page_token = None
    processed = 0
    
    while True:
        # 分页获取
        result = client.list_records(
            app_token, 
            table_id, 
            page_size=batch_size,
            page_token=page_token
        )
        
        # 处理当前批次
        for record in result['items']:
            processor.process_raw_record(record)
            processed += 1
            
            if processed % 10 == 0:
                print(f"已处理 {processed} 条记录")
        
        if not result['has_more']:
            break
            
        page_token = result['page_token']
```

---

## 10. 注意事项

### 10.1 飞书字段格式

**多选关联字段**：
- 飞书返回的格式是对象列表
- 需要从对象中提取 `text` 或 `name` 字段
- 处理器已自动处理这种格式

**日期时间字段**：
- 飞书使用毫秒时间戳
- 需要使用 `parse_feishu_timestamp` 转换

### 10.2 去重检查性能

**当前实现**：
- 每次检查都获取所有记录
- 适合数据量不大的情况（< 10000 条）

**优化方向**：
- 使用飞书 API 的筛选功能
- 建立本地缓存索引
- 只查询相关日期的记录

### 10.3 数据一致性

**重要提示**：
- 不要手动修改每日打卡明细表
- 不要手动删除已处理的原始记录
- 项目库修改后需要清空缓存（重启程序）

### 10.4 幂等性

**当前实现**：
- `process_raw_record` 具有幂等性
- 重复处理同一条记录不会重复计分
- 去重机制确保数据一致性

---

## 11. 依赖关系

### 11.1 依赖的模块

- ✅ `config.py` - 使用表格配置和业务规则
- ✅ `utils.py` - 使用日志、时间处理、早起判断
- ✅ `feishu_api_client.py` - 使用飞书 API 客户端

### 11.2 被依赖的模块

- ✅ `trigger_handler.py` - 调用处理器处理新记录
- ✅ `main.py` - 调用处理器处理历史数据

---

## 12. 文件清单

**生成的文件：**
- ✅ `data_processor.py` - 数据处理器源代码（约 450 行）

---

## 13. 后续改进计划

- [ ] 优化去重检查性能（使用飞书筛选 API）
- [ ] 添加数据校验规则（如学号格式检查）
- [ ] 支持批量处理的进度保存和断点续传
- [ ] 添加数据统计功能（如每日打卡人数、项目分布等）
- [ ] 支持更多的业务规则配置

---

**模块状态：已完成 ✅**

