#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
初始化实时监听状态文件
将当前所有原始记录标记为已处理，避免重复处理历史数据
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))


from src.feishu_api_client import get_feishu_client
import config
from datetime import datetime

def init_state():
    """初始化状态文件：将所有现有记录标记为已处理"""
    print("=" * 60)
    print("初始化实时监听状态")
    print("=" * 60)
    print("此操作会：")
    print("  1. 获取所有原始打卡记录")
    print("  2. 将它们的 record_id 写入 realtime_state.txt")
    print("  3. 之后实时监听只会处理新提交的记录")
    print("=" * 60)
    
    confirm = input("\n确认执行？(yes/no): ")
    if confirm.lower() != 'yes':
        print("已取消")
        return
    
    print("\n正在获取所有原始记录...")
    client = get_feishu_client()
    
    all_records = client.list_all_records(
        config.BITABLE_APP_TOKEN,
        config.TABLE_IDS["原始打卡记录"]
    )
    
    print(f"✓ 找到 {len(all_records)} 条记录")
    
    # 写入状态文件
    state_file = "realtime_state.txt"
    
    with open(state_file, 'w', encoding='utf-8') as f:
        f.write("# 晨光打卡实时监听状态文件\n")
        f.write("# 格式: 时间戳|record_id|学号|处理结果\n")
        f.write("# 此文件由系统自动维护，请勿手动编辑\n")
        f.write(f"# 初始化时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("#\n")
        
        for record in all_records:
            record_id = record.get('record_id')
            student_id = record.get('fields', {}).get('学号', 'unknown')
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            if record_id:
                f.write(f"{timestamp}|{record_id}|{student_id}|initialized\n")
    
    print(f"\n✓ 已将 {len(all_records)} 条记录写入 {state_file}")
    print("=" * 60)
    print("初始化完成！")
    print("现在可以启动实时监听：./start_realtime.sh")
    print("=" * 60)

if __name__ == "__main__":
    init_state()

