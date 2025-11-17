# 📊 打卡统计字段说明

## 🎯 新增字段

学生总分表新增两个统计字段：

1. **总打卡天数** - 学生累计打卡的总天数
2. **连续打卡天数** - 从最近一次打卡开始，连续打卡的天数

---

## 📐 计算逻辑

### 1. 总打卡天数

**定义**：学生在每日汇总表中有记录的天数总数

**计算方式**：
```python
# 查询该学生在每日汇总表中的所有记录
student_summaries = 查询每日汇总表(学号=student_id)

# 总打卡天数 = 记录数
总打卡天数 = len(student_summaries)
```

**示例**：
```
学生张三的每日汇总记录：
- 2025-11-01 ✓
- 2025-11-02 ✓
- 2025-11-03 ✓
- 2025-11-05 ✓（11-04没打卡）
- 2025-11-06 ✓

总打卡天数 = 5天
```

---

### 2. 连续打卡天数

**定义**：从最近一次打卡开始，往前数连续打卡的天数

**计算方式**：
```python
# 1. 获取所有打卡日期并排序（从新到旧）
dates = sorted(学生所有打卡日期, reverse=True)

# 2. 从最新日期开始，检查是否连续
连续天数 = 1  # 至少有最新的那一天

for i in range(len(dates) - 1):
    if dates[i] - dates[i+1] == 1天:
        连续天数 += 1
    else:
        break  # 不连续了，停止计数
```

**示例1：连续打卡**
```
学生张三的打卡记录：
- 2025-11-17 ✓（最新）
- 2025-11-16 ✓
- 2025-11-15 ✓
- 2025-11-14 ✓
- 2025-11-13 ✓

连续打卡天数 = 5天
```

**示例2：中间断了**
```
学生李四的打卡记录：
- 2025-11-17 ✓（最新）
- 2025-11-16 ✓
- 2025-11-15 ✓
- 2025-11-13 ✓（11-14没打卡，断了！）
- 2025-11-12 ✓

连续打卡天数 = 3天（11-17, 11-16, 11-15）
```

**示例3：只打了最新一天**
```
学生王五的打卡记录：
- 2025-11-17 ✓（最新）
- 2025-11-10 ✓（之前的，不连续）
- 2025-11-05 ✓

连续打卡天数 = 1天（只有11-17）
```

---

## 🔄 更新时机

这两个字段会在以下情况下自动更新：

### 1. 处理原始记录时

```bash
python main.py --process-history
```

每处理一条原始记录，都会：
1. 创建/更新每日明细
2. 创建/更新每日汇总
3. **更新学生总分表（包括打卡统计）** ✓

### 2. 实时监听时

```bash
./start_realtime.sh
```

每30秒自动检查新记录，处理后自动更新打卡统计。

### 3. 智能修复时

```bash
python main.py --fix-duplicates
```

修复重复记录后，可以单独运行一次更新所有学生的统计。

---

## 📝 代码实现

### 计算统计的方法

```python
def _calculate_checkin_stats(self, student_id: str) -> tuple:
    """
    计算学生的打卡统计数据
    
    Returns:
        tuple: (总打卡天数, 连续打卡天数)
    """
    # 1. 获取该学生的所有每日汇总记录
    all_summaries = self.client.list_all_records(
        self.app_token,
        config.TABLE_IDS["每日汇总表"]
    )
    
    # 2. 筛选出该学生的记录
    student_dates = []
    for record in all_summaries:
        if record['学号'] == student_id:
            student_dates.append(record['打卡日期'])
    
    # 3. 计算总打卡天数
    total_days = len(student_dates)
    
    # 4. 计算连续打卡天数
    dates = sorted(student_dates, reverse=True)
    continuous_days = 1
    
    for i in range(len(dates) - 1):
        if (dates[i] - dates[i+1]).days == 1:
            continuous_days += 1
        else:
            break
    
    return (total_days, continuous_days)
```

### 更新学生总分表

