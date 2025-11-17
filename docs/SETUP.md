# 🚀 项目设置指南

快速开始使用晨光打卡自动化系统

---

## 📋 前提条件

- Python 3.8+
- 飞书应用凭证（APP_ID, APP_SECRET）
- 多维表格访问权限

---

## ⚡ 快速开始（5分钟）

### Step 1: 克隆项目

```bash
git clone <repository_url>
cd 晨光打卡处理
```

### Step 2: 安装依赖

```bash
pip install -r requirements.txt
```

### Step 3: 配置环境变量

```bash
# 复制配置模板
cp env.example .env

# 编辑配置文件
vim .env  # 或使用任何文本编辑器
```

填入真实配置：

```bash
# 飞书应用凭证
APP_ID=cli_xxxxxxxxxxxxxxxx
APP_SECRET=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# 多维表格Token
BITABLE_APP_TOKEN=xxxxxxxxxxxxxxxxxxxxxxxx

# 各表格ID
TABLE_ID_PROJECT_LIBRARY=tblxxxxxxxxxxxxxxxx
TABLE_ID_RAW_RECORDS=tblxxxxxxxxxxxxxxxx
TABLE_ID_DAILY_DETAILS=tblxxxxxxxxxxxxxxxx
TABLE_ID_DAILY_SUMMARY=tblxxxxxxxxxxxxxxxx
TABLE_ID_STUDENT_TOTAL=tblxxxxxxxxxxxxxxxx
```

### Step 4: 测试配置

```bash
python main.py --query
```

如果看到表格统计信息，说明配置成功！

---

## 📖 详细设置步骤

### 1. 获取飞书应用凭证

1. 登录[飞书开放平台](https://open.feishu.cn/)
2. 创建企业自建应用
3. 获取 `App ID` 和 `App Secret`
4. 开通权限：
   - `bitable:app`（多维表格读写）
   - `contact:user.base:readonly`（获取用户信息）

### 2. 获取多维表格信息

#### App Token
1. 打开多维表格
2. URL格式：`https://xxx.feishu.cn/base/XXXXXXXX?table=...`
3. `XXXXXXXX` 就是 `BITABLE_APP_TOKEN`

#### Table ID
1. 打开具体表格
2. URL格式：`https://xxx.feishu.cn/base/XXX?table=tblYYYYYYYY&...`
3. `tblYYYYYYYY` 就是 `TABLE_ID`

### 3. 配置文件说明

创建 `.env` 文件（项目根目录）：

```bash
# ==================== 飞书应用凭证 ====================
APP_ID=cli_a990c66f7634500b
APP_SECRET=T39dtd2pdaaFbEtSxq1B3bFsmxA7lN00

# ==================== 多维表格配置 ====================
BITABLE_APP_TOKEN=ComQbP1Pma6uyfsEyescNHE2nGb

# ==================== 各表格 Table ID ====================
TABLE_ID_PROJECT_LIBRARY=tblJqRglC2pGX8mK
TABLE_ID_RAW_RECORDS=tbl6dA8Qnny5aGWB
TABLE_ID_DAILY_DETAILS=tbl13p4Vcm1SlVrJ
TABLE_ID_DAILY_SUMMARY=tblQZnGfzhbeKh8u
TABLE_ID_STUDENT_TOTAL=tblclTVdt7t2R1gH
```

---

## 🧪 验证设置

### 测试1: 查询表格

```bash
python main.py --query
```

**预期输出**：
```
============================================================
  表格统计信息
============================================================
活动项目库: 5 条记录
原始打卡记录: 115 条记录
...
```

### 测试2: 分析数据

```bash
python main.py --analyze
```

**预期输出**：
```
============================================================
  数据质量分析
============================================================
总记录数: 115
有效记录: 112
...
```

---

## 🎯 首次使用

### 方式1: 处理历史数据（推荐）

如果多维表格中已有原始数据，但汇总表为空：

```bash
python main.py --process-history
```

### 方式2: 启动实时监听

如果要实时处理新提交：

```bash
# 先初始化状态（将现有记录标记为已处理）
python3 init_realtime_state.py

# 再启动实时监听
./start_realtime.sh
```

### 方式3: 修复重复数据

如果数据有重复：

```bash
python main.py --fix-duplicates
```

---

## 🔧 故障排查

### 问题1: ModuleNotFoundError: No module named 'dotenv'

**解决**：
```bash
pip install python-dotenv
```

### 问题2: ValueError: 缺少必需的环境变量

**原因**: `.env` 文件不存在或配置不正确

**解决**：
```bash
# 1. 检查文件是否存在
ls -la .env

# 2. 检查文件内容
cat .env

# 3. 确保没有多余空格
APP_ID=cli_xxxxx  # ✅ 正确
APP_ID = cli_xxx  # ❌ 错误（有空格）
```

### 问题3: API请求失败 (code=99991663)

**原因**: APP_ID 或 APP_SECRET 不正确

**解决**：
1. 登录[飞书开放平台](https://open.feishu.cn/)
2. 查看应用凭证
3. 重新复制到 `.env` 文件

### 问题4: API请求失败 (code=1254007)

**原因**: 多维表格 App Token 不正确或没有权限

**解决**：
1. 检查 `BITABLE_APP_TOKEN` 是否正确
2. 确认应用有多维表格读写权限
3. 确认飞书账号有表格访问权限

---

## 📚 下一步

设置完成后，可以：

1. **阅读完整使用手册**: `USER_MANUAL.md`
2. **启动实时监听**: `./start_realtime.sh`
3. **查看文档**: `docs/` 目录

---

## 🆘 获取帮助

### 查看帮助

```bash
python main.py --help
```

### 查看日志

```bash
# 主日志
tail -f chenguang_checkin.log

# 实时监听日志
tail -f realtime.log
```

### 常用命令

```bash
# 查询统计
python main.py --query

# 分析数据
python main.py --analyze

# 处理历史
python main.py --process-history

# 智能修复
python main.py --fix-duplicates

# 实时监听
./start_realtime.sh
```

---

## 📖 相关文档

- [项目结构说明](PROJECT_STRUCTURE.md)
- [完整使用手册](USER_MANUAL.md)
- [实时处理指南](REALTIME_GUIDE.md)
- [智能修复指南](SMART_FIX.md)

---

**设置完成！开始使用晨光打卡系统吧！** 🎉

