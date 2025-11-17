# 📖 晨光打卡系统 - 完整使用手册

**版本**: v2.2  
**更新时间**: 2025-11-17

---

## 📋 目录

1. [快速开始](#快速开始)
2. [所有命令列表](#所有命令列表)
3. [常见使用场景](#常见使用场景)
4. [功能详解](#功能详解)
5. [配置说明](#配置说明)
6. [故障排查](#故障排查)
7. [最佳实践](#最佳实践)

---

## 🚀 快速开始

### 首次使用（3步）

```bash
# Step 1: 安装依赖
pip install -r requirements.txt

# Step 2: 配置飞书应用（编辑 config.py）
vim config.py  # 填入 APP_ID, APP_SECRET, BITABLE_APP_TOKEN

# Step 3: 处理历史数据
python main.py --process-history
```

### 日常使用（推荐）

```bash
# 一键启动实时监听（自动处理新提交 + 数据监控）
./start_realtime.sh

# 查看运行状态
tail -f realtime.log

# 停止服务
./stop_realtime.sh
```

---

## 📝 所有命令列表

### 查询和分析

```bash
# 查询所有表格的记录数量
python main.py --query

# 分析原始打卡记录的数据质量
python main.py --analyze
```

### 数据处理

```bash
# 模拟处理历史数据（只读不写，用于测试）
python main.py --dry-run

# 实际处理历史数据（写入汇总表）
python main.py --process-history
```

### 智能修复 🆕

```bash
# 智能修复重复记录（不清空数据，只删除重复）
python main.py --fix-duplicates
```

**推荐使用！** 详见 [智能修复指南](SMART_FIX.md)

### 实时监听 🆕

```bash
# 启动实时监听（默认30秒检查一次）
python main.py --realtime

# 自定义检查间隔（比如10秒）
python main.py --realtime --poll-interval 10

# 一键启动（推荐，包含环境检查和后台运行）
./start_realtime.sh

# 停止服务
./stop_realtime.sh
```

详见 [实时处理指南](REALTIME_GUIDE.md)

### 数据清理

```bash
# 清空所有汇总表（不影响原始记录）
python main.py --clear-summary
```

**警告**：这会清空每日明细、每日汇总、学生总分表！

---

## 🎯 常见使用场景

### 场景1: 首次部署

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 处理历史数据
python main.py --process-history

# 3. 验证结果
python main.py --query

# 4. 启动实时监听
./start_realtime.sh
```

---

### 场景2: 发现数据有重复

```bash
# 问题：尹飞扬同学一天得分超过6分，明显有重复

# 解决方案：智能修复
python main.py --fix-duplicates

# 验证结果
python main.py --query
# 或者登录飞书查看
```

**不需要清空所有数据！** 只删除重复记录。

---

### 场景3: 日常运营

```bash
# 启动实时监听（在服务器上）
./start_realtime.sh

# 查看实时日志
tail -f realtime.log

# 查看处理历史
tail -f process_history.log

# 查看数据监控日志
tail -f integrity_check.log

# 如需停止
./stop_realtime.sh
```

系统会自动：
- ✅ 每30秒检查新打卡记录并处理
- ✅ 每1小时检查数据一致性并修复
- ✅ 自动去重，防止重复加分
- ✅ 自动更新打卡统计（总天数、连续天数）

---

### 场景4: 服务器后台运行

```bash
# 方式1: 使用启动脚本（推荐）
./start_realtime.sh  # 自动后台运行

# 方式2: 使用 nohup
nohup python main.py --realtime > realtime.log 2>&1 &

# 方式3: 使用 systemd（生产环境推荐）
# 参考 REALTIME_GUIDE.md 的"服务器部署"章节
```

---

### 场景5: 数据出现异常

```bash
# 问题：某些学生的每日明细缺失、分数不对等

# Step 1: 智能修复重复记录
python main.py --fix-duplicates

# Step 2: 如果还有问题，查看详细日志
tail -100 chenguang_checkin.log

# Step 3: 如果确认数据严重错误，清空重来
python main.py --clear-summary
python main.py --process-history
```

---

## 🔍 功能详解

### 1. 查询统计 (--query)

**功能**：查询所有表格的记录数量

**使用**：
```bash
python main.py --query
```

**输出示例**：
```
============================================================
  表格统计信息
============================================================
活动项目库: 5 条记录
原始打卡记录: 115 条记录
每日打卡明细: 450 条记录
每日汇总表: 85 条记录
学生总分表: 30 条记录
============================================================
```

**用途**：
- 快速了解系统数据量
- 验证处理是否完成
- 检查数据是否正常

---

### 2. 分析数据质量 (--analyze)

**功能**：分析原始打卡记录的数据质量

**使用**：
```bash
python main.py --analyze
```

**输出示例**：
```
============================================================
  数据质量分析
============================================================
总记录数: 115
有效记录: 112
缺少学号: 2
缺少项目: 1
早起打卡: 85 (74%)
============================================================
```

**用途**：
- 发现数据问题
- 了解早起打卡比例
- 检查必填字段是否完整

---

### 3. 模拟处理 (--dry-run)

**功能**：模拟处理历史数据，不写入数据库

**使用**：
```bash
python main.py --dry-run
```

**特点**：
- ✅ 只读不写
- ✅ 测试处理逻辑
- ✅ 查看会生成什么数据
- ✅ 安全无风险

**用途**：
- 测试新逻辑
- 验证配置是否正确
- 估算处理时间

---

### 4. 处理历史数据 (--process-history)

**功能**：实际处理所有原始打卡记录，生成汇总数据

**使用**：
```bash
python main.py --process-history
```

**流程**：
1. 加载所有已有明细到缓存
2. 逐条处理原始记录
3. 对每个项目检查是否已存在
4. 只创建不存在的项目
5. 更新每日汇总和学生总分
6. 更新打卡统计（总天数、连续天数）

**预计耗时**：
- 100条记录：约2-3分钟
- 使用了缓存，比之前快70%

**输出示例**：
```
2025-11-17 10:00:00 - INFO - 正在加载已存在的每日打卡明细到缓存...
2025-11-17 10:00:01 - INFO - 获取到 450 条明细记录
2025-11-17 10:00:02 - INFO - ✓ 缓存加载完成，共 85 个学生-日期组合

2025-11-17 10:00:03 - INFO - 处理进度: 1/115
2025-11-17 10:00:03 - INFO - 处理打卡记录: 学号=U202513930, 姓名=尹飞扬...
2025-11-17 10:00:03 - INFO - 学生 U202513930 在 2025-11-17 已有项目: {'跑步', '英语作文'}
2025-11-17 10:00:03 - INFO - 跳过已存在的项目: ['跑步']
2025-11-17 10:00:04 - INFO - ✓ 创建每日打卡明细成功: U202513930 - 阅读, 分值=1
...
```

---

### 5. 智能修复重复记录 (--fix-duplicates) 🆕

**功能**：智能检测并删除重复记录，不清空所有数据

**使用**：
```bash
python main.py --fix-duplicates
```

**检查项**：
1. ✅ 每日明细表项目重复（关键！）
2. ✅ 每日汇总表重复
3. ✅ 学生总分表重复
4. ✅ 明细表项目为空
5. ✅ 明细表学号为空

**修复策略**：
- 保留最早创建的记录
- 删除后创建的重复记录
- 飞书公式字段自动重新计算

**详见**：[智能修复指南](SMART_FIX.md)

---

### 6. 实时监听 (--realtime) 🆕

**功能**：每30秒自动检查新记录并处理

**使用**：
```bash
# 方式1: 直接运行
python main.py --realtime

# 方式2: 一键启动（推荐）
./start_realtime.sh
```

**特点**：
- ✅ 自动去重（使用缓存）
- ✅ 并发保护（线程锁）
- ✅ 状态持久化（重启不重复）
- ✅ 性能优化（API调用减少70%）

**详见**：[实时处理指南](REALTIME_GUIDE.md)

---

### 7. 清空汇总表 (--clear-summary)

**功能**：清空所有汇总表，保留原始记录

**使用**：
```bash
python main.py --clear-summary
```

**会清空**：
- ✓ 每日打卡明细
- ✓ 每日汇总表
- ✓ 学生总分表

**不会影响**：
- ✓ 原始打卡记录
- ✓ 活动项目库

**用途**：
- 数据严重错误需要重来
- 测试新的处理逻辑

**警告**：**谨慎使用！** 推荐先用 `--fix-duplicates`

---

## ⚙️ 配置说明

### 飞书应用配置

编辑 `config.py`：

```python
# 飞书应用凭证
APP_ID = "你的_APP_ID"
APP_SECRET = "你的_APP_SECRET"

# 多维表格 App Token
BITABLE_APP_TOKEN = "你的_BITABLE_APP_TOKEN"

# 各表格的 Table ID
TABLE_IDS = {
    "活动项目库": "your_table_id",
    "原始打卡记录": "your_table_id",
    "每日打卡明细": "your_table_id",
    "每日汇总表": "your_table_id",
    "学生总分表": "your_table_id",
}
```

---

### 业务规则配置

```python
# 早起打卡截止时间
EARLY_BIRD_CUTOFF_TIME = "07:40"

# 早起额外加分
EARLY_BIRD_BONUS_SCORE = 1
```

---

### 实时监听配置

```python
# 是否启用数据一致性监控
ENABLE_INTEGRITY_MONITOR = True

# 监控检查间隔（秒）
INTEGRITY_CHECK_INTERVAL = 3600  # 1小时

# 是否自动修复问题
AUTO_FIX_INTEGRITY_ISSUES = True
```

---

### 监控检查项配置

```python
INTEGRITY_CHECKS = {
    "daily_summary_duplicates": True,      # 每日汇总重复
    "student_total_duplicates": True,      # 学生总分重复
    "detail_empty_project": True,          # 明细项目为空
    "detail_empty_student": True,          # 明细学号为空
    "detail_duplicate_projects": True,     # 明细项目重复（关键！）
}
```

---

## 🔧 故障排查

### 问题1: 发现重复记录

**症状**：某些学生一天得分超过6分

**解决**：
```bash
python main.py --fix-duplicates
```

---

### 问题2: 每日明细缺失

**症状**：搜索某个学生找不到明细记录

**可能原因**：
1. 原始记录中学号或项目为空
2. 创建记录时出错

**解决**：
```bash
# 1. 分析数据质量
python main.py --analyze

# 2. 查看日志
tail -100 chenguang_checkin.log | grep "周镇东"

# 3. 重新处理
python main.py --process-history
```

---

### 问题3: 实时监听没有运行

**症状**：新提交没有自动处理

**检查**：
```bash
# 1. 查看进程
ps aux | grep "main.py --realtime"

# 2. 查看日志
tail -f realtime.log

# 3. 重新启动
./stop_realtime.sh
./start_realtime.sh
```

---

### 问题4: API调用失败

**症状**：日志中出现大量错误

**检查**：
```bash
# 查看错误日志
grep ERROR chenguang_checkin.log

# 检查网络
ping open.feishu.cn

# 检查Token是否有效
python -c "from feishu_api_client import get_feishu_client; c = get_feishu_client(); print(c.get_tenant_access_token())"
```

---

### 问题5: 打卡统计不对

**症状**：总打卡天数或连续打卡天数不正确

**解决**：
```bash
# 重新处理历史数据（会自动更新统计）
python main.py --process-history
```

详见 [打卡统计说明](CHECKIN_STATS_GUIDE.md)

---

## 💡 最佳实践

### 1. 首次部署

```bash
# 完整流程
pip install -r requirements.txt
python main.py --analyze           # 分析数据质量
python main.py --dry-run           # 模拟处理
python main.py --process-history   # 实际处理
python main.py --query             # 验证结果
./start_realtime.sh                # 启动实时监听
```

---

### 2. 生产环境推荐配置

```python
# config.py

# 实时监听间隔（30秒）
poll_interval = 30

# 启用数据监控
ENABLE_INTEGRITY_MONITOR = True
INTEGRITY_CHECK_INTERVAL = 3600  # 每小时检查一次
AUTO_FIX_INTEGRITY_ISSUES = True  # 自动修复

# 所有检查项都启用
INTEGRITY_CHECKS = {
    "daily_summary_duplicates": True,
    "student_total_duplicates": True,
    "detail_empty_project": True,
    "detail_empty_student": True,
    "detail_duplicate_projects": True,
}
```

---

### 3. 定期维护

```bash
# 每周检查一次
./start_realtime.sh  # 确保服务运行

# 查看日志
tail -100 chenguang_checkin.log
tail -100 integrity_check.log

# 查看统计
python main.py --query
```

---

### 4. 数据备份

虽然系统不会删除原始记录，但建议定期备份：

1. 在飞书中导出多维表格数据
2. 或使用脚本定期备份：
```bash
# 导出所有表格数据（可以写个脚本）
python export_data.py  # 待实现
```

---

## 📊 理解数据流程

### 完整数据流

```
[学生提交表单]
    ↓
[原始打卡记录表] ← 保留所有原始数据
    ↓
[系统处理（去重）]
    ↓
[每日打卡明细表] ← 每个学生每天每个项目1条
    ↓          ↓
[每日汇总表]    [学生总分表]
（每天1条）      （每人1条）
```

### 去重逻辑

**同一学生同一天同一项目只计分一次**

示例：
```
尹飞扬提交2次：
- 早上提交：跑步、英语作文、阅读
- 晚上提交：跑步、阅读、两道题

系统处理：
- 跑步：只创建1条（早上的）✓
- 英语作文：创建1条 ✓
- 阅读：只创建1条（早上的）✓
- 两道题：创建1条 ✓

最终每日明细：4条记录
最终得分：4分（项目）+ 1分（早起）= 5分 ✓
```

---

## 📞 获取帮助

### 查看文档

- [智能修复指南](SMART_FIX.md) - 修复重复记录
- [打卡统计说明](CHECKIN_STATS_GUIDE.md) - 打卡天数统计
- [实时处理指南](REALTIME_GUIDE.md) - 实时监听模式
- [数据监控指南](MONITORING_GUIDE.md) - 数据监控系统

### 查看日志

```bash
# 主日志
tail -100 chenguang_checkin.log

# 实时监听日志
tail -100 realtime.log

# 处理历史
tail -100 process_history.log

# 数据监控日志
tail -100 integrity_check.log
```

### 命令帮助

```bash
# 查看所有可用命令
python main.py --help
```

---

## ✨ 新功能亮点

### 1. 智能修复 🆕

**不需要清空所有数据！** 只删除重复记录，飞书公式自动重新计算。

详见 [智能修复指南](SMART_FIX.md)

---

### 2. 打卡统计 🆕

自动计算每个学生的：
- **总打卡天数** - 累计打卡的总天数
- **连续打卡天数** - 从最近一次开始连续打卡的天数

详见 [打卡统计说明](CHECKIN_STATS_GUIDE.md)

---

### 3. 实时监听 🆕

每30秒自动检查新记录并处理，包括：
- ✅ 自动去重
- ✅ 并发保护
- ✅ 性能优化（API调用减少70%）

详见 [实时处理指南](REALTIME_GUIDE.md)

---

### 4. 数据监控 🆕

每小时自动检查数据完整性，包括：
- ✅ 重复记录检查
- ✅ 空值检查
- ✅ 自动修复

详见 [数据监控指南](MONITORING_GUIDE.md)

---

## 🎉 快速参考卡

### 日常使用

```bash
./start_realtime.sh                 # 启动实时监听
./stop_realtime.sh                  # 停止服务
tail -f realtime.log                # 查看日志
```

### 数据问题

```bash
python main.py --fix-duplicates     # 修复重复记录
python main.py --query              # 查看统计
python main.py --analyze            # 分析数据
```

### 重新处理

```bash
python main.py --process-history    # 处理历史数据
```

---

**感谢使用晨光打卡系统！** 🌟

如有问题，请查看对应的详细文档或日志文件。