```python
def _update_student_total(self, student_id: str, student_name: str):
    """更新学生总分表（包括打卡统计）"""
    
    # 计算统计
    total_days, continuous_days = self._calculate_checkin_stats(student_id)
    
    # 查找学生记录
    existing = self.client.search_records(
        self.app_token,
        config.TABLE_IDS["学生总分表"],
        "学号",
        student_id
    )
    
    if not existing:
        # 创建新记录
        self.client.create_record(
            self.app_token,
            config.TABLE_IDS["学生总分表"],
            {
                "学号": student_id,
                "姓名": student_name,
                "总打卡天数": total_days,
                "连续打卡天数": continuous_days
            }
        )
    else:
        # 更新现有记录
        record_id = existing[0]['record_id']
        self.client.update_record(
            self.app_token,
            config.TABLE_IDS["学生总分表"],
            record_id,
            {
                "总打卡天数": total_days,
                "连续打卡天数": continuous_days
            }
        )
```

---

## 🎯 使用场景

### 场景1: 首次处理历史数据

```bash
python main.py --process-history
```

处理所有原始记录，自动计算每个学生的打卡统计。

**预期日志**：
```
2025-11-17 16:00:00 - INFO - 创建学生总分记录: U202513930 - 尹飞扬, 总5天, 连续3天
2025-11-17 16:00:01 - INFO - 更新学生总分记录: U202514061, 总8天, 连续8天
```

### 场景2: 日常实时监听

```bash
./start_realtime.sh
```

学生每次打卡后，系统会自动：
1. 处理打卡记录
2. 更新每日汇总
3. **更新打卡统计**

如果今天是连续打卡，`连续打卡天数` 会 +1。

### 场景3: 手动更新所有学生统计

如果你修改了每日汇总数据，想重新计算所有学生的统计：

```python
from data_processor import get_data_processor

processor = get_data_processor()

# 获取所有学生
students = processor.client.list_all_records(
    processor.app_token,
    config.TABLE_IDS["学生总分表"]
)

# 更新每个学生的统计
for student in students:
    student_id = student['fields']['学号']
    student_name = student['fields']['姓名']
    processor._update_student_total(student_id, student_name)
    print(f"已更新: {student_name}")
```

---

## 📊 查看统计

### 在飞书表格中查看

登录飞书 → 打开多维表格 → 查看"学生总分表"

你会看到每个学生的：
- 学号
- 姓名
- 累计总分（公式自动计算）
- **总打卡天数** ✓
- **连续打卡天数** ✓

### 通过命令行查看

```bash
python main.py --query
```

会显示所有表格的统计信息（包括学生总分表的记录数）。

---

## 🔧 故障排查

### 问题1: 统计数据为0

**可能原因**：
- 学生没有每日汇总记录
- 查找引用字段为空

**解决方案**：
1. 先运行 `python main.py --process-history` 生成每日汇总
2. 再查看统计数据

### 问题2: 连续打卡天数不对

**可能原因**：
- 日期格式不正确
- 每日汇总表有重复记录

**解决方案**：
1. 运行 `python main.py --fix-duplicates` 清理重复
2. 重新更新统计

### 问题3: 统计没有更新

**可能原因**：
- 处理记录时出错
- 飞书API调用失败

**解决方案**：
查看日志：
```bash
tail -100 chenguang_checkin.log | grep "统计"
```

---

## 💡 优化建议

### 性能优化

目前每次更新学生总分表都会：
1. 查询该学生的所有每日汇总记录
2. 计算统计数据
3. 更新学生总分表

如果学生很多或打卡天数很多，可能会慢。

**优化方案**（未来）：
- 使用增量更新（而不是每次重新计算）
- 缓存每日汇总数据

### 数据验证

建议定期检查：
1. 总打卡天数 ≤ 活动总天数
2. 连续打卡天数 ≤ 总打卡天数
3. 连续打卡天数 ≤ 最近N天

---

## ❓ 常见问题

**Q1: 如果学生某天打卡多次，算几天？**
A: 算1天。因为每日汇总表中，每个学生每天只有1条记录。

**Q2: 连续打卡天数是指工作日还是自然日？**
A: 自然日。只要日期是连续的（相差1天）就算连续。

**Q3: 如果今天还没打卡，连续天数会清零吗？**
A: 不会。连续天数是从最近一次打卡开始算的，今天没打卡不影响之前的连续。

**Q4: 可以看到历史的连续打卡记录吗？**
A: 目前只显示当前的连续打卡天数。如果需要历史记录，可以在每日汇总表中查看。

**Q5: 统计数据会自动更新吗？**
A: 会。每次处理新的打卡记录时，都会自动更新该学生的统计数据。

---

**更新时间**: 2025-11-17  
**版本**: v2.2  
**新增功能**: 打卡统计字段

