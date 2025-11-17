"""
主程序模块 (main.py)
程序入口，提供历史数据处理、查询统计等功能
"""

import argparse
import sys
from datetime import datetime
from typing import Dict, List
from src.utils import logger, safe_get_field
from src.feishu_api_client import get_feishu_client
from src.data_processor import get_data_processor
from src.trigger_handler import get_realtime_handler
from src.data_integrity_checker import get_integrity_checker
import config


class ChenguangCheckinSystem:
    """晨光打卡系统主类"""
    
    def __init__(self):
        """初始化系统"""
        self.client = get_feishu_client()
        self.processor = get_data_processor()
        self.app_token = config.BITABLE_APP_TOKEN
        
        logger.info("=" * 60)
        logger.info("晨光打卡自动化系统启动")
        logger.info("=" * 60)
    
    def query_raw_records(self) -> List[Dict]:
        """
        查询原始打卡记录（只读操作）
        
        Returns:
            list: 原始记录列表
        """
        logger.info("正在查询原始打卡记录...")
        
        try:
            records = self.client.list_all_records(
                self.app_token,
                config.TABLE_IDS["原始打卡记录"]
            )
            
            logger.info(f"共查询到 {len(records)} 条原始打卡记录")
            return records
            
        except Exception as e:
            logger.error(f"查询原始记录失败: {e}")
            raise
    
    def query_table_summary(self):
        """
        查询各表格的记录数量统计
        """
        logger.info("\n" + "=" * 60)
        logger.info("表格记录统计")
        logger.info("=" * 60)
        
        tables = {
            "活动项目库": config.TABLE_IDS["活动项目库"],
            "原始打卡记录": config.TABLE_IDS["原始打卡记录"],
            "每日打卡明细": config.TABLE_IDS["每日打卡明细"],
            "每日汇总表": config.TABLE_IDS["每日汇总表"],
            "学生总分表": config.TABLE_IDS["学生总分表"]
        }
        
        summary = {}
        
        for table_name, table_id in tables.items():
            try:
                records = self.client.list_all_records(self.app_token, table_id)
                count = len(records)
                summary[table_name] = count
                logger.info(f"{table_name:12s}: {count:4d} 条记录")
            except Exception as e:
                logger.error(f"查询 {table_name} 失败: {e}")
                summary[table_name] = -1
        
        logger.info("=" * 60)
        return summary
    
    def analyze_raw_records(self, records: List[Dict]) -> Dict:
        """
        分析原始打卡记录的数据质量
        
        Args:
            records: 原始记录列表
            
        Returns:
            dict: 分析结果统计
        """
        logger.info("\n正在分析原始记录数据质量...")
        
        total = len(records)
        valid = 0
        missing_student_id = 0
        missing_projects = 0
        students = set()
        dates = set()
        
        for record in records:
            fields = record.get('fields', {})
            
            student_id = fields.get('学号')
            projects_raw = fields.get('打卡项目', [])
            submit_time = fields.get('提交时间')
            
            # 处理项目字段
            projects = []
            if isinstance(projects_raw, list):
                for item in projects_raw:
                    if isinstance(item, dict):
                        project_name = item.get('text') or item.get('name')
                        if project_name:
                            projects.append(project_name)
            
            # 统计
            if not student_id:
                missing_student_id += 1
                continue
            
            if not projects:
                missing_projects += 1
                continue
            
            valid += 1
            students.add(student_id)
            
            if submit_time:
                from src.utils import parse_feishu_timestamp, format_date
                date = format_date(parse_feishu_timestamp(submit_time))
                dates.add(date)
        
        result = {
            "total": total,
            "valid": valid,
            "missing_student_id": missing_student_id,
            "missing_projects": missing_projects,
            "unique_students": len(students),
            "date_range": len(dates)
        }
        
        logger.info(f"  总记录数: {total}")
        logger.info(f"  有效记录: {valid}")
        logger.info(f"  缺少学号: {missing_student_id}")
        logger.info(f"  缺少项目: {missing_projects}")
        logger.info(f"  涉及学生: {len(students)} 人")
        logger.info(f"  涉及日期: {len(dates)} 天")
        
        return result
    
    def clear_summary_tables(self, confirm: bool = False):
        """
        清空汇总表（每日打卡明细、每日汇总表、学生总分表）
        
        ⚠️ 注意：此操作不可逆！原始打卡记录不会被删除。
        
        Args:
            confirm: 是否确认删除，必须为 True 才执行
        """
        if not confirm:
            logger.warning("清空汇总表需要确认，请设置 confirm=True")
            return
        
        logger.warning("\n" + "!" * 60)
        logger.warning("警告：即将清空所有汇总表")
        logger.warning("!" * 60)
        
        # 要清空的表格（不包括原始打卡记录和活动项目库）
        tables_to_clear = {
            "每日打卡明细": config.TABLE_IDS["每日打卡明细"],
            "每日汇总表": config.TABLE_IDS["每日汇总表"],
            "学生总分表": config.TABLE_IDS["学生总分表"]
        }
        
        total_deleted = 0
        
        for table_name, table_id in tables_to_clear.items():
            try:
                logger.info(f"\n正在清空 {table_name}...")
                
                # 获取所有记录
                records = self.client.list_all_records(self.app_token, table_id)
                
                if not records:
                    logger.info(f"  {table_name} 已经是空的")
                    continue
                
                # 提取所有记录 ID
                record_ids = [record.get('record_id') for record in records if record.get('record_id')]
                
                logger.info(f"  找到 {len(record_ids)} 条记录")
                
                # 批量删除
                deleted_count = self.client.batch_delete_records(
                    self.app_token,
                    table_id,
                    record_ids
                )
                
                total_deleted += deleted_count
                logger.info(f"  ✓ {table_name} 已清空 {deleted_count} 条记录")
                
            except Exception as e:
                logger.error(f"清空 {table_name} 失败: {e}")
        
        logger.info(f"\n汇总表清空完成，共删除 {total_deleted} 条记录")
    
    def process_history_dry_run(self) -> Dict:
        """
        模拟处理历史数据（只读不写，用于测试）
        
        Returns:
            dict: 处理统计信息
        """
        logger.info("\n" + "=" * 60)
        logger.info("开始模拟处理历史数据（只读模式）")
        logger.info("=" * 60)
        
        try:
            # 查询原始记录
            raw_records = self.query_raw_records()
            
            if not raw_records:
                logger.warning("没有找到原始打卡记录")
                return {"total": 0}
            
            # 分析数据质量
            analysis = self.analyze_raw_records(raw_records)
            
            # 模拟处理流程
            logger.info("\n开始模拟处理流程...")
            
            total = len(raw_records)
            will_process = 0
            will_skip = 0
            
            for i, record in enumerate(raw_records, 1):
                if i % 10 == 0:
                    logger.info(f"  模拟进度: {i}/{total}")
                
                fields = record.get('fields', {})
                student_id = fields.get('学号')
                projects_raw = fields.get('打卡项目', [])
                
                # 处理项目字段
                projects = []
                if isinstance(projects_raw, list):
                    for item in projects_raw:
                        if isinstance(item, dict):
                            project_name = item.get('text') or item.get('name')
                            if project_name:
                                projects.append(project_name)
                
                if student_id and projects:
                    will_process += 1
                else:
                    will_skip += 1
            
            result = {
                "total": total,
                "will_process": will_process,
                "will_skip": will_skip,
                "analysis": analysis
            }
            
            logger.info("\n" + "=" * 60)
            logger.info("模拟处理完成")
            logger.info(f"  总记录数: {total}")
            logger.info(f"  将处理: {will_process}")
            logger.info(f"  将跳过: {will_skip}")
            logger.info("=" * 60)
            
            return result
            
        except Exception as e:
            logger.error(f"模拟处理失败: {e}")
            raise
    
    def process_history(self, dry_run: bool = False) -> Dict:
        """
        处理历史数据（实际执行）
        
        Args:
            dry_run: 如果为 True，只模拟不实际执行
            
        Returns:
            dict: 处理统计信息
        """
        if dry_run:
            return self.process_history_dry_run()
        
        logger.info("\n" + "=" * 60)
        logger.info("开始处理历史数据")
        logger.info("=" * 60)
        
        try:
            # 调用数据处理器的批量处理方法
            result = self.processor.process_all_raw_records()
            
            logger.info("\n" + "=" * 60)
            logger.info("历史数据处理完成")
            logger.info(f"  总记录数: {result['total']}")
            logger.info(f"  成功处理: {result['success']}")
            logger.info(f"  失败数量: {result['failed']}")
            logger.info(f"  跳过数量: {result['skipped']}")
            logger.info("=" * 60)
            
            return result
            
        except Exception as e:
            logger.error(f"处理历史数据失败: {e}")
            raise
    
    def show_welcome(self):
        """显示欢迎信息"""
        print("\n" + "=" * 60)
        print("        晨光打卡自动化系统")
        print("=" * 60)
        print(f"启动时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"App Token: {self.app_token[:20]}...")
        print("=" * 60 + "\n")


def main():
    """主程序入口"""
    parser = argparse.ArgumentParser(
        description='晨光打卡自动化系统',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python main.py --query              # 查询表格统计
  python main.py --dry-run            # 模拟处理历史数据（只读）
  python main.py --process-history    # 实际处理历史数据（写入）
  python main.py --fix-duplicates     # 智能修复重复记录（推荐！）
  python main.py --update-stats       # 批量更新所有学生的打卡统计
  python main.py --realtime           # 启动实时监听模式（定时拉取）
  python main.py --analyze            # 分析原始记录数据质量
        """
    )
    
    parser.add_argument(
        '--query', '-q',
        action='store_true',
        help='查询各表格的记录数量统计'
    )
    
    parser.add_argument(
        '--analyze', '-a',
        action='store_true',
        help='分析原始打卡记录的数据质量'
    )
    
    parser.add_argument(
        '--dry-run', '-d',
        action='store_true',
        help='模拟处理历史数据（只读不写）'
    )
    
    parser.add_argument(
        '--process-history', '-p',
        action='store_true',
        help='实际处理历史数据（写入汇总表）'
    )
    
    parser.add_argument(
        '--clear-summary',
        action='store_true',
        help='清空所有汇总表（不影响原始记录）'
    )
    
    parser.add_argument(
        '--fix-duplicates',
        action='store_true',
        help='智能修复重复记录（不清空数据，仅删除重复）'
    )
    
    parser.add_argument(
        '--realtime', '-r',
        action='store_true',
        help='启动实时监听模式（每30秒检查新记录）'
    )
    
    parser.add_argument(
        '--poll-interval',
        type=int,
        default=30,
        help='实时模式的拉取间隔（秒），默认30秒'
    )
    
    parser.add_argument(
        '--update-stats',
        action='store_true',
        help='批量更新所有学生的打卡统计（总天数、连续天数）'
    )
    
    args = parser.parse_args()
    
    # 如果没有任何参数，显示帮助
    if len(sys.argv) == 1:
        parser.print_help()
        return
    
    try:
        # 初始化系统
        system = ChenguangCheckinSystem()
        system.show_welcome()
        
        # 执行相应的操作
        if args.query:
            system.query_table_summary()
        
        if args.analyze:
            records = system.query_raw_records()
            system.analyze_raw_records(records)
        
        if args.dry_run:
            system.process_history_dry_run()
        
        if args.process_history:
            # 实际处理前再次确认
            print("\n" + "!" * 60)
            print("警告：即将实际处理历史数据并写入汇总表")
            print("!" * 60)
            confirm = input("确认继续？(yes/no): ")
            
            if confirm.lower() == 'yes':
                system.process_history(dry_run=False)
            else:
                logger.info("用户取消操作")
        
        if args.fix_duplicates:
            # 智能修复重复记录
            print("\n" + "=" * 60)
            print("智能修复重复记录")
            print("=" * 60)
            print("此操作会：")
            print("  ✓ 检查每日明细表的重复项目记录")
            print("  ✓ 检查每日汇总表的重复记录")
            print("  ✓ 检查学生总分表的重复记录")
            print("  ✓ 保留最早的记录，删除重复的记录")
            print("  ✓ 不会清空所有数据，只删除重复")
            print("=" * 60)
            confirm = input("\n确认执行智能修复？(yes/no): ")
            
            if confirm.lower() == 'yes':
                checker = get_integrity_checker()
                results = checker.run_all_checks()
                
                print("\n" + "=" * 60)
                print("修复完成！")
                print("=" * 60)
                print(f"发现问题: {results['summary']['total_issues']}")
                print(f"已修复: {results['summary']['total_fixed']}")
                print(f"耗时: {results['summary']['elapsed_time']:.2f}秒")
                print("\n详细结果已保存到: integrity_check.log")
                print("=" * 60)
            else:
                logger.info("用户取消操作")
        
        if args.clear_summary:
            print("\n" + "!" * 60)
            print("警告：即将清空所有汇总表（不影响原始记录）")
            print("!" * 60)
            confirm = input("确认继续？(yes/no): ")
            
            if confirm.lower() == 'yes':
                system.clear_summary_tables(confirm=True)
            else:
                logger.info("用户取消操作")
        
        if args.update_stats:
            # 批量更新所有学生的打卡统计
            print("\n" + "=" * 60)
            print("批量更新打卡统计")
            print("=" * 60)
            print("此操作会：")
            print("  ✓ 一次性获取所有每日汇总数据")
            print("  ✓ 批量计算每个学生的总打卡天数")
            print("  ✓ 批量计算每个学生的当前连续打卡天数")
            print("  ✓ 批量计算每个学生的最高连续打卡天数")
            print("  ✓ 批量更新学生总分表")
            print("=" * 60)
            confirm = input("\n确认执行？(yes/no): ")
            
            if confirm.lower() == 'yes':
                import time
                start_time = time.time()
                
                processor = get_data_processor()
                
                print("\n正在获取数据...")
                
                # 1. 获取所有学生
                all_students = processor.client.list_all_records(
                    processor.app_token,
                    config.TABLE_IDS["学生总分表"]
                )
                print(f"✓ 找到 {len(all_students)} 个学生")
                
                # 2. 一次性获取所有每日汇总记录（关键优化！）
                print("✓ 正在获取所有每日汇总记录...")
                all_summaries = processor.client.list_all_records(
                    processor.app_token,
                    config.TABLE_IDS["每日汇总表"]
                )
                print(f"✓ 获取到 {len(all_summaries)} 条每日汇总记录")
                
                # 3. 批量计算所有学生的统计（内存计算，超快！）
                print("✓ 正在批量计算统计...")
                stats_map = processor._calculate_checkin_stats_batch(all_summaries)
                
                # 4. 批量更新学生记录
                print(f"\n开始更新 {len(all_students)} 个学生...")
                success_count = 0
                failed_count = 0
                
                for i, student in enumerate(all_students, 1):
                    student_id = safe_get_field(student, "学号")
                    student_name = safe_get_field(student, "姓名")
                    
                    if not student_id:
                        logger.warning(f"跳过无学号的记录")
                        continue
                    
                    try:
                        # 从预计算的结果中获取统计
                        total_days, continuous_days, max_continuous_days = stats_map.get(
                            student_id, 
                            (0, 0, 0)
                        )
                        
                        print(f"[{i}/{len(all_students)}] {student_name}: "
                              f"总{total_days}天, 当前连续{continuous_days}天, 最高连续{max_continuous_days}天")
                        
                        # 更新记录
                        record_id = student.get('record_id')
                        if record_id:
                            processor.client.update_record(
                                processor.app_token,
                                config.TABLE_IDS["学生总分表"],
                                record_id,
                                {
                                    "总打卡天数": total_days,
                                    "连续打卡天数": continuous_days,
                                    "最高连续打卡天数": max_continuous_days
                                }
                            )
                        success_count += 1
                    except Exception as e:
                        logger.error(f"更新失败: {e}")
                        failed_count += 1
                
                elapsed_time = time.time() - start_time
                
                print("\n" + "=" * 60)
                print("✅ 更新完成！")
                print("=" * 60)
                print(f"成功: {success_count}")
                print(f"失败: {failed_count}")
                print(f"耗时: {elapsed_time:.2f} 秒")
                print("=" * 60)
            else:
                logger.info("用户取消操作")
        
        if args.realtime:
            # 启动实时监听模式
            logger.info("\n" + "=" * 60)
            logger.info("启动实时监听模式")
            logger.info(f"拉取间隔: {args.poll_interval} 秒")
            logger.info("按 Ctrl+C 停止监听")
            logger.info("=" * 60)
            
            handler = get_realtime_handler(poll_interval=args.poll_interval)
            handler.start()
        
        logger.info("\n程序执行完成")
        
    except KeyboardInterrupt:
        logger.info("\n\n用户中断程序")
    except Exception as e:
        logger.error(f"\n程序执行出错: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()

