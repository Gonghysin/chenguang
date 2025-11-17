# 晨光打卡自动化系统

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
![GitHub Stars](https://img.shields.io/github/stars/yourusername/repo?style=social)

一个基于 Python 和飞书多维表格的自动化打卡积分管理系统。

> **⚠️ 安全提示**: 项目已采用 `.env` 文件管理敏感配置，请勿将包含真实凭证的 `.env` 文件提交到 Git！

---

## 🚀 快速开始

```bash
# 1. 克隆项目
git clone <repository_url>
cd 晨光打卡处理

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置环境
cp env.example .env
vim .env  # 填入真实配置

# 4. 测试配置
python main.py --query

# 5. 开始使用
python main.py --process-history  # 处理历史数据
./start_realtime.sh               # 或启动实时监听
```

📖 **详细设置**: 请查看 [设置指南](SETUP.md)

---

## 📋 项目简介

**晨光打卡自动化系统**旨在帮助学院管理学生早起打卡活动，自动化处理打卡记录、计算积分、生成汇总报表。系统与飞书多维表格深度集成，学生通过飞书表单提交打卡，系统自动处理并更新积分数据。

### 核心功能

- ✅ **自动积分计算**：根据打卡时间和项目自动计算得分
- ✅ **早起加分识别**：7:40 前打卡自动获得早起加分
- ✅ **项目去重处理**：同一天同一项目只计一次分
- ✅ **每日汇总统计**：自动生成学生每日得分汇总
- ✅ **累计总分计算**：实时更新学生累计总分
- ✅ **历史数据处理**：支持一次性处理历史打卡记录
- 🆕 **实时监听模式**：每30秒自动检查并处理新提交（**NEW!**）
- 🆕 **数据一致性监控**：每小时自动检查表格数据完整性并修复（**NEW!**）
- 🆕 **智能修复功能**：一键删除重复记录，无需清空数据（**NEW!**）
- 🆕 **打卡统计字段**：自动计算总打卡天数和连续打卡天数（**NEW!**）
- 🆕 **一键启动脚本**：服务器部署超简单，一行命令搞定（**NEW!**）

---

## 🏗️ 系统架构

```
┌─────────────────┐         ┌──────────────────────┐         ┌─────────────────┐
│                 │         │                      │         │                 │
│  飞书多维表格    │ <-----> │  Python 自动化服务器  │ <-----> │  飞书开放平台    │
│  (数据存储)     │         │  (核心业务逻辑)       │         │  (API 接口)     │
│                 │         │                      │         │                 │
└─────────────────┘         └──────────────────────┘         └─────────────────┘
        ↑                            │
        │ (提交表单)                 │ (处理数据)
        ↓                            ↓
┌─────────────────┐         ┌──────────────────────┐
│                 │         │                      │
│  学生用户        │         │  日志/监控系统       │
│                 │         │                      │
└─────────────────┘         └──────────────────────┘
```

### 五个核心表格

1. **活动项目库**：存储所有打卡项目及其基础分数
2. **原始打卡记录**：学生提交的原始打卡数据
3. **每日打卡明细**：去重后的每日项目打卡记录
4. **每日汇总表**：每个学生每天的总得分
5. **学生总分表**：学生的累计总分排名

---

## 📦 安装与配置

### 环境要求

- Python 3.8+
- requests 库
- 飞书开放平台应用（App ID 和 App Secret）
- 已配置好的飞书多维表格

### 安装步骤

1. **克隆或下载项目**

```bash
cd /path/to/your/project
```

2. **安装依赖**

```bash
# 如果使用 conda
conda activate theenv

# 或使用 pip
pip install -r requirements.txt
```

3. **配置飞书应用**

编辑 `config.py` 文件，填入您的飞书应用凭证（已配置）：

```python
APP_ID = "cli_a990c66f7634500b"
APP_SECRET = "T39dtd2pdaaFbEtSxq1B3bFsmxA7lN00"
BITABLE_APP_TOKEN = "ComQbP1Pma6uyfsEyescNHE2nGb"
```

4. **验证配置**

```bash
python config.py  # 应该无报错输出
```

---

## 🚀 快速开始

### ⭐ 方式1: 一键启动（推荐） 🆕

**最简单的启动方式！** 适合服务器部署，自动处理新提交 + 数据监控

```bash
# 1. 一键启动实时监听服务
./start_realtime.sh

# 就这么简单！系统会自动：
# ✅ 每30秒检查新打卡记录并处理
# ✅ 每1小时检查数据一致性并修复
# ✅ 后台运行，记录所有日志
# ✅ 支持 Ctrl+C 优雅停止

# 2. 查看运行状态
tail -f realtime.log                  # 查看主日志
tail -f process_history.log           # 查看处理历史
tail -f integrity_check.log           # 查看数据监控日志

# 3. 停止服务
./stop_realtime.sh
```

**配置选项**（在 `config.py` 中）：
```python
# 实时监听间隔（秒）
poll_interval = 30  # 默认30秒检查一次

# 数据一致性监控
ENABLE_INTEGRITY_MONITOR = True       # 启用监控
INTEGRITY_CHECK_INTERVAL = 3600       # 每小时检查一次
AUTO_FIX_INTEGRITY_ISSUES = True      # 自动修复问题
```

📖 **详细文档**：
- [完整使用手册](USER_MANUAL.md) - 所有功能的详细使用说明 ⭐
- [智能修复指南](SMART_FIX.md) - 不清空数据，一键修复重复记录 🆕
- [打卡统计说明](CHECKIN_STATS_GUIDE.md) - 总打卡天数和连续打卡天数 🆕
- [实时处理指南](REALTIME_GUIDE.md) - 实时监听的工作原理和配置
- [数据监控指南](MONITORING_GUIDE.md) - 数据一致性监控系统

---

### 方式2: 手动运行（开发/测试）

#### 查询和分析

```bash
# 查询表格统计
python main.py --query

# 分析数据质量
python main.py --analyze
```

#### 处理历史数据

```bash
# 模拟处理（只读不写）
python main.py --dry-run

# 实际处理历史数据
python main.py --process-history
```

#### 启动实时监听

```bash
# 默认30秒检查一次
python main.py --realtime

# 自定义检查间隔（10秒）
python main.py --realtime --poll-interval 10
```

#### 智能修复重复记录 🆕

```bash
# 一键智能修复（推荐！不清空数据，只删除重复）
python main.py --fix-duplicates
```

**这个功能会**：
- ✅ 检查每日明细表的重复项目记录
- ✅ 检查每日汇总表的重复记录
- ✅ 检查学生总分表的重复记录
- ✅ 保留最早的记录，删除重复的
- ✅ 飞书公式字段自动重新计算分数

**不会清空所有数据！** 详见 [智能修复指南](SMART_FIX.md)

#### 数据监控

```bash
# 手动运行一次数据一致性检查
python data_integrity_checker.py
```

---

### 测试各模块

```bash
# 测试配置模块
python test_config.py

# 测试工具模块
python test_utils.py

# 测试飞书 API 客户端
python test_feishu_api_client.py
```

---

## 📂 项目结构

```
晨光打卡处理/
├── README.md                           # 项目说明文档（本文件）
├── config.py                           # 配置模块
├── utils.py                            # 工具模块（日志、时间处理）
├── feishu_api_client.py               # 飞书 API 客户端模块
├── data_processor.py                  # 数据处理模块（开发中）
├── trigger_handler.py                 # 触发器处理模块（开发中）
├── main.py                            # 主程序入口（开发中）
├── test_feishu_api_client.py         # API 客户端测试脚本
├── chenguang_checkin.log              # 日志文件（自动生成）
├── "晨光打卡"收集表_收集表.csv         # 数据样例
├── doc/                               # 文档目录
│   ├── 项目需求文档.md                 # 详细需求文档
│   ├── 开发路径文档.md                 # 架构设计文档
│   ├── 模块开发文档_01_config.md      # config 模块文档
│   ├── 模块开发文档_02_utils.md       # utils 模块文档
│   └── 项目结构说明.md                 # 项目结构详细说明
└── requirements.txt                   # Python 依赖（待创建）
```

详细说明请查看 [项目结构说明文档](doc/项目结构说明.md)

---

## 🔧 配置说明

### 业务规则配置

在 `config.py` 中可以调整以下业务规则：

```python
# 早起打卡截止时间
EARLY_BIRD_CUTOFF_TIME = "07:40"

# 早起额外加分
EARLY_BIRD_BONUS_SCORE = 1

# API 调用配置
API_RETRY_TIMES = 3
API_TIMEOUT = 30
```

### 日志配置

```python
# 日志级别
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL

# 日志文件
LOG_FILE = "chenguang_checkin.log"
```

---

## 📖 核心业务逻辑

### 早起打卡判定

- **判定时间**：07:40（含）之前提交的任何打卡记录
- **加分规则**：每天每位学生只加一次，即使多次早起打卡
- **加分值**：配置文件中的 `EARLY_BIRD_BONUS_SCORE`（默认 1 分）

### 项目打卡去重

- **去重维度**：学号 + 日期 + 项目名称
- **去重逻辑**：同一学生在同一天完成同一项目，只计算一次基础分
- **示例**：张三在 11 月 17 日上午和晚上都打卡"跑步"，只计一次跑步的基础分

### 积分计算公式

```
当日总分 = 当日早起加分 + 当日基础项目总分

其中：
- 当日早起加分 = 是否有早起打卡 ? EARLY_BIRD_BONUS_SCORE : 0
- 当日基础项目总分 = Σ(当日所有独特项目的基础分)

学生累计总分 = Σ(所有日期的当日总分)
```

---

## 🔍 数据流程

### 完整处理流程

1. **学生提交表单** → 飞书"原始打卡记录"表新增数据
2. **系统接收数据** → 通过 Webhook 或定时拉取获取新记录
3. **数据解析** → 提取学号、姓名、打卡项目、提交时间
4. **早起判定** → 判断是否为早起打卡（≤ 07:40）
5. **项目去重** → 检查并创建"每日打卡明细"记录
6. **每日汇总** → 创建或更新"每日汇总表"记录
7. **总分更新** → 创建或更新"学生总分表"记录
8. **飞书自动计算** → 公式列自动计算最终得分

---

## 📊 监控与日志

### 日志文件

系统运行时会生成 `chenguang_checkin.log` 日志文件，记录所有关键操作：

- Token 获取和刷新
- API 调用结果
- 记录处理状态
- 错误和异常信息

### 日志查看

```bash
# 实时查看日志
tail -f chenguang_checkin.log

# 查看最近 100 行日志
tail -n 100 chenguang_checkin.log

# 搜索错误日志
grep ERROR chenguang_checkin.log
```

---

## ⚠️ 注意事项

1. **飞书应用权限**：确保飞书应用已获得多维表格的读写权限
2. **Token 过期处理**：系统自动处理 Token 刷新，无需手动干预
3. **网络稳定性**：建议部署在网络稳定的服务器上
4. **数据备份**：建议定期备份飞书多维表格数据
5. **字段名称匹配**：确保代码中的字段名称与飞书表格完全一致

---

## 🛠️ 开发状态

### 已完成模块 ✅

- [x] **config.py** - 配置模块
- [x] **utils.py** - 工具模块（日志、时间处理）
- [x] **feishu_api_client.py** - 飞书 API 客户端

### 开发中模块 🚧

- [ ] **data_processor.py** - 数据处理模块
- [ ] **trigger_handler.py** - 触发器处理模块
- [ ] **main.py** - 主程序模块

---

## 📚 文档索引

### 快速开始 🚀
- [设置指南](SETUP.md) - **5分钟快速开始**
- [项目结构说明](PROJECT_STRUCTURE.md) - 目录结构和文件说明

### 使用文档（推荐阅读）⭐
- [完整使用手册](USER_MANUAL.md) - **所有功能详细说明，从入门到精通**
- [智能修复指南](SMART_FIX.md) - 修复重复记录的完整流程
- [打卡统计说明](CHECKIN_STATS_GUIDE.md) - 打卡天数统计功能
- [统计批量更新](STATS_UPDATE_GUIDE.md) - 批量更新打卡统计
- [实时处理指南](REALTIME_GUIDE.md) - 实时监听模式使用指南
- [数据监控指南](MONITORING_GUIDE.md) - 数据一致性监控说明
- [紧急修复指南](URGENT_FIX.md) - 紧急问题排查与修复

### 开发文档
- [项目需求文档](doc/项目需求文档.md) - 完整的需求分析和功能规格
- [开发路径文档](doc/开发路径文档.md) - 系统架构和设计思路
- [项目结构说明](doc/项目结构说明.md) - 详细的项目结构说明
- [config 模块文档](doc/模块开发文档_01_config.md) - 配置模块详细说明
- [utils 模块文档](doc/模块开发文档_02_utils.md) - 工具模块详细说明

---

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

### 开发流程

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

---

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

---

## 👥 联系方式

- **项目负责人**：[您的名字]
- **技术支持**：[联系方式]
- **飞书文档**：https://ycnl20rzf3w0.feishu.cn/base/ComQbP1Pma6uyfsEyescNHE2nGb

---

## 🙏 致谢

感谢飞书开放平台提供的 API 支持。

---

**最后更新**：2025-11-17

