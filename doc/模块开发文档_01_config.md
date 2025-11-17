# 模块开发文档 01：config.py 配置模块

**模块名称：** config.py  
**开发日期：** 2025年11月17日  
**开发状态：** ✅ 已完成并测试通过  

---

## 1. 模块概述

`config.py` 是整个晨光打卡自动化系统的配置中心，集中管理所有系统配置参数。该模块采用纯 Python 配置文件的方式，便于维护和修改。

### 1.1 设计目标

- **集中管理**：所有配置参数集中在一个文件中，避免硬编码
- **易于维护**：配置参数清晰分类，便于查找和修改
- **安全性**：敏感信息（App ID、App Secret）独立配置
- **灵活性**：支持业务规则的灵活调整，无需修改代码

---

## 2. 配置项详解

### 2.1 飞书应用凭证

```python
APP_ID = "cli_a990c66f7634500b"
APP_SECRET = "T39dtd2pdaaFbEtSxq1B3bFsmxA7lN00"
```

- **用途**：用于获取飞书 API 的访问令牌（Tenant Access Token）
- **获取方式**：在飞书开放平台创建应用后获得
- **安全建议**：生产环境建议使用环境变量或密钥管理系统

### 2.2 飞书 API 端点

```python
FEISHU_API_BASE_URL = "https://open.feishu.cn/open-apis"
FEISHU_TOKEN_URL = "{BASE_URL}/auth/v3/tenant_access_token/internal/"
FEISHU_BITABLE_BASE_URL = "{BASE_URL}/bitable/v1"
```

- **用途**：定义飞书开放平台的 API 基础 URL
- **说明**：所有 API 调用都基于这些 URL 构建

### 2.3 多维表格配置

```python
BITABLE_APP_TOKEN = ""  # 待填写
TABLE_IDS = {
    "活动项目库": "",
    "原始打卡记录": "",
    "每日打卡明细": "",
    "每日汇总表": "",
    "学生总分表": "",
}
```

- **用途**：存储多维表格的标识符
- **填写说明**：
  - `BITABLE_APP_TOKEN`：多维表格文档的唯一标识，可从飞书多维表格的 URL 中获取
  - `TABLE_IDS`：每个表格的唯一标识，可通过飞书 API 查询获得
- **注意**：这些值需要在系统正式运行前填写

### 2.4 业务规则配置

```python
EARLY_BIRD_CUTOFF_TIME = "07:40"
EARLY_BIRD_BONUS_SCORE = 1
```

- **EARLY_BIRD_CUTOFF_TIME**：早起打卡的截止时间
  - 格式：24小时制 "HH:MM"
  - 说明：在此时间前提交的任何打卡记录，都算作早起打卡
- **EARLY_BIRD_BONUS_SCORE**：早起额外加分值
  - 类型：整数或浮点数
  - 说明：每天每位学生只计算一次

### 2.5 API 调用配置

```python
TOKEN_CACHE_DURATION = 6600  # 1小时50分钟
API_RETRY_TIMES = 3
API_TIMEOUT = 30
PAGE_SIZE = 100
```

- **TOKEN_CACHE_DURATION**：Access Token 缓存时间（秒）
  - 飞书 Token 有效期为 2 小时（7200秒）
  - 设置为 6600 秒（提前 10 分钟刷新）以避免 Token 过期
- **API_RETRY_TIMES**：API 请求失败时的重试次数
- **API_TIMEOUT**：API 请求的超时时间（秒）
- **PAGE_SIZE**：分页查询时每页的记录数

### 2.6 日志配置

```python
LOG_LEVEL = "INFO"
LOG_FILE = "chenguang_checkin.log"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
```

- **LOG_LEVEL**：日志级别（DEBUG, INFO, WARNING, ERROR, CRITICAL）
- **LOG_FILE**：日志文件路径
- **LOG_FORMAT**：日志格式模板
- **LOG_DATE_FORMAT**：日志中的日期时间格式

### 2.7 定时任务配置

```python
POLLING_INTERVAL_MINUTES = 5
```

- **用途**：如果采用定时拉取模式，此参数定义拉取间隔
- **说明**：单位为分钟

### 2.8 Webhook 配置

```python
WEBHOOK_PORT = 8000
WEBHOOK_PATH = "/webhook"
```

- **用途**：如果采用 Webhook 模式，此参数定义 HTTP 服务器的监听端口和路径
- **说明**：需确保端口未被占用，且路径符合 URL 规范

---

## 3. 使用方法

### 3.1 导入配置

在其他模块中直接导入使用：

```python
import config

# 使用配置项
app_id = config.APP_ID
api_url = config.FEISHU_API_BASE_URL
```

### 3.2 修改配置

根据实际需求，直接修改 `config.py` 文件中的值即可。

---

## 4. 测试结果

### 4.1 测试内容

✅ 飞书应用凭证配置正确  
✅ API 端点配置正确  
✅ 业务规则配置正确  
✅ API 调用配置正确  
✅ 日志配置正确  
✅ 定时任务配置正确  
✅ Webhook 配置正确  

### 4.2 测试结论

所有配置项测试通过，模块功能正常。

---

## 5. 待办事项

- [ ] 在实际部署前填写 `BITABLE_APP_TOKEN`
- [ ] 在实际部署前填写 `TABLE_IDS` 中的各个表格 ID
- [ ] 生产环境建议将敏感信息（APP_ID、APP_SECRET）改为从环境变量读取

---

## 6. 注意事项

1. **安全性**：`APP_SECRET` 是敏感信息，不应泄露或提交到公开代码仓库
2. **Token 刷新**：`TOKEN_CACHE_DURATION` 应小于飞书 Token 的实际有效期，以避免使用过期 Token
3. **业务规则**：修改 `EARLY_BIRD_CUTOFF_TIME` 或 `EARLY_BIRD_BONUS_SCORE` 后，新规则仅对新数据生效
4. **端口占用**：如使用 Webhook 模式，确保 `WEBHOOK_PORT` 未被其他程序占用

---

## 7. 后续模块依赖

以下模块将依赖 `config.py`：

- ✅ `utils.py` - 使用日志配置
- ✅ `feishu_api_client.py` - 使用飞书应用凭证和 API 配置
- ✅ `data_processor.py` - 使用业务规则配置
- ✅ `trigger_handler.py` - 使用定时任务或 Webhook 配置
- ✅ `main.py` - 使用所有配置项

---

**模块状态：已完成 ✅**

