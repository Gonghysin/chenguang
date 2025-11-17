"""
数据一致性检查模块 (data_integrity_checker.py)
定时检查表格数据的完整性和一致性，发现问题并自动修复
"""

from datetime import datetime
from typing import Dict, List, Tuple, Set
from collections import defaultdict
import time

from .utils import logger, safe_get_field
from .feishu_api_client import get_feishu_client
import config


class DataIntegrityChecker:
    """数据一致性检查器"""
    
    def __init__(self):
        """初始化检查器"""
        self.client = get_feishu_client()
        self.app_token = config.BITABLE_APP_TOKEN
        
        # 统计信息
        self.stats = {
            "total_checks": 0,
            "issues_found": 0,
            "issues_fixed": 0,
            "last_check_time": None
        }
        
        logger.info("数据一致性检查器初始化完成")
    
    def run_all_checks(self) -> Dict:
        """
        运行所有已启用的检查
        
        Returns:
            dict: 检查结果汇总
        """
        logger.info("=" * 60)
        logger.info("开始数据一致性检查")
        logger.info("=" * 60)
        
        start_time = time.time()
        results = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "checks": []
        }
        
        # 检查1: 每日汇总表重复记录
        if config.INTEGRITY_CHECKS.get("daily_summary_duplicates", True):
            result = self._check_daily_summary_duplicates()
            results["checks"].append(result)
        
        # 检查2: 学生总分表重复记录
        if config.INTEGRITY_CHECKS.get("student_total_duplicates", True):
            result = self._check_student_total_duplicates()
            results["checks"].append(result)
        
        # 检查3: 每日明细表项目为空
        if config.INTEGRITY_CHECKS.get("detail_empty_project", True):
            result = self._check_detail_empty_project()
            results["checks"].append(result)
        
        # 检查4: 每日明细表学号为空
        if config.INTEGRITY_CHECKS.get("detail_empty_student", True):
            result = self._check_detail_empty_student()
            results["checks"].append(result)
        
        # 检查5: 每日明细表项目重复（关键！）
        if config.INTEGRITY_CHECKS.get("detail_duplicate_projects", True):
            result = self._check_detail_duplicate_projects()
            results["checks"].append(result)
        
        # 统计结果
        total_issues = sum(r["issues_found"] for r in results["checks"])
        total_fixed = sum(r["issues_fixed"] for r in results["checks"])
        
        elapsed_time = time.time() - start_time
        
        logger.info("=" * 60)
        logger.info(f"数据一致性检查完成，耗时 {elapsed_time:.2f}秒")
        logger.info(f"  发现问题: {total_issues}")
        logger.info(f"  已修复: {total_fixed}")
        logger.info("=" * 60)
        
        # 更新统计
        self.stats["total_checks"] += 1
        self.stats["issues_found"] += total_issues
        self.stats["issues_fixed"] += total_fixed
        self.stats["last_check_time"] = results["timestamp"]
        
        results["summary"] = {
            "total_issues": total_issues,
            "total_fixed": total_fixed,
            "elapsed_time": elapsed_time
        }
        
        return results
    
    def _check_daily_summary_duplicates(self) -> Dict:
        """
        检查每日汇总表中是否有重复记录
        规则：每个学生每天只应该有1条记录
        
        Returns:
            dict: 检查结果
        """
        logger.info("检查1: 每日汇总表重复记录...")
        
        try:
            # 获取所有记录
            records = self.client.list_all_records(
                self.app_token,
                config.TABLE_IDS["每日汇总表"]
            )
            
            # 按 (学号, 日期) 分组
            groups = defaultdict(list)
            for record in records:
                student_id = safe_get_field(record, "学号")
                date = safe_get_field(record, "打卡日期")
                
                if student_id and date:
                    key = f"{student_id}:{date}"
                    groups[key].append(record)
            
            # 找出重复的记录
            duplicates = []
            for key, group in groups.items():
                if len(group) > 1:
                    duplicates.append({
                        "key": key,
                        "count": len(group),
                        "records": group
                    })
            
            issues_found = len(duplicates)
            issues_fixed = 0
            
            if duplicates:
                logger.warning(f"发现 {issues_found} 组重复记录")
                
                # 自动修复
                if config.AUTO_FIX_INTEGRITY_ISSUES:
                    for dup in duplicates:
                        fixed = self._fix_daily_summary_duplicate(dup)
                        if fixed:
                            issues_fixed += 1
                    
                    logger.info(f"已修复 {issues_fixed}/{issues_found} 组重复记录")
                else:
                    logger.warning("自动修复已禁用，请手动处理")
            else:
                logger.info("✓ 未发现重复记录")
            
            return {
                "check_name": "每日汇总表重复记录",
                "issues_found": issues_found,
                "issues_fixed": issues_fixed,
                "details": [d["key"] for d in duplicates]
            }
            
        except Exception as e:
            logger.error(f"检查每日汇总表失败: {e}", exc_info=True)
            return {
                "check_name": "每日汇总表重复记录",
                "issues_found": 0,
                "issues_fixed": 0,
                "error": str(e)
            }
    
    def _fix_daily_summary_duplicate(self, duplicate: Dict) -> bool:
        """
        修复每日汇总表的重复记录
        策略：保留最早创建的记录，删除其他记录
        
        Args:
            duplicate: 重复记录信息
            
        Returns:
            bool: 是否修复成功
        """
        try:
            records = duplicate["records"]
            key = duplicate["key"]
            
            # 按创建时间排序（假设record_id越小越早）
            records.sort(key=lambda r: r.get("record_id", ""))
            
            # 保留第一条，删除其他
            keep_record = records[0]
            delete_records = records[1:]
            
            logger.info(f"修复重复记录 {key}: 保留 {keep_record['record_id']}, 删除 {len(delete_records)} 条")
            
            for record in delete_records:
                record_id = record.get("record_id")
                self.client.delete_record(
                    self.app_token,
                    config.TABLE_IDS["每日汇总表"],
                    record_id
                )
                logger.debug(f"已删除重复记录: {record_id}")
            
            return True
            
        except Exception as e:
            logger.error(f"修复重复记录失败: {e}")
            return False
    
    def _check_student_total_duplicates(self) -> Dict:
        """
        检查学生总分表中是否有重复记录
        规则：每个学生只应该有1条记录
        
        Returns:
            dict: 检查结果
        """
        logger.info("检查2: 学生总分表重复记录...")
        
        try:
            records = self.client.list_all_records(
                self.app_token,
                config.TABLE_IDS["学生总分表"]
            )
            
            # 按学号分组
            groups = defaultdict(list)
            for record in records:
                student_id = safe_get_field(record, "学号")
                if student_id:
                    groups[student_id].append(record)
            
            # 找出重复
            duplicates = []
            for student_id, group in groups.items():
                if len(group) > 1:
                    duplicates.append({
                        "student_id": student_id,
                        "count": len(group),
                        "records": group
                    })
            
            issues_found = len(duplicates)
            issues_fixed = 0
            
            if duplicates:
                logger.warning(f"发现 {issues_found} 个学生有重复记录")
                
                if config.AUTO_FIX_INTEGRITY_ISSUES:
                    for dup in duplicates:
                        fixed = self._fix_student_total_duplicate(dup)
                        if fixed:
                            issues_fixed += 1
                    
                    logger.info(f"已修复 {issues_fixed}/{issues_found} 个重复记录")
                else:
                    logger.warning("自动修复已禁用，请手动处理")
            else:
                logger.info("✓ 未发现重复记录")
            
            return {
                "check_name": "学生总分表重复记录",
                "issues_found": issues_found,
                "issues_fixed": issues_fixed,
                "details": [d["student_id"] for d in duplicates]
            }
            
        except Exception as e:
            logger.error(f"检查学生总分表失败: {e}", exc_info=True)
            return {
                "check_name": "学生总分表重复记录",
                "issues_found": 0,
                "issues_fixed": 0,
                "error": str(e)
            }
    
    def _fix_student_total_duplicate(self, duplicate: Dict) -> bool:
        """
        修复学生总分表的重复记录
        策略：保留第一条，删除其他
        
        Args:
            duplicate: 重复记录信息
            
        Returns:
            bool: 是否修复成功
        """
        try:
            records = duplicate["records"]
            student_id = duplicate["student_id"]
            
            records.sort(key=lambda r: r.get("record_id", ""))
            
            keep_record = records[0]
            delete_records = records[1:]
            
            logger.info(f"修复学生 {student_id} 的重复记录: 保留 {keep_record['record_id']}, 删除 {len(delete_records)} 条")
            
            for record in delete_records:
                record_id = record.get("record_id")
                self.client.delete_record(
                    self.app_token,
                    config.TABLE_IDS["学生总分表"],
                    record_id
                )
                logger.debug(f"已删除重复记录: {record_id}")
            
            return True
            
        except Exception as e:
            logger.error(f"修复学生重复记录失败: {e}")
            return False
    
    def _check_detail_empty_project(self) -> Dict:
        """
        检查每日明细表中是否有项目为空的记录
        
        Returns:
            dict: 检查结果
        """
        logger.info("检查3: 每日明细表项目为空...")
        
        try:
            records = self.client.list_all_records(
                self.app_token,
                config.TABLE_IDS["每日打卡明细"]
            )
            
            empty_project_records = []
            for record in records:
                project = safe_get_field(record, "打卡项目")
                if not project or project == "":
                    empty_project_records.append(record)
            
            issues_found = len(empty_project_records)
            issues_fixed = 0
            
            if empty_project_records:
                logger.warning(f"发现 {issues_found} 条项目为空的记录")
                
                if config.AUTO_FIX_INTEGRITY_ISSUES:
                    # 删除这些无效记录
                    for record in empty_project_records:
                        record_id = record.get("record_id")
                        try:
                            self.client.delete_record(
                                self.app_token,
                                config.TABLE_IDS["每日打卡明细"],
                                record_id
                            )
                            issues_fixed += 1
                            logger.debug(f"已删除项目为空的记录: {record_id}")
                        except Exception as e:
                            logger.error(f"删除记录 {record_id} 失败: {e}")
                    
                    logger.info(f"已删除 {issues_fixed}/{issues_found} 条无效记录")
                else:
                    logger.warning("自动修复已禁用，请手动处理")
            else:
                logger.info("✓ 未发现项目为空的记录")
            
            return {
                "check_name": "每日明细表项目为空",
                "issues_found": issues_found,
                "issues_fixed": issues_fixed,
                "details": [r.get("record_id") for r in empty_project_records]
            }
            
        except Exception as e:
            logger.error(f"检查每日明细表失败: {e}", exc_info=True)
            return {
                "check_name": "每日明细表项目为空",
                "issues_found": 0,
                "issues_fixed": 0,
                "error": str(e)
            }
    
    def _check_detail_empty_student(self) -> Dict:
        """
        检查每日明细表中是否有学号为空的记录
        
        Returns:
            dict: 检查结果
        """
        logger.info("检查4: 每日明细表学号为空...")
        
        try:
            records = self.client.list_all_records(
                self.app_token,
                config.TABLE_IDS["每日打卡明细"]
            )
            
            empty_student_records = []
            for record in records:
                student_id = safe_get_field(record, "学号")
                if not student_id or student_id == "":
                    empty_student_records.append(record)
            
            issues_found = len(empty_student_records)
            issues_fixed = 0
            
            if empty_student_records:
                logger.warning(f"发现 {issues_found} 条学号为空的记录")
                
                if config.AUTO_FIX_INTEGRITY_ISSUES:
                    for record in empty_student_records:
                        record_id = record.get("record_id")
                        try:
                            self.client.delete_record(
                                self.app_token,
                                config.TABLE_IDS["每日打卡明细"],
                                record_id
                            )
                            issues_fixed += 1
                            logger.debug(f"已删除学号为空的记录: {record_id}")
                        except Exception as e:
                            logger.error(f"删除记录 {record_id} 失败: {e}")
                    
                    logger.info(f"已删除 {issues_fixed}/{issues_found} 条无效记录")
                else:
                    logger.warning("自动修复已禁用，请手动处理")
            else:
                logger.info("✓ 未发现学号为空的记录")
            
            return {
                "check_name": "每日明细表学号为空",
                "issues_found": issues_found,
                "issues_fixed": issues_fixed,
                "details": [r.get("record_id") for r in empty_student_records]
            }
            
        except Exception as e:
            logger.error(f"检查每日明细表失败: {e}", exc_info=True)
            return {
                "check_name": "每日明细表学号为空",
                "issues_found": 0,
                "issues_fixed": 0,
                "error": str(e)
            }
    
    def _check_detail_duplicate_projects(self) -> Dict:
        """
        检查每日明细表中是否有重复的项目记录（同一学生同一天同一项目多条记录）
        这是解决尹飞扬重复加分问题的关键！
        
        Returns:
            dict: 检查结果
        """
        logger.info("检查5: 每日明细表项目重复（关键修复）...")
        
        try:
            records = self.client.list_all_records(
                self.app_token,
                config.TABLE_IDS["每日打卡明细"]
            )
            
            # 按 (学号, 日期, 项目) 分组
            groups = defaultdict(list)
            for record in records:
                student_id = safe_get_field(record, "学号")
                date = safe_get_field(record, "打卡日期")
                project = safe_get_field(record, "打卡项目")
                
                # 只有三个字段都有效才进行分组
                if student_id and date and project:
                    key = f"{student_id}:{date}:{project}"
                    groups[key].append(record)
            
            # 找出重复的记录
            duplicates = []
            for key, group in groups.items():
                if len(group) > 1:
                    duplicates.append({
                        "key": key,
                        "count": len(group),
                        "records": group
                    })
            
            issues_found = len(duplicates)
            issues_fixed = 0
            
            if duplicates:
                logger.warning(f"发现 {issues_found} 组重复的项目记录")
                
                # 输出详细信息
                for dup in duplicates[:10]:  # 只显示前10个
                    logger.warning(f"  重复: {dup['key']}, 共{dup['count']}条记录")
                
                if config.AUTO_FIX_INTEGRITY_ISSUES:
                    for dup in duplicates:
                        fixed = self._fix_detail_duplicate_project(dup)
                        if fixed:
                            issues_fixed += 1
                    
                    logger.info(f"已修复 {issues_fixed}/{issues_found} 组重复记录")
                else:
                    logger.warning("自动修复已禁用，请手动处理或设置 AUTO_FIX_INTEGRITY_ISSUES = True")
            else:
                logger.info("✓ 未发现重复的项目记录")
            
            return {
                "check_name": "每日明细表项目重复",
                "issues_found": issues_found,
                "issues_fixed": issues_fixed,
                "details": [d["key"] for d in duplicates[:20]]  # 最多返回20个
            }
            
        except Exception as e:
            logger.error(f"检查每日明细表项目重复失败: {e}", exc_info=True)
            return {
                "check_name": "每日明细表项目重复",
                "issues_found": 0,
                "issues_fixed": 0,
                "error": str(e)
            }
    
    def _fix_detail_duplicate_project(self, duplicate: Dict) -> bool:
        """
        修复每日明细表的重复项目记录
        策略：保留最早创建的记录，删除其他记录
        
        Args:
            duplicate: 重复记录信息
            
        Returns:
            bool: 是否修复成功
        """
        try:
            records = duplicate["records"]
            key = duplicate["key"]
            
            # 按record_id排序（假设record_id越小越早）
            records.sort(key=lambda r: r.get("record_id", ""))
            
            # 保留第一条，删除其他
            keep_record = records[0]
            delete_records = records[1:]
            
            logger.info(f"修复重复项目 {key}: 保留 {keep_record['record_id']}, 删除 {len(delete_records)} 条")
            
            for record in delete_records:
                record_id = record.get("record_id")
                try:
                    self.client.delete_record(
                        self.app_token,
                        config.TABLE_IDS["每日打卡明细"],
                        record_id
                    )
                    logger.debug(f"已删除重复明细记录: {record_id}")
                except Exception as e:
                    logger.error(f"删除记录 {record_id} 失败: {e}")
                    return False
            
            return True
            
        except Exception as e:
            logger.error(f"修复重复项目记录失败: {e}")
            return False
    
    def get_stats(self) -> Dict:
        """
        获取统计信息
        
        Returns:
            dict: 统计数据
        """
        return self.stats.copy()


# 全局实例
_global_checker = None

def get_integrity_checker() -> DataIntegrityChecker:
    """
    获取全局数据一致性检查器实例（单例模式）
    
    Returns:
        DataIntegrityChecker: 检查器实例
    """
    global _global_checker
    if _global_checker is None:
        _global_checker = DataIntegrityChecker()
    return _global_checker


if __name__ == "__main__":
    # 测试代码
    print("运行数据一致性检查...")
    print("=" * 60)
    
    checker = DataIntegrityChecker()
    results = checker.run_all_checks()
    
    print("\n检查结果:")
    print(f"  发现问题: {results['summary']['total_issues']}")
    print(f"  已修复: {results['summary']['total_fixed']}")
    print(f"  耗时: {results['summary']['elapsed_time']:.2f}秒")

