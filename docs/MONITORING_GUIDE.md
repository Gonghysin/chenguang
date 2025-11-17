# 晨光打卡系统 - 数据监控使用指南

## 📋 功能说明

数据一致性监控系统会**每小时自动检查**飞书表格的数据完整性，发现问题并自动修复。

### ✅ 监控检查项

1. **每日汇总表重复检查** - 确保每个学生每天只有1条记录
2. **学生总分表重复检查** - 确保每个学生只有1条记录
3. **每日明细表项目为空检查** - 删除项目字段为空的无效记录
4. **每日明细表学号为空检查** - 删除学号字段为空的无效记录

---

## 🚀 快速开始

### 1. 启用/禁用监控

在 `config.py` 中配置：

```python
# 启用数据一致性监控
ENABLE_INTEGRITY_MONITOR = True  # 改为 False 可禁用

# 监控检查间隔（秒），默认1小时
INTEGRITY_CHECK_INTERVAL = 3600

# 是否自动修复问题
AUTO_FIX_INTEGRITY_ISSUES = True  # 改为 False 则只报告不修复
```

### 2. 配置检查项

在 `config.py` 中可以单独开关每个检查项：

```python
INTEGRITY_CHECKS = {
    "daily_summary_duplicates": True,   # 每日汇总表重复检查
    "student_total_duplicates": True,   # 学生总分表重复检查
    "detail_empty_project": True,       # 明细表项目为空检查
    "detail_empty_student": True,       # 明细表学号为空检查
    "orphan_records": False,            # 孤儿记录检查（暂时关闭）
}
```

### 3. 启动实时监听（自动包含监控）

```bash
# 一键启动（包括实时处理 + 数据监控）
./start_realtime.sh
```

监控会自动运行，无需额外配置！

---

## 📊 监控工作流程

```
[系统启动]
    ↓
[每30秒检查新打卡记录] ← 实时处理
    ↓
[每1小时检查数据一致性] ← 数据监控
    ↓
[发现问题] → [自动修复] → [记录日志]
    ↓
[继续监控...]
```

---

## 🔍 各检查项详解

### 检查1: 每日汇总表重复记录

**检查规则**：每个学生每天只应该有1条汇总记录

**触发场景**：
- 并发提交导致创建了多条记录
- 手动误操作创建了重复记录

**自动修复策略**：
- 保留最早创建的记录（record_id最小）
- 删除后创建的重复记录

**示例日志**：
```
检查1: 每日汇总表重复记录...
发现 2 组重复记录
修复重复记录 U202514061:2025-11-17: 保留 recXXXX, 删除 1 条
已修复 2/2 组重复记录
```

---

### 检查2: 学生总分表重复记录

**检查规则**：每个学生在总分表中只应该有1条记录

**触发场景**：
- 系统初次处理时并发创建
- 数据导入错误

**自动修复策略**：
- 保留第一条记录
- 删除其他重复记录
- ⚠️ 注意：总分是通过公式自动计算的，删除不影响数据

**示例日志**：
```
检查2: 学生总分表重复记录...
发现 1 个学生有重复记录
修复学生 U202514061 的重复记录: 保留 recXXXX, 删除 1 条
已修复 1/1 个重复记录
```

---

### 检查3: 每日明细表项目为空

**检查规则**：每日打卡明细必须有项目名称

**触发场景**：
- 关联字段失效
- API调用异常导致部分字段未写入

**自动修复策略**：
- 直接删除这些无效记录
- 因为没有项目信息无法统计分数

**示例日志**：
```
检查3: 每日明细表项目为空...
发现 3 条项目为空的记录
已删除 3/3 条无效记录
```

---

### 检查4: 每日明细表学号为空

**检查规则**：每日打卡明细必须有学号

**触发场景**：
- 查找引用字段失效
- 原始记录中学号缺失

**自动修复策略**：
- 直接删除这些无效记录
- 因为没有学号无法关联到学生

**示例日志**：
```
检查4: 每日明细表学号为空...
✓ 未发现学号为空的记录
```

---

## 📈 监控日志

### 主日志文件

`chenguang_checkin.log` - 系统运行日志

