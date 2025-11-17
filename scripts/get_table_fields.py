"""
获取所有表格的字段信息
"""

from feishu_api_client import get_feishu_client
import config
import json

client = get_feishu_client()
app_token = config.BITABLE_APP_TOKEN

tables = {
    "活动项目库": config.TABLE_IDS["活动项目库"],
    "原始打卡记录": config.TABLE_IDS["原始打卡记录"],
    "每日打卡明细": config.TABLE_IDS["每日打卡明细"],
    "每日汇总表": config.TABLE_IDS["每日汇总表"],
    "学生总分表": config.TABLE_IDS["学生总分表"]
}

print("=" * 80)
print("获取所有表格的字段信息")
print("=" * 80)

all_fields_info = {}

for table_name, table_id in tables.items():
    print(f"\n【{table_name}】 (Table ID: {table_id})")
    print("-" * 80)
    
    try:
        fields = client.get_table_fields(app_token, table_id)
        
        all_fields_info[table_name] = []
        
        for field in fields:
            field_name = field.get('field_name', '未知')
            field_type = field.get('type', 0)
            field_id = field.get('field_id', '')
            is_primary = field.get('is_primary', False)
            
            # 类型映射
            type_map = {
                1: "文本",
                2: "数字", 
                3: "单选",
                4: "多选",
                5: "日期",
                7: "复选框",
                11: "人员",
                13: "电话",
                15: "超链接",
                17: "附件",
                18: "单向关联",
                19: "查找引用",
                20: "公式",
                21: "双向关联",
                22: "地理位置",
                23: "群组",
                1001: "创建时间",
                1002: "最后更新时间",
                1003: "创建人",
                1004: "修改人",
                1005: "自动编号"
            }
            
            type_name = type_map.get(field_type, f"未知类型({field_type})")
            primary_mark = " [主字段]" if is_primary else ""
            
            print(f"  - {field_name:20s} | 类型: {type_name:15s} | ID: {field_id}{primary_mark}")
            
            # 如果是关联字段，显示关联信息
            if field_type in [18, 21]:  # 单向或双向关联
                property_info = field.get('property', {})
                if field_type == 18:  # 单向关联
                    link_info = property_info.get('link', {})
                    linked_table_id = link_info.get('table_id', '')
                    print(f"    └─> 关联表格ID: {linked_table_id}")
            
            all_fields_info[table_name].append({
                'field_name': field_name,
                'field_id': field_id,
                'type': field_type,
                'type_name': type_name,
                'is_primary': is_primary,
                'raw': field
            })
        
        print(f"\n  共 {len(fields)} 个字段")
        
    except Exception as e:
        print(f"  ❌ 获取失败: {e}")

print("\n" + "=" * 80)
print("字段信息获取完成")
print("=" * 80)

# 保存到JSON文件
output_file = "table_fields_info.json"
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(all_fields_info, f, ensure_ascii=False, indent=2)

print(f"\n详细信息已保存到: {output_file}")

