"""
测试各表格的读写权限
"""

from feishu_api_client import get_feishu_client
import config

client = get_feishu_client()
app_token = config.BITABLE_APP_TOKEN

tables = {
    "活动项目库": config.TABLE_IDS["活动项目库"],
    "原始打卡记录": config.TABLE_IDS["原始打卡记录"],
    "每日打卡明细": config.TABLE_IDS["每日打卡明细"],
    "每日汇总表": config.TABLE_IDS["每日汇总表"],
    "学生总分表": config.TABLE_IDS["学生总分表"]
}

print("=" * 60)
print("测试各表格权限")
print("=" * 60)

for table_name, table_id in tables.items():
    print(f"\n【{table_name}】")
    
    # 测试读取权限
    try:
        result = client.list_records(app_token, table_id, page_size=1)
        print(f"  ✅ 读取权限: OK (找到 {len(result['items'])} 条记录)")
    except Exception as e:
        print(f"  ❌ 读取权限: FAIL - {str(e)[:50]}")
    
    # 测试写入权限（只测试不实际写入）
    try:
        # 构造一个测试字段
        test_fields = {"测试字段": "测试值"}
        print(f"  ⏸️  写入权限: 跳过测试（避免写入数据）")
    except Exception as e:
        print(f"  ❌ 写入权限: FAIL - {str(e)[:50]}")

print("\n" + "=" * 60)
print("测试完成")
print("=" * 60)