```
2025-11-17 11:00:00 - INFO - 开始数据一致性检查
2025-11-17 11:00:01 - INFO - 检查1: 每日汇总表重复记录...
2025-11-17 11:00:02 - INFO - ✓ 未发现重复记录
...
2025-11-17 11:00:10 - INFO - 数据一致性检查完成，耗时 10.23秒
2025-11-17 11:00:10 - INFO -   发现问题: 0
2025-11-17 11:00:10 - INFO -   已修复: 0
```

### 专用监控日志

`integrity_check.log` - 数据一致性检查结果

```
================================================================================
检查时间: 2025-11-17 11:00:00
总问题数: 2
已修复数: 2
检查耗时: 10.23秒
--------------------------------------------------------------------------------
  [每日汇总表重复记录]
    发现问题: 2
    已修复: 2
    详情: U202514061:2025-11-17, U202514062:2025-11-17
  [学生总分表重复记录]
    发现问题: 0
    已修复: 0
  [每日明细表项目为空]
    发现问题: 0
    已修复: 0
  [每日明细表学号为空]
    发现问题: 0
    已修复: 0
================================================================================
```

---

## 🔧 手动运行监控

### 方法1: 单独运行检查器

```bash
# 手动执行一次完整检查
python data_integrity_checker.py
```

输出示例：
```
运行数据一致性检查...
============================================================
2025-11-17 11:00:00 - INFO - 开始数据一致性检查
2025-11-17 11:00:01 - INFO - 检查1: 每日汇总表重复记录...
...
2025-11-17 11:00:10 - INFO - 数据一致性检查完成，耗时 10.23秒

检查结果:
  发现问题: 2
  已修复: 2
  耗时: 10.23秒
```

### 方法2: 通过Python代码调用

```python
from data_integrity_checker import get_integrity_checker

# 获取检查器实例
checker = get_integrity_checker()

# 运行所有检查
results = checker.run_all_checks()

# 查看结果
print(f"发现问题: {results['summary']['total_issues']}")
print(f"已修复: {results['summary']['total_fixed']}")

# 查看统计信息
stats = checker.get_stats()
print(f"累计检查次数: {stats['total_checks']}")
print(f"累计发现问题: {stats['issues_found']}")
print(f"累计修复问题: {stats['issues_fixed']}")
```

---

## ⚙️ 高级配置

### 调整检查间隔

```python
# config.py

# 每30分钟检查一次（生产环境推荐）
INTEGRITY_CHECK_INTERVAL = 1800

# 每2小时检查一次（低频场景）
INTEGRITY_CHECK_INTERVAL = 7200

# 每10分钟检查一次（测试环境）
INTEGRITY_CHECK_INTERVAL = 600
```

### 只报告不修复

```python
# config.py

# 禁用自动修复，只记录问题
AUTO_FIX_INTEGRITY_ISSUES = False
```

这样监控会发现问题并记录日志，但不会自动删除/修复记录。

### 临时关闭某个检查

```python
# config.py

INTEGRITY_CHECKS = {
    "daily_summary_duplicates": True,
    "student_total_duplicates": False,  # 临时关闭
    "detail_empty_project": True,
    "detail_empty_student": True,
}
```

---

## 🚨 告警与通知（计划功能）

### 当前状态

- ✅ 自动检查
- ✅ 自动修复
- ✅ 日志记录
- ⏳ 邮件通知（计划中）
- ⏳ 飞书消息通知（计划中）

### 未来扩展

可以在 `data_integrity_checker.py` 中添加：

```python
def _send_alert(self, message: str):
    """发送告警通知"""
    # 发送邮件
    # 或发送飞书机器人消息
    pass
```

---

## 📊 性能影响分析

### API调用量估算

**每次完整检查需要的API调用**：

1. 获取每日汇总表所有记录：1次
2. 获取学生总分表所有记录：1次
3. 获取每日明细表所有记录：1次
4. 修复操作（删除记录）：N次（N为发现的问题数）

**每小时检查一次**：约 3-5次 API调用

**飞书API限制**：
- QPS: 10次/秒
- QPM: 1000次/分钟

**结论**：✅ 完全在限制范围内，不会造成任何压力

### 性能优化

- 批量读取记录（使用分页API）
- 本地缓存检查结果（避免重复查询）
- 异步处理（不阻塞实时处理）

