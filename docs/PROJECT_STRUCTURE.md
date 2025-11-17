# 📁 项目结构说明

## 🎯 标准化改造

项目已按照 GitHub 标准规范整理，敏感信息已迁移到 `.env` 文件。

---

## 📂 目录结构

```
晨光打卡处理/
├── .env                          # 敏感配置文件（不提交到Git）⚠️
├── env.example                   # 配置文件模板
├── .gitignore                    # Git忽略规则
├── README.md                     # 项目说明
├── requirements.txt              # Python依赖包
├── config.py                     # 配置管理（从.env读取）
├── main.py                       # 主程序入口
│
├── 核心模块/
│   ├── feishu_api_client.py     # 飞书API客户端
│   ├── data_processor.py         # 数据处理器
│   ├── trigger_handler.py        # 实时监听处理器
│   ├── data_integrity_checker.py # 数据一致性检查
│   └── utils.py                  # 工具函数
│
├── 脚本目录/
│   ├── start_realtime.sh         # 启动实时监听
│   ├── stop_realtime.sh          # 停止实时监听
│   └── init_realtime_state.py    # 初始化状态文件
│
├── 文档目录/
│   ├── USER_MANUAL.md            # 完整使用手册
│   ├── SMART_FIX.md              # 智能修复指南
│   ├── REALTIME_GUIDE.md         # 实时处理指南
│   ├── MONITORING_GUIDE.md       # 数据监控指南
│   ├── CHECKIN_STATS_GUIDE.md    # 打卡统计说明
│   ├── STATS_UPDATE_GUIDE.md     # 统计更新指南
│   ├── URGENT_FIX.md             # 紧急修复指南
│   └── PROJECT_STRUCTURE.md      # 本文件
│
├── 数据文件/（Git忽略）
│   ├── table_fields_info.json    # 表格字段信息
│   ├── chenguang_checkin.log     # 主日志
│   ├── realtime.log              # 实时监听日志
│   ├── realtime_state.txt        # 已处理记录状态
│   └── integrity_check.log       # 数据一致性日志
│
└── 其他/
    ├── .DS_Store                 # macOS系统文件（已忽略）
    └── __pycache__/              # Python缓存（已忽略）
```

---

## 🔐 环境变量配置

### Step 1: 创建 .env 文件

```bash
# 复制模板
cp env.example .env

# 或手动创建
touch .env
```

### Step 2: 填入真实配置

编辑 `.env` 文件：

```bash
# 飞书应用凭证
APP_ID=cli_a990c66f7634500b
APP_SECRET=T39dtd2pdaaFbEtSxq1B3bFsmxA7lN00

# 多维表格Token
BITABLE_APP_TOKEN=ComQbP1Pma6uyfsEyescNHE2nGb

# 各表格ID
TABLE_ID_PROJECT_LIBRARY=tblJqRglC2pGX8mK
TABLE_ID_RAW_RECORDS=tbl6dA8Qnny5aGWB
TABLE_ID_DAILY_DETAILS=tbl13p4Vcm1SlVrJ
TABLE_ID_DAILY_SUMMARY=tblQZnGfzhbeKh8u
TABLE_ID_STUDENT_TOTAL=tblclTVdt7t2R1gH
```

### Step 3: 安装新依赖

```bash
pip install python-dotenv
# 或
pip install -r requirements.txt
```

---

## 🚨 重要注意事项

### 1. .env 文件安全

⚠️ **永远不要提交 .env 到 Git！**

```bash
# 已添加到 .gitignore：
.env
config_local.py
```

### 2. 如何分享配置

✅ **分享 `env.example`**（模板，不含真实值）
❌ **不要分享 `.env`**（包含真实凭证）

### 3. 团队协作

团队成员需要：
1. 克隆代码
2. 复制 `env.example` 为 `.env`
3. 向管理员索要真实的配置值
4. 填入自己的 `.env` 文件

---

## 📝 文件说明

### 核心配置

| 文件 | 作用 | Git跟踪 |
|------|------|--------|
| `.env` | 真实配置（敏感） | ❌ 不跟踪 |
| `env.example` | 配置模板 | ✅ 跟踪 |
| `config.py` | 配置管理 | ✅ 跟踪 |
| `.gitignore` | 忽略规则 | ✅ 跟踪 |

### 核心模块

| 文件 | 作用 | 行数 |
|------|------|------|
| `main.py` | 主入口 | ~600 |
| `feishu_api_client.py` | API客户端 | ~400 |
| `data_processor.py` | 数据处理 | ~850 |
| `trigger_handler.py` | 实时监听 | ~360 |
| `data_integrity_checker.py` | 数据检查 | ~500 |
| `utils.py` | 工具函数 | ~240 |

### 文档

| 文档 | 说明 |
|------|------|
| `README.md` | 项目概览 |
| `USER_MANUAL.md` | 完整使用手册⭐ |
| `SMART_FIX.md` | 智能修复指南 |
| `REALTIME_GUIDE.md` | 实时处理指南 |
| `MONITORING_GUIDE.md` | 数据监控指南 |
| `CHECKIN_STATS_GUIDE.md` | 打卡统计说明 |
| `STATS_UPDATE_GUIDE.md` | 统计更新指南 |
| `URGENT_FIX.md` | 紧急修复指南 |

---

## 🔄 迁移步骤（如果你是从旧版升级）

### Step 1: 备份当前配置

```bash
# 记录当前 config.py 中的真实配置值
grep "APP_ID\|APP_SECRET\|BITABLE_APP_TOKEN" config.py
```

### Step 2: 拉取最新代码

```bash
git pull origin main
```

### Step 3: 创建 .env 文件

```bash
# 复制模板
cp env.example .env

# 填入刚才备份的真实配置
vim .env
```

### Step 4: 安装新依赖

```bash
pip install python-dotenv
```

### Step 5: 测试

```bash
# 测试配置是否正确
python main.py --query
```

---

## ✅ 改造完成检查清单

- [x] **.env** - 真实配置已迁移
- [x] **env.example** - 模板文件已创建
- [x] **.gitignore** - 忽略规则已添加
- [x] **config.py** - 已改用环境变量
- [x] **requirements.txt** - 已添加python-dotenv
- [x] **文档整理** - 已按功能分类

---

## 📞 常见问题

### Q1: 运行时报错 "缺少必需的环境变量"

**原因**: 没有创建 `.env` 文件或文件内容不正确。

**解决**:
```bash
# 1. 检查文件是否存在
ls -la .env

# 2. 检查文件内容
cat .env

# 3. 确保格式正确（无空格、无引号）
APP_ID=cli_xxxxxx  # ✅ 正确
APP_ID = "cli_xxx" # ❌ 错误
```

### Q2: 如何查看当前配置

```bash
# 查看环境变量（不显示真实值）
python -c "import config; print('APP_ID:', config.APP_ID[:10] + '...')"
```

### Q3: 如何重置配置

```bash
# 1. 删除旧的 .env
rm .env

# 2. 复制模板
cp env.example .env

# 3. 重新填入配置
vim .env
```

---

## 🎉 改造优势

### 安全性
- ✅ 敏感信息不再硬编码
- ✅ 不会意外提交到Git
- ✅ 符合安全最佳实践

### 团队协作
- ✅ 每个人有独立配置
- ✅ 不会互相覆盖
- ✅ 易于本地开发测试

### 部署
- ✅ 生产/测试环境隔离
- ✅ 配置管理更灵活
- ✅ 符合12-Factor App标准

---

**项目结构整理完成！** 🎊

如需帮助，请查看 [完整使用手册](USER_MANUAL.md)

