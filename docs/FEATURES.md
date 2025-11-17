# ✨ 晨光打卡系统 - 功能清单

**版本**: v2.2  
**最后更新**: 2025-11-17

---

## 📋 所有功能已集成到 main.py

✅ **是的！所有功能都已集成到 `main.py` 中**

你只需要一个命令入口就能使用所有功能：

```bash
python main.py [选项]
```

---

## 🎯 功能总览

| 功能 | 命令 | 状态 | 说明 |
|------|------|------|------|
| 查询统计 | `--query` / `-q` | ✅ | 查询所有表格记录数量 |
| 数据分析 | `--analyze` / `-a` | ✅ | 分析数据质量 |
| 模拟处理 | `--dry-run` / `-d` | ✅ | 只读不写，测试用 |
| 处理历史数据 | `--process-history` / `-p` | ✅ | 实际处理并写入 |
| 智能修复 🆕 | `--fix-duplicates` | ✅ | 删除重复记录 |
| 实时监听 🆕 | `--realtime` / `-r` | ✅ | 每30秒自动处理 |
| 清空汇总 | `--clear-summary` | ✅ | 清空所有汇总表 |

---

## 📖 详细功能列表

### 1. 查询统计 (--query)

```bash
python main.py --query
# 或
python main.py -q
```

**功能**：
- 查询所有表格的记录数量
- 快速了解系统状态

**输出**：
```
活动项目库: 5 条记录
原始打卡记录: 115 条记录
每日打卡明细: 450 条记录
每日汇总表: 85 条记录
学生总分表: 30 条记录
```

---

### 2. 数据分析 (--analyze)

```bash
python main.py --analyze
# 或
python main.py -a
```

**功能**：
- 分析原始打卡记录的数据质量
- 检查必填字段是否完整
- 统计早起打卡比例

**输出**：
```
总记录数: 115
有效记录: 112
缺少学号: 2
缺少项目: 1
早起打卡: 85 (74%)
```

---

### 3. 模拟处理 (--dry-run)

```bash
python main.py --dry-run
# 或
python main.py -d
```

**功能**：
- 模拟处理历史数据
- **只读不写**，安全测试
- 查看会生成什么数据

**用途**：
- 测试新逻辑
- 验证配置
- 估算处理时间

---

### 4. 处理历史数据 (--process-history)

```bash
python main.py --process-history
# 或
python main.py -p
```

**功能**：
- 实际处理所有原始打卡记录
- 生成每日明细、每日汇总、学生总分
- 自动去重
- 自动更新打卡统计

**流程**：
1. ✅ 加载已有明细到缓存
2. ✅ 逐条处理原始记录
3. ✅ 检查项目是否已存在
4. ✅ 只创建不存在的项目
5. ✅ 更新每日汇总和学生总分
6. ✅ 更新打卡统计（总天数、连续天数）

---

### 5. 智能修复重复记录 (--fix-duplicates) 🆕

```bash
python main.py --fix-duplicates
```

**功能**：
- 智能检测重复记录
- **不清空数据**，只删除重复
- 飞书公式自动重新计算

**检查项**：
1. ✅ 每日明细表项目重复（关键！）
2. ✅ 每日汇总表重复
3. ✅ 学生总分表重复
4. ✅ 明细表项目为空
5. ✅ 明细表学号为空

**修复策略**：
- 保留最早的记录
- 删除后创建的重复

**详见**：[智能修复指南](SMART_FIX.md)

---

### 6. 实时监听模式 (--realtime) 🆕

```bash
python main.py --realtime
# 或
python main.py -r

# 自定义检查间隔
python main.py --realtime --poll-interval 10
```

**功能**：
- 每30秒自动检查新记录
- 自动处理并更新汇总
- 自动去重
- 并发保护

**包含**：
- ✅ 实时处理新提交
- ✅ 数据一致性监控（每小时）
- ✅ 自动修复重复记录

**推荐使用**：
```bash
./start_realtime.sh  # 一键启动，包含环境检查
```

**详见**：[实时处理指南](REALTIME_GUIDE.md)

---

### 7. 清空汇总表 (--clear-summary)

```bash
python main.py --clear-summary
```

**功能**：
- 清空所有汇总表
- 保留原始记录和活动项目库

