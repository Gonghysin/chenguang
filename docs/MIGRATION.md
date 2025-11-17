# 🔄 配置迁移指南

从旧版本迁移到新版本（使用 .env 配置）

---

## ⚠️ 重要变更

**v2.3+ 版本采用环境变量配置，敏感信息不再硬编码到 `config.py`**

---

## 📋 迁移检查清单

- [ ] 备份当前配置
- [ ] 拉取最新代码
- [ ] 安装 python-dotenv
- [ ] 创建 .env 文件
- [ ] 测试新配置
- [ ] 删除旧配置备份

---

## 🚀 迁移步骤

### Step 1: 备份当前配置

打开当前的 `config.py`，记录以下信息：

```bash
cd /Users/mac/PycharmProjects/projects/晨光打卡处理

# 查看当前配置
grep -E "APP_ID|APP_SECRET|BITABLE_APP_TOKEN|TABLE_IDS" config.py
```

**记录以下值**：
```python
APP_ID = "cli_xxxxxxxx"
APP_SECRET = "xxxxxxxx"
BITABLE_APP_TOKEN = "xxxxxxxx"
TABLE_IDS = {
    "活动项目库": "tblxxxxxxxx",
    "原始打卡记录": "tblxxxxxxxx",
    "每日打卡明细": "tblxxxxxxxx",
    "每日汇总表": "tblxxxxxxxx",
    "学生总分表": "tblxxxxxxxx",
}
```

---

### Step 2: 安装新依赖

```bash
pip install python-dotenv
```

---

### Step 3: 创建 .env 文件

方式1: 使用模板

```bash
cp env.example .env
```

方式2: 手动创建

```bash
cat > .env << 'EOF'
# 飞书应用配置
APP_ID=your_app_id_here
APP_SECRET=your_app_secret_here
BITABLE_APP_TOKEN=your_bitable_app_token_here

# 各表格 Table ID
TABLE_ID_PROJECT_LIBRARY=your_table_id
TABLE_ID_RAW_RECORDS=your_table_id
TABLE_ID_DAILY_DETAILS=your_table_id
TABLE_ID_DAILY_SUMMARY=your_table_id
TABLE_ID_STUDENT_TOTAL=your_table_id
EOF
```

---

### Step 4: 填入真实配置

编辑 `.env` 文件，填入 Step 1 记录的值：

```bash
vim .env
```

**示例**（使用你实际的值）：

```bash
# 飞书应用配置
APP_ID=cli_a990c66f7634500b
APP_SECRET=T39dtd2pdaaFbEtSxq1B3bFsmxA7lN00
BITABLE_APP_TOKEN=ComQbP1Pma6uyfsEyescNHE2nGb

# 各表格 Table ID
TABLE_ID_PROJECT_LIBRARY=tblJqRglC2pGX8mK
TABLE_ID_RAW_RECORDS=tbl6dA8Qnny5aGWB
TABLE_ID_DAILY_DETAILS=tbl13p4Vcm1SlVrJ
TABLE_ID_DAILY_SUMMARY=tblQZnGfzhbeKh8u
TABLE_ID_STUDENT_TOTAL=tblclTVdt7t2R1gH
```

**注意**：
- ✅ 键值之间没有空格：`APP_ID=value`
- ❌ 不要加引号：`APP_ID="value"` （错误）
- ❌ 不要有空格：`APP_ID = value` （错误）

---

### Step 5: 测试新配置

```bash
# 测试1: 查询表格
python main.py --query

# 测试2: 分析数据
python main.py --analyze
```

**预期结果**: 成功显示表格统计信息

---

### Step 6: 确认 .gitignore

确保 `.env` 文件已添加到 `.gitignore`：

```bash
cat .gitignore | grep "^.env$"
```

如果没有输出，添加它：

```bash
echo ".env" >> .gitignore
```

---

### Step 7: 提交代码（如果使用 Git）

```bash
# 添加除 .env 外的所有文件
git add .
git status  # 确认 .env 没有被跟踪

# 提交
git commit -m "feat: 迁移到环境变量配置"
```

---

## ✅ 验证迁移

### 检查1: 配置加载

```bash
python -c "import config; print('APP_ID:', config.APP_ID[:10] + '...')"
```

**预期输出**：
```
APP_ID: cli_a990c6...
```

### 检查2: 查询功能

```bash
python main.py --query
```

**预期输出**：
```
============================================================
  表格统计信息
============================================================
活动项目库: 5 条记录
...
```

### 检查3: 实时监听

```bash
./start_realtime.sh
```

**预期输出**：
```
✓ Python环境检查通过
✓ 依赖包检查通过
✓ 配置文件检查通过
...
```

---

## 🐛 常见问题

### Q1: 运行时报错 "缺少必需的环境变量"

**原因**: `.env` 文件不存在或格式不正确

**解决**:
```bash
# 1. 检查文件是否存在
ls -la .env

# 2. 检查文件内容
cat .env

# 3. 重新创建
cp env.example .env
vim .env
```

### Q2: 配置正确但仍然报错

**可能原因**: 
- .env 文件有 BOM 头
- 配置中有特殊字符
- Python缓存问题

**解决**:
```bash
# 1. 删除 Python 缓存
rm -rf __pycache__

# 2. 重新安装依赖
pip install --upgrade python-dotenv

# 3. 测试
python main.py --query
```

### Q3: Git 显示 .env 文件被修改

**原因**: `.env` 文件被跟踪了

**解决**:
```bash
# 从 Git 移除（但保留本地文件）
git rm --cached .env

# 确认 .gitignore 包含 .env
echo ".env" >> .gitignore

# 提交
git commit -m "fix: 停止跟踪 .env 文件"
```

---

## 🔙 回滚方案

如果新配置有问题，可以暂时回滚：

### 方式1: 使用 Git

```bash
# 查看历史版本
git log --oneline

# 回滚到旧版本
git checkout <commit_id> config.py
```

### 方式2: 手动恢复

编辑 `config.py`，将硬编码的配置重新加回去（临时方案）。

---

## 📖 相关文档

- [项目结构说明](PROJECT_STRUCTURE.md)
- [设置指南](SETUP.md)
- [完整使用手册](USER_MANUAL.md)

---

## 🎉 迁移完成

**恭喜！** 你已成功迁移到新的配置系统。

新系统的优势：
- ✅ 更安全（敏感信息不在代码中）
- ✅ 更灵活（环境隔离）
- ✅ 更标准（符合12-Factor App）

---

**感谢使用晨光打卡系统！** 🌟

