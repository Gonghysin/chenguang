"""
触发器处理模块 (trigger_handler.py)
支持定时拉取模式，实时监听新的打卡记录
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Set
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
import time
import json
import os

from .utils import logger
from .feishu_api_client import get_feishu_client
from .data_processor import get_data_processor
from .data_integrity_checker import get_integrity_checker
import config


class RealtimeHandler:
    """实时处理器：定时拉取新记录"""
    
    def __init__(self, poll_interval_seconds: int = 30):
        """
        初始化实时处理器
        
        Args:
            poll_interval_seconds: 拉取间隔（秒），默认30秒
        """
        self.client = get_feishu_client()
        self.processor = get_data_processor()
        self.app_token = config.BITABLE_APP_TOKEN
        self.poll_interval = poll_interval_seconds
        
        # 数据一致性检查器
        self.integrity_checker = get_integrity_checker() if config.ENABLE_INTEGRITY_MONITOR else None
        
        # 状态文件：记录上次处理的记录ID，避免重复处理
        self.state_file = "realtime_state.txt"  # 改名避免与日志冲突
        self.processed_records: Set[str] = self._load_processed_records()
        
        # 调度器
        self.scheduler = None
        self.is_running = False
        
        logger.info(f"实时处理器初始化完成，拉取间隔: {poll_interval_seconds}秒")
        
        if self.integrity_checker:
            logger.info(f"数据一致性监控已启用，检查间隔: {config.INTEGRITY_CHECK_INTERVAL}秒")
    
    def _load_processed_records(self) -> Set[str]:
        """
        从状态文件加载已处理的记录ID
        
        Returns:
            set: 已处理的record_id集合
        """
        processed = set()
        
        if os.path.exists(self.state_file):
            try:
                with open(self.state_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#'):
                            # 格式: timestamp|record_id|student_id|result
                            parts = line.split('|')
                            if len(parts) >= 2:
                                record_id = parts[1]
                                processed.add(record_id)
                
                logger.info(f"从状态文件加载了 {len(processed)} 条已处理记录")
            except Exception as e:
                logger.error(f"加载状态文件失败: {e}")
        else:
            logger.info("状态文件不存在，将创建新文件")
            # 创建文件并写入header
            with open(self.state_file, 'w', encoding='utf-8') as f:
                f.write("# 晨光打卡处理历史记录\n")
                f.write("# 格式: 时间戳|record_id|学号|处理结果\n")
        
        return processed
    
    def _save_processed_record(self, record_id: str, student_id: str, success: bool):
        """
        将已处理的记录保存到状态文件
        
        Args:
            record_id: 记录ID
            student_id: 学号
            success: 是否成功
        """
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            result = "success" if success else "failed"
            
            with open(self.state_file, 'a', encoding='utf-8') as f:
                f.write(f"{timestamp}|{record_id}|{student_id}|{result}\n")
            
            # 添加到内存集合
            self.processed_records.add(record_id)
            
        except Exception as e:
            logger.error(f"保存处理记录失败: {e}")
    
    def _fetch_new_records(self) -> List[Dict]:
        """
        拉取新的原始打卡记录（未处理的）
        
        Returns:
            list: 新记录列表
        """
        try:
            # 获取所有原始记录
            all_records = self.client.list_all_records(
                self.app_token,
                config.TABLE_IDS["原始打卡记录"]
            )
            
            # 过滤出未处理的记录
            new_records = []
            for record in all_records:
                record_id = record.get('record_id')
                if record_id and record_id not in self.processed_records:
                    new_records.append(record)
            
            if new_records:
                logger.info(f"发现 {len(new_records)} 条新记录待处理")
            
            return new_records
            
        except Exception as e:
            logger.error(f"拉取新记录失败: {e}")
            return []
    
    def _run_integrity_check(self):
        """
        运行数据一致性检查的定时任务
        """
        if not self.integrity_checker:
            return
        
        logger.info("开始数据一致性检查...")
        
        try:
            results = self.integrity_checker.run_all_checks()
            
            # 记录检查结果到独立日志文件
            self._log_integrity_results(results)
            
        except Exception as e:
            logger.error(f"数据一致性检查失败: {e}", exc_info=True)
    
    def _log_integrity_results(self, results: Dict):
        """
        将数据一致性检查结果记录到独立日志文件
        
        Args:
            results: 检查结果
        """
        try:
            log_file = config.INTEGRITY_LOG_FILE
            
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write("\n" + "=" * 80 + "\n")
                f.write(f"检查时间: {results['timestamp']}\n")
                f.write(f"总问题数: {results['summary']['total_issues']}\n")
                f.write(f"已修复数: {results['summary']['total_fixed']}\n")
                f.write(f"检查耗时: {results['summary']['elapsed_time']:.2f}秒\n")
                f.write("-" * 80 + "\n")
                
                for check in results['checks']:
                    f.write(f"  [{check['check_name']}]\n")
                    f.write(f"    发现问题: {check['issues_found']}\n")
                    f.write(f"    已修复: {check['issues_fixed']}\n")
                    if check.get('details'):
                        f.write(f"    详情: {', '.join(str(d) for d in check['details'][:5])}\n")
                    if check.get('error'):
                        f.write(f"    错误: {check['error']}\n")
                
                f.write("=" * 80 + "\n")
            
        except Exception as e:
            logger.error(f"记录检查结果失败: {e}")
    
    def _process_new_records(self):
        """
        处理新记录的定时任务
        """
        logger.debug("开始检查新记录...")
        
        try:
            # 获取新记录
            new_records = self._fetch_new_records()
            
            if not new_records:
                logger.debug("没有新记录需要处理")
                return
            
            # 逐条处理
            success_count = 0
            failed_count = 0
            
            for i, record in enumerate(new_records, 1):
                record_id = record.get('record_id')
                student_id = record.get('fields', {}).get('学号', 'unknown')
                
                try:
                    logger.info(f"处理新记录 [{i}/{len(new_records)}]: {record_id}")
                    
                    # 调用数据处理器处理记录
                    result = self.processor.process_raw_record(record)
                    
                    if result.get('success'):
                        success_count += 1
                        self._save_processed_record(record_id, student_id, True)
                        logger.info(f"✓ 记录处理成功: {record_id}")
                    else:
                        failed_count += 1
                        self._save_processed_record(record_id, student_id, False)
                        logger.warning(f"✗ 记录处理失败: {record_id}, 原因: {result.get('reason', 'unknown')}")
                    
                except Exception as e:
                    failed_count += 1
                    logger.error(f"✗ 处理记录 {record_id} 时发生异常: {e}", exc_info=True)
                    self._save_processed_record(record_id, student_id, False)
            
            # 输出统计
            logger.info(f"本轮处理完成: 成功 {success_count}, 失败 {failed_count}")
            
        except Exception as e:
            logger.error(f"处理新记录任务失败: {e}", exc_info=True)
    
    def start(self):
        """
        启动实时监听（定时拉取模式）
        """
        if self.is_running:
            logger.warning("实时处理器已在运行中")
            return
        
        logger.info("=" * 60)
        logger.info("启动实时处理器（定时拉取模式）")
        logger.info(f"拉取间隔: {self.poll_interval} 秒")
        logger.info(f"状态文件: {self.state_file}")
        if self.integrity_checker:
            logger.info(f"数据一致性监控: 已启用（每{config.INTEGRITY_CHECK_INTERVAL}秒检查一次）")
        else:
            logger.info("数据一致性监控: 未启用")
        logger.info("=" * 60)
        
        # 创建调度器
        self.scheduler = BackgroundScheduler()
        
        # 添加定时任务1：处理新记录
        self.scheduler.add_job(
            func=self._process_new_records,
            trigger=IntervalTrigger(seconds=self.poll_interval),
            id='process_new_records',
            name='处理新打卡记录',
            replace_existing=True
        )
        
        # 添加定时任务2：数据一致性检查（如果启用）
        if self.integrity_checker:
            self.scheduler.add_job(
                func=self._run_integrity_check,
                trigger=IntervalTrigger(seconds=config.INTEGRITY_CHECK_INTERVAL),
                id='integrity_check',
                name='数据一致性检查',
                replace_existing=True
            )
            logger.info("✓ 数据一致性检查任务已添加")
        
        # 启动调度器
        self.scheduler.start()
        self.is_running = True
        
        logger.info("✓ 实时处理器已启动，正在监听新记录...")
        
        # 立即执行一次（不等待第一个间隔）
        logger.info("立即执行首次检查...")
        self._process_new_records()
        
        try:
            # 保持运行
            while self.is_running:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("\n收到中断信号，正在停止...")
            self.stop()
    
    def stop(self):
        """
        停止实时监听
        """
        if not self.is_running:
            logger.warning("实时处理器未在运行")
            return
        
        logger.info("正在停止实时处理器...")
        
        if self.scheduler:
            self.scheduler.shutdown(wait=True)
        
        self.is_running = False
        
        logger.info("✓ 实时处理器已停止")
        logger.info(f"共处理了 {len(self.processed_records)} 条记录")
    
    def get_status(self) -> Dict:
        """
        获取当前状态
        
        Returns:
            dict: 状态信息
        """
        return {
            "is_running": self.is_running,
            "poll_interval": self.poll_interval,
            "processed_count": len(self.processed_records),
            "state_file": self.state_file,
            "scheduler_jobs": len(self.scheduler.get_jobs()) if self.scheduler else 0
        }


# 创建全局实例
_global_handler = None

def get_realtime_handler(poll_interval: int = 30) -> RealtimeHandler:
    """
    获取全局实时处理器实例（单例模式）
    
    Args:
        poll_interval: 拉取间隔（秒）
        
    Returns:
        RealtimeHandler: 实时处理器实例
    """
    global _global_handler
    if _global_handler is None:
        _global_handler = RealtimeHandler(poll_interval)
    return _global_handler


if __name__ == "__main__":
    # 测试代码
    print("启动实时处理器测试...")
    print("=" * 60)
    
    try:
        handler = RealtimeHandler(poll_interval=10)  # 测试时10秒一次
        handler.start()
    except KeyboardInterrupt:
        print("\n测试结束")