**会清空**：
- 每日打卡明细
- 每日汇总表
- 学生总分表

**警告**：⚠️ 谨慎使用！推荐先用 `--fix-duplicates`

---

## 🚀 一键启动脚本

除了 `main.py`，还提供了便捷的启动脚本：

### start_realtime.sh

```bash
./start_realtime.sh
```

**功能**：
- ✅ 自动检查Python环境
- ✅ 自动检查依赖包
- ✅ 自动检查配置文件
- ✅ 后台运行实时监听
- ✅ 保存PID文件
- ✅ 彩色输出，友好提示

### stop_realtime.sh

```bash
./stop_realtime.sh
```

**功能**：
- ✅ 优雅停止服务
- ✅ 清理PID文件
- ✅ 显示停止状态

---

## 📊 后台模块

这些模块被 `main.py` 调用，通常不需要单独运行：

### data_integrity_checker.py

**功能**：数据一致性检查（已集成到 `main.py --fix-duplicates`）

可以单独运行测试：
```bash
python data_integrity_checker.py
```

### trigger_handler.py

**功能**：实时处理器（已集成到 `main.py --realtime`）

可以单独运行测试：
```bash
python trigger_handler.py
```

### data_processor.py

**功能**：数据处理核心逻辑

不需要单独运行，被 `main.py` 调用。

### feishu_api_client.py

**功能**：飞书API客户端

不需要单独运行，被其他模块调用。

---

## 📖 完整文档

| 文档 | 说明 |
|------|------|
| [USER_MANUAL.md](USER_MANUAL.md) | **完整使用手册（推荐阅读）** ⭐ |
| [SMART_FIX.md](SMART_FIX.md) | 智能修复指南 |
| [CHECKIN_STATS_GUIDE.md](CHECKIN_STATS_GUIDE.md) | 打卡统计说明 |
| [REALTIME_GUIDE.md](REALTIME_GUIDE.md) | 实时处理指南 |
| [MONITORING_GUIDE.md](MONITORING_GUIDE.md) | 数据监控指南 |
| [README.md](README.md) | 项目概览 |

---

## 🎯 常用命令速查

```bash
# 查看帮助
python main.py --help

# 查询统计
python main.py --query

# 处理历史数据
python main.py --process-history

# 智能修复重复记录（推荐！）
python main.py --fix-duplicates

# 启动实时监听
./start_realtime.sh

# 停止实时监听
./stop_realtime.sh

# 查看日志
tail -f realtime.log
tail -f process_history.log
tail -f integrity_check.log
```

---

## ✅ 确认：所有功能都在 main.py 中

**是的！** 所有功能都已经集成到 `main.py` 中：

| 功能 | 集成状态 | 命令 |
|------|---------|------|
| 查询统计 | ✅ | `python main.py --query` |
| 数据分析 | ✅ | `python main.py --analyze` |
| 模拟处理 | ✅ | `python main.py --dry-run` |
| 处理历史 | ✅ | `python main.py --process-history` |
| 智能修复 | ✅ | `python main.py --fix-duplicates` |
| 实时监听 | ✅ | `python main.py --realtime` |
| 清空汇总 | ✅ | `python main.py --clear-summary` |

**你只需要记住一个入口：`python main.py`**

---

## 🎉 总结

### 核心优势

1. **统一入口** - 所有功能通过 `main.py` 访问
2. **智能修复** - 不清空数据，只删除重复
3. **实时处理** - 自动检查新记录，30秒响应
4. **数据监控** - 每小时自动检查完整性
5. **打卡统计** - 自动计算总天数和连续天数
6. **性能优化** - 缓存加速，API调用减少70%
7. **并发安全** - 线程锁保护，防止重复创建
8. **完整文档** - 详细使用手册，快速上手

### 推荐工作流

```bash
# 首次部署
pip install -r requirements.txt
python main.py --process-history
./start_realtime.sh

# 日常使用
tail -f realtime.log  # 查看日志即可，系统自动运行

# 发现问题
python main.py --fix-duplicates  # 智能修复
python main.py --query           # 查看统计
```

---

**感谢使用晨光打卡系统！** 🌟

如需帮助，请查看 [完整使用手册](USER_MANUAL.md)