---

## 🔍 故障排查

### 问题1: 监控没有运行

**检查步骤**：
```bash
# 1. 查看config.py配置
grep ENABLE_INTEGRITY_MONITOR config.py
# 应该显示: ENABLE_INTEGRITY_MONITOR = True

# 2. 查看主日志
tail -f chenguang_checkin.log | grep "数据一致性"

# 3. 查看监控日志
cat integrity_check.log
```

**解决方案**：
- 确保 `ENABLE_INTEGRITY_MONITOR = True`
- 重启服务：`./stop_realtime.sh && ./start_realtime.sh`

---

### 问题2: 发现问题但未修复

**可能原因**：
1. `AUTO_FIX_INTEGRITY_ISSUES = False`（禁用了自动修复）
2. API权限不足（无法删除记录）

**解决方案**：
```python
# config.py
AUTO_FIX_INTEGRITY_ISSUES = True  # 启用自动修复
```

---

### 问题3: 监控耗时过长

**检查日志**：
```bash
grep "耗时" integrity_check.log
```

**优化建议**：
1. 增大检查间隔：`INTEGRITY_CHECK_INTERVAL = 7200`（2小时）
2. 关闭不需要的检查项
3. 清理历史数据（减少记录总数）

---

## 📞 监控统计

### 查看累计统计

```python
from data_integrity_checker import get_integrity_checker

checker = get_integrity_checker()
stats = checker.get_stats()

print(f"累计检查次数: {stats['total_checks']}")
print(f"累计发现问题: {stats['issues_found']}")
print(f"累计修复问题: {stats['issues_fixed']}")
print(f"上次检查时间: {stats['last_check_time']}")
```

---

## 💡 最佳实践

### 1. 生产环境推荐配置

```python
# config.py

# 启用监控
ENABLE_INTEGRITY_MONITOR = True

# 每小时检查一次
INTEGRITY_CHECK_INTERVAL = 3600

# 自动修复
AUTO_FIX_INTEGRITY_ISSUES = True

# 启用所有基础检查
INTEGRITY_CHECKS = {
    "daily_summary_duplicates": True,
    "student_total_duplicates": True,
    "detail_empty_project": True,
    "detail_empty_student": True,
    "orphan_records": False,  # 开销大，暂时关闭
}
```

### 2. 测试环境推荐配置

```python
# 每10分钟检查一次（快速发现问题）
INTEGRITY_CHECK_INTERVAL = 600

# 只报告不修复（避免误删数据）
AUTO_FIX_INTEGRITY_ISSUES = False
```

### 3. 定期检查日志

```bash
# 每周查看一次监控日志
cat integrity_check.log | grep "总问题数"

# 如果问题数持续上升，需要排查根本原因
```

---

## 🎓 技术细节

### 检查算法

1. **去重检查**：使用 `defaultdict` 按关键字段分组
2. **空值检查**：遍历所有记录，检查关键字段
3. **修复策略**：保留最早记录，删除后续重复

### 并发安全

- 监控任务在独立线程中运行
- 不会阻塞实时处理流程
- 使用 APScheduler 调度，支持任务并发执行

### 扩展性

可以轻松添加新的检查项：

```python
def _check_custom_rule(self) -> Dict:
    """自定义检查规则"""
    # 实现检查逻辑
    pass

# 在 run_all_checks() 中添加
if config.INTEGRITY_CHECKS.get("custom_rule", False):
    result = self._check_custom_rule()
    results["checks"].append(result)
```

---

## ❓ 常见问题

**Q: 监控会影响实时处理性能吗？**
A: 不会。监控在独立定时任务中运行，不阻塞实时处理。

**Q: 可以手动触发监控吗？**
A: 可以，运行 `python data_integrity_checker.py`

**Q: 修复操作可以撤销吗？**
A: 不可以。建议先设置 `AUTO_FIX_INTEGRITY_ISSUES = False` 观察，确认无误后再启用。

**Q: 监控的API调用会超限吗？**
A: 不会。每小时只调用3-5次API，远低于限制（10次/秒）。

**Q: 可以自定义检查规则吗？**
A: 可以。在 `data_integrity_checker.py` 中添加新的检查方法即可。

---

**祝数据完整，系统稳定！🎉**

