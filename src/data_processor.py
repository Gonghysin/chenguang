"""
数据处理模块 (data_processor.py)
核心业务逻辑：处理打卡记录、计算积分、更新多个表格
"""

from datetime import datetime
from typing import Dict, List, Optional, Tuple, Set
from .utils import logger, is_early_bird, safe_get_field, format_date, parse_feishu_timestamp
from .feishu_api_client import get_feishu_client
import config
import threading
import time


class DataProcessor:
    """数据处理器类，负责核心业务逻辑"""
    
    def __init__(self):
        """初始化数据处理器"""
        self.client = get_feishu_client()
        self.app_token = config.BITABLE_APP_TOKEN
        
        # 缓存活动项目库（减少 API 调用）
        self.project_cache = None
        self.project_id_cache = {}  # {项目名: record_id}
        
        # 全局缓存：已存在的明细记录 {(学号, 日期): {项目1, 项目2, ...}}
        self.existing_details_cache: Dict[Tuple[str, str], Set[str]] = {}
        self.cache_loaded = False  # 标记缓存是否已加载
        
        # 线程锁：防止并发处理时的竞态条件
        self.detail_lock = threading.Lock()
        self.summary_lock = threading.Lock()
        
        logger.info("数据处理器初始化完成（支持实时并发处理）")
    
    def _load_project_cache(self):
        """
        加载活动项目库到内存缓存
        
        Returns:
            dict: {项目名称: 分值}
        """
        if self.project_cache is not None:
            return self.project_cache
        
        logger.info("正在加载活动项目库...")
        
        try:
            records = self.client.list_all_records(
                self.app_token,
                config.TABLE_IDS["活动项目库"]
            )
            
            # 构建项目名称到分值的映射
            self.project_cache = {}
            for record in records:
                project_name = safe_get_field(record, "打卡项目名称")
                project_score = safe_get_field(record, "分值", default=0)
                
                if project_name:
                    self.project_cache[project_name] = project_score
            
            logger.info(f"成功加载 {len(self.project_cache)} 个活动项目")
            return self.project_cache
            
        except Exception as e:
            logger.error(f"加载活动项目库失败: {e}")
            raise
    
    def get_project_score(self, project_name: str) -> int:
        """
        获取项目的基础分值
        
        Args:
            project_name: 项目名称
            
        Returns:
            int: 项目分值，如果项目不存在返回 0
        """
        project_cache = self._load_project_cache()
        return project_cache.get(project_name, 0)
    
    def _get_project_record_id(self, project_name: str) -> Optional[str]:
        """
        根据项目名称获取项目在活动项目库中的record_id（使用缓存优化）
        
        Args:
            project_name: 项目名称
            
        Returns:
            str: 项目的record_id，如果不存在返回None
        """
        try:
            # 先查缓存
            if project_name in self.project_id_cache:
                return self.project_id_cache[project_name]
            
            # 确保项目库已加载
            self._load_project_cache()
            
            # 搜索项目
            projects = self.client.search_records(
                self.app_token,
                config.TABLE_IDS["活动项目库"],
                "打卡项目名称",
                project_name
            )
            
            if projects:
                record_id = projects[0].get('record_id')
                # 缓存结果
                self.project_id_cache[project_name] = record_id
                logger.debug(f"找到项目 '{project_name}' 的record_id: {record_id}")
                return record_id
            else:
                logger.warning(f"项目 '{project_name}' 在活动项目库中不存在")
                # 缓存负面结果，避免重复查询
                self.project_id_cache[project_name] = None
                return None
            
        except Exception as e:
            logger.error(f"获取项目record_id失败: {e}")
            return None
    
    def process_raw_record(self, raw_record: Dict) -> Dict:
        """
        处理一条原始打卡记录
        
        Args:
            raw_record: 原始打卡记录（飞书 API 返回的格式）
            
        Returns:
            dict: 处理结果，包含成功/失败信息
        """
        try:
            # 提取字段
            record_id = raw_record.get('record_id')
            fields = raw_record.get('fields', {})
            
            student_id = safe_get_field(raw_record, "学号")
            student_name = safe_get_field(raw_record, "姓名")
            projects_raw = safe_get_field(raw_record, "打卡项目", default=[])
            submit_time_ms = safe_get_field(raw_record, "提交时间")
            
            # 处理飞书多选字段格式（可能是列表或对象列表）
            projects = []
            if isinstance(projects_raw, list):
                for item in projects_raw:
                    if isinstance(item, dict):
                        # 飞书关联字段格式：{'text': '项目名', ...}
                        project_name = item.get('text') or item.get('name')
                        if project_name:
                            projects.append(project_name)
                    elif isinstance(item, str):
                        # 简单文本格式
                        projects.append(item)
            elif isinstance(projects_raw, str):
                # 单个文本
                projects = [projects_raw]
            
            # 数据验证
            if not student_id:
                logger.warning(f"记录 {record_id} 缺少学号，跳过处理")
                return {"success": False, "reason": "缺少学号"}
            
            if not projects:
                logger.warning(f"记录 {record_id} 没有打卡项目，跳过处理")
                return {"success": False, "reason": "没有打卡项目"}
            
            # 解析提交时间
            if submit_time_ms:
                submit_time = parse_feishu_timestamp(submit_time_ms)
            else:
                # 如果没有提交时间，使用当前时间
                submit_time = datetime.now()
                logger.warning(f"记录 {record_id} 没有提交时间，使用当前时间")
            
            # 获取日期
            checkin_date = format_date(submit_time)
            
            # 判断是否早起打卡
            is_early = is_early_bird(submit_time)
            
            logger.info(f"处理打卡记录: 学号={student_id}, 姓名={student_name}, "
                       f"日期={checkin_date}, 项目数={len(projects)}, 早起={is_early}")
            
            # 关键修复：先获取该学生当天已存在的所有项目（基于飞书数据库）
            existing_projects = self._get_existing_projects_for_student_date(student_id, checkin_date)
            logger.info(f"学生 {student_id} 在 {checkin_date} 已有项目: {existing_projects}")
            
            # 去重：只处理不存在的项目
            new_projects = [p for p in projects if p not in existing_projects]
            skipped_projects = [p for p in projects if p in existing_projects]
            
            if skipped_projects:
                logger.info(f"跳过已存在的项目: {skipped_projects}")
            
            if not new_projects:
                logger.info(f"所有项目都已存在，跳过创建")
            
            # 处理新项目
            processed_projects = []
            for project in new_projects:
                try:
                    result = self._create_detail_record(
                        student_id=student_id,
                        student_name=student_name,
                        checkin_date=checkin_date,
                        project_name=project,
                        is_early=is_early,
                        raw_record_id=record_id
                    )
                    processed_projects.append(result)
                except Exception as e:
                    logger.error(f"创建项目 {project} 失败: {e}")
                    processed_projects.append({"project": project, "success": False, "error": str(e)})
            
            # 添加跳过的项目到结果中
            for project in skipped_projects:
                processed_projects.append({
                    "project": project,
                    "success": True,
                    "action": "skipped",
                    "reason": "项目已存在（去重）"
                })
            
            # 更新每日汇总
            try:
                self._update_daily_summary(student_id, student_name, checkin_date, is_early, record_id)
            except Exception as e:
                logger.error(f"更新每日汇总失败: {e}")
            
            # 更新学生总分
            try:
                self._update_student_total(student_id, student_name)
            except Exception as e:
                logger.error(f"更新学生总分失败: {e}")
            
            logger.info(f"记录 {record_id} 处理完成")
            
            return {
                "success": True,
                "record_id": record_id,
                "student_id": student_id,
                "checkin_date": checkin_date,
                "is_early": is_early,
                "processed_projects": processed_projects
            }
            
        except Exception as e:
            logger.error(f"处理原始记录失败: {e}", exc_info=True)
            return {"success": False, "error": str(e)}
    
    def _load_existing_details_cache(self):
        """
        加载所有已存在的每日打卡明细到内存缓存（处理历史数据前调用一次）
        """
        if self.cache_loaded:
            return
        
        logger.info("正在加载已存在的每日打卡明细到缓存...")
        
        try:
            # 获取所有明细记录
            all_details = self.client.list_all_records(
                self.app_token,
                config.TABLE_IDS["每日打卡明细"]
            )
            
            logger.info(f"获取到 {len(all_details)} 条明细记录")
            
            # 清空缓存
            self.existing_details_cache = {}
            
            # 遍历所有记录，建立缓存
            for record in all_details:
                # 从查找引用字段读取（最可靠）
                r_student_id = safe_get_field(record, "学号")
                r_date = safe_get_field(record, "打卡日期")
                r_project_raw = safe_get_field(record, "打卡项目")
                
                # 处理"打卡项目"字段：它是关联字段，可能是列表
                r_project = None
                if r_project_raw:
                    if isinstance(r_project_raw, list) and len(r_project_raw) > 0:
                        # 如果是列表，取第一个元素的 text
                        if isinstance(r_project_raw[0], dict):
                            r_project = r_project_raw[0].get('text')
                        else:
                            r_project = str(r_project_raw[0])
                    elif isinstance(r_project_raw, dict):
                        r_project = r_project_raw.get('text')
                    else:
                        r_project = str(r_project_raw)
                
                if r_student_id and r_date and r_project:
                    key = (r_student_id, r_date)
                    if key not in self.existing_details_cache:
                        self.existing_details_cache[key] = set()
                    self.existing_details_cache[key].add(r_project)
            
            self.cache_loaded = True
            logger.info(f"✓ 缓存加载完成，共 {len(self.existing_details_cache)} 个学生-日期组合")
            
        except Exception as e:
            logger.error(f"加载缓存失败: {e}", exc_info=True)
            self.existing_details_cache = {}
            self.cache_loaded = True  # 标记为已加载，避免无限重试
    
    def _get_existing_projects_for_student_date(self, student_id: str, checkin_date: str) -> Set[str]:
        """
        获取学生在指定日期已有的所有打卡项目（使用内存缓存）
        
        Args:
            student_id: 学号
            checkin_date: 打卡日期 (YYYY-MM-DD)
            
        Returns:
            set: 已存在的项目名称集合
        """
        # 确保缓存已加载
        self._load_existing_details_cache()
        
        # 从缓存中获取
        key = (student_id, checkin_date)
        existing_projects = self.existing_details_cache.get(key, set())
        
        logger.debug(f"学生 {student_id} 在 {checkin_date} 已有 {len(existing_projects)} 个项目: {existing_projects}")
        
        return existing_projects.copy()  # 返回副本，避免被修改
    
    def _add_to_existing_cache(self, student_id: str, checkin_date: str, project_name: str):
        """
        将新创建的记录添加到缓存中（避免后续重复创建）
        
        Args:
            student_id: 学号
            checkin_date: 打卡日期
            project_name: 项目名称
        """
        key = (student_id, checkin_date)
        if key not in self.existing_details_cache:
            self.existing_details_cache[key] = set()
        self.existing_details_cache[key].add(project_name)
        logger.debug(f"添加到缓存: {student_id} - {checkin_date} - {project_name}")
    
    def _create_detail_record(
        self, 
        student_id: str,
        student_name: str,
        checkin_date: str,
        project_name: str,
        is_early: bool,
        raw_record_id: str
    ) -> Dict:
        """
        创建每日打卡明细记录（不再做去重检查，由上层保证）
        
        Args:
            student_id: 学号
            student_name: 姓名
            checkin_date: 打卡日期（YYYY-MM-DD）
            project_name: 项目名称
            is_early: 是否早起打卡
            raw_record_id: 原始记录的record_id
            
        Returns:
            dict: 处理结果
        """
        logger.debug(f"创建明细记录: {student_id} - {checkin_date} - {project_name}")
        
        try:
            # 获取项目的record_id
            project_record_id = self._get_project_record_id(project_name)
            if not project_record_id:
                logger.error(f"项目 '{project_name}' 在活动项目库中不存在")
                return {
                    "project": project_name,
                    "success": False,
                    "action": "failed",
                    "reason": "项目不存在于活动项目库"
                }
            
            # 获取项目分值（用于日志显示）
            project_score = self.get_project_score(project_name)
            
            # 创建每日打卡明细记录
            # 只传关联字段，查找引用字段会自动带回
            detail_record = self.client.create_record(
                self.app_token,
                config.TABLE_IDS["每日打卡明细"],
                {
                    "原始提交": [raw_record_id],        # 关联原始记录
                    "打卡项目": [project_record_id]     # 关联项目记录
                }
            )
            
            # 立即添加到缓存，防止后续重复创建
            self._add_to_existing_cache(student_id, checkin_date, project_name)
            
            logger.info(f"✓ 创建每日打卡明细成功: {student_id} - {project_name}, 分值={project_score}")
            
            return {
                "project": project_name,
                "success": True,
                "action": "created",
                "score": project_score,
                "record_id": detail_record.get('record_id')
            }
            
        except Exception as e:
            logger.error(f"✗ 创建每日打卡明细失败: {e}", exc_info=True)
            raise
    
    def _check_daily_detail_exists(
        self, 
        student_id: str, 
        checkin_date: str, 
        project_name: str
    ) -> bool:
        """
        检查每日打卡明细是否已存在（使用本地缓存优化，支持并发）
        
        Args:
            student_id: 学号
            checkin_date: 打卡日期
            project_name: 项目名称
            
        Returns:
            bool: 存在返回 True，不存在返回 False
        """
        cache_key = f"{student_id}:{checkin_date}:{project_name}"
        current_time = time.time()
        
        try:
            # 1. 先查本地缓存（无需API调用）
            if cache_key in self.processed_detail_cache:
                cache_time = self.processed_detail_cache[cache_key]
                # 检查缓存是否过期
                if current_time - cache_time < self.cache_max_age:
                    logger.debug(f"从缓存命中: {cache_key}")
                    return True
                else:
                    # 缓存过期，删除
                    del self.processed_detail_cache[cache_key]
            
            # 2. 缓存未命中，查询飞书数据库
            # 只查询该学生当天的记录（优化：不查全表）
            all_records = self.client.list_all_records(
                self.app_token,
                config.TABLE_IDS["每日打卡明细"]
            )
            
            # 检查是否已存在相同的记录
            for record in all_records:
                r_student_id = safe_get_field(record, "学号")
                r_date = safe_get_field(record, "打卡日期")
                r_project = safe_get_field(record, "打卡项目")
                
                # 找到匹配记录时，添加到缓存
                key = f"{r_student_id}:{r_date}:{r_project}"
                if key not in self.processed_detail_cache:
                    self.processed_detail_cache[key] = current_time
                
                if (r_student_id == student_id and 
                    r_date == checkin_date and 
                    r_project == project_name):
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"检查每日打卡明细是否存在失败: {e}")
            # 出错时返回 False，允许创建
            return False
    
    def _update_daily_summary(
        self,
        student_id: str,
        student_name: str,
        checkin_date: str,
        is_early: bool,
        raw_record_id: str
    ):
        """
        创建或更新每日汇总表记录
        
        Args:
            student_id: 学号
            student_name: 姓名
            checkin_date: 打卡日期
            is_early: 是否有早起打卡
            raw_record_id: 原始记录的record_id
        """
        logger.debug(f"更新每日汇总: {student_id} - {checkin_date}")
        
        try:
            # 查找是否已存在当天的汇总记录
            all_records = self.client.list_all_records(
                self.app_token,
                config.TABLE_IDS["每日汇总表"]
            )
            
            existing_record = None
            for record in all_records:
                r_student_id = safe_get_field(record, "学号")
                r_date = safe_get_field(record, "打卡日期")
                
                if r_student_id == student_id and r_date == checkin_date:
                    existing_record = record
                    break
            
            if existing_record:
                # 如果已存在，需要追加原始记录关联
                record_id = existing_record.get('record_id')
                
                # 获取现有的原始记录关联
                existing_raw_records = safe_get_field(existing_record, "当日所有原始记录", default=[])
                
                # 提取现有的record_id列表
                existing_ids = []
                if isinstance(existing_raw_records, list):
                    for item in existing_raw_records:
                        if isinstance(item, dict):
                            item_id = item.get('record_id')
                            if item_id:
                                existing_ids.append(item_id)
                
                # 如果当前原始记录还未关联，则追加
                if raw_record_id not in existing_ids:
                    existing_ids.append(raw_record_id)
                    
                    self.client.update_record(
                        self.app_token,
                        config.TABLE_IDS["每日汇总表"],
                        record_id,
                        {
                            "当日所有原始记录": existing_ids
                        }
                    )
                    logger.info(f"更新每日汇总，添加原始记录关联: {student_id} - {checkin_date}")
                
            else:
                # 如果不存在，创建新记录
                self.client.create_record(
                    self.app_token,
                    config.TABLE_IDS["每日汇总表"],
                    {
                        "学号": student_id,
                        "姓名": student_name,
                        "打卡日期": checkin_date,
                        "当日所有原始记录": [raw_record_id]  # 关联原始记录
                    }
                )
                logger.info(f"创建每日汇总记录: {student_id} - {checkin_date}, 早起={is_early}")
                
        except Exception as e:
            logger.error(f"更新每日汇总失败: {e}")
            raise
    
    def _calculate_checkin_stats(self, student_id: str) -> tuple:
        """
        计算学生的打卡统计数据
        
        Args:
            student_id: 学号
            
        Returns:
            tuple: (总打卡天数, 当前连续打卡天数, 最高连续打卡天数)
        """
        try:
            # 获取该学生的所有每日汇总记录
            all_summaries = self.client.list_all_records(
                self.app_token,
                config.TABLE_IDS["每日汇总表"]
            )
            
            # 筛选出该学生的记录并提取日期
            student_dates = []
            for record in all_summaries:
                r_student_id = safe_get_field(record, "学号")
                r_date = safe_get_field(record, "打卡日期")
                if r_student_id == student_id and r_date:
                    student_dates.append(r_date)
            
            # 总打卡天数
            total_days = len(student_dates)
            
            if total_days == 0:
                return (0, 0, 0)
            
            # 计算当前连续打卡天数和最高连续打卡天数
            # 1. 将日期排序（从最新到最旧）
            dates = sorted(student_dates, reverse=True)
            
            # 2. 从最新日期开始，计算连续天数
            from datetime import datetime
            
            current_continuous = 1  # 当前连续天数（从最新开始）
            max_continuous = 1      # 历史最高连续天数
            temp_continuous = 1     # 临时连续计数
            
            for i in range(len(dates) - 1):
                current_date = datetime.strptime(dates[i], "%Y-%m-%d")
                next_date = datetime.strptime(dates[i + 1], "%Y-%m-%d")
                
                # 检查是否连续（相差1天）
                if (current_date - next_date).days == 1:
                    temp_continuous += 1
                    # 如果是从最新开始的连续
                    if i == 0 or current_continuous == temp_continuous:
                        current_continuous = temp_continuous
                    # 更新最高连续天数
                    max_continuous = max(max_continuous, temp_continuous)
                else:
                    # 不连续了
                    if i == 0:  # 第一次就断了，当前连续只有1天
                        current_continuous = 1
                    temp_continuous = 1
            
            logger.debug(f"学生 {student_id} 统计: 总{total_days}天, 当前连续{current_continuous}天, 最高连续{max_continuous}天")
            return (total_days, current_continuous, max_continuous)
            
        except Exception as e:
            logger.error(f"计算打卡统计失败: {e}")
            return (0, 0, 0)
    
    def _calculate_checkin_stats_batch(self, all_summaries: List[Dict]) -> Dict[str, tuple]:
        """
        批量计算所有学生的打卡统计（性能优化版本）
        一次性计算所有学生，避免重复API调用
        
        Args:
            all_summaries: 所有每日汇总记录
            
        Returns:
            Dict[str, tuple]: {student_id: (总打卡天数, 当前连续打卡天数, 最高连续打卡天数)}
        """
        from datetime import datetime
        from collections import defaultdict
        
        logger.info("批量计算打卡统计...")
        
        # 按学生分组日期
        student_dates_map = defaultdict(list)
        for record in all_summaries:
            student_id = safe_get_field(record, "学号")
            date = safe_get_field(record, "打卡日期")
            if student_id and date:
                student_dates_map[student_id].append(date)
        
        # 计算每个学生的统计
        results = {}
        for student_id, dates in student_dates_map.items():
            total_days = len(dates)
            
            if total_days == 0:
                results[student_id] = (0, 0, 0)
                continue
            
            # 排序日期（最新在前）
            sorted_dates = sorted(dates, reverse=True)
            
            # 计算当前连续天数和最高连续天数
            current_continuous = 1
            max_continuous = 1
            temp_continuous = 1
            
            for i in range(len(sorted_dates) - 1):
                current_date = datetime.strptime(sorted_dates[i], "%Y-%m-%d")
                next_date = datetime.strptime(sorted_dates[i + 1], "%Y-%m-%d")
                
                if (current_date - next_date).days == 1:
                    temp_continuous += 1
                    # 如果是从最新开始的连续
                    if i == 0 or current_continuous == temp_continuous:
                        current_continuous = temp_continuous
                    max_continuous = max(max_continuous, temp_continuous)
                else:
                    if i == 0:  # 第一次就断了
                        current_continuous = 1
                    temp_continuous = 1
            
            results[student_id] = (total_days, current_continuous, max_continuous)
            logger.debug(f"学生 {student_id}: 总{total_days}天, 当前连续{current_continuous}天, 最高连续{max_continuous}天")
        
        logger.info(f"✓ 完成批量计算，共 {len(results)} 个学生")
        return results
    
    def _update_student_total(self, student_id: str, student_name: str):
        """
        更新学生总分表（包括总打卡天数、连续打卡天数、最高连续打卡天数）
        
        注意：累计总分由飞书公式自动计算，这里需要更新打卡统计数据
        
        Args:
            student_id: 学号
            student_name: 姓名
        """
        logger.debug(f"更新学生总分记录: {student_id}")
        
        try:
            # 计算打卡统计（三个值）
            total_days, continuous_days, max_continuous_days = self._calculate_checkin_stats(student_id)
            
            # 查找学生是否已存在
            existing = self.client.search_records(
                self.app_token,
                config.TABLE_IDS["学生总分表"],
                "学号",
                student_id
            )
            
            # 构建更新字段（包含最高连续打卡天数）
            update_fields = {
                "总打卡天数": total_days,
                "连续打卡天数": continuous_days,
                "最高连续打卡天数": max_continuous_days
            }
            
            if not existing:
                # 如果不存在，创建新记录
                create_fields = {
                    "学号": student_id,
                    "姓名": student_name,
                    **update_fields
                }
                self.client.create_record(
                    self.app_token,
                    config.TABLE_IDS["学生总分表"],
                    create_fields
                )
                logger.info(f"创建学生总分记录: {student_id} - {student_name}, "
                          f"总{total_days}天, 当前连续{continuous_days}天, 最高连续{max_continuous_days}天")
            else:
                # 如果存在，更新统计数据
                record_id = existing[0].get('record_id')
                self.client.update_record(
                    self.app_token,
                    config.TABLE_IDS["学生总分表"],
                    record_id,
                    update_fields
                )
                logger.info(f"更新学生总分记录: {student_id}, "
                          f"总{total_days}天, 当前连续{continuous_days}天, 最高连续{max_continuous_days}天")
                
        except Exception as e:
            logger.error(f"更新学生总分失败: {e}")
            raise
    
    def process_all_raw_records(self) -> Dict:
        """
        处理所有原始打卡记录（用于历史数据处理）
        
        Returns:
            dict: 处理统计信息
        """
        logger.info("开始处理所有原始打卡记录...")
        
        try:
            # 获取所有原始打卡记录
            raw_records = self.client.list_all_records(
                self.app_token,
                config.TABLE_IDS["原始打卡记录"]
            )
            
            total_count = len(raw_records)
            success_count = 0
            failed_count = 0
            skipped_count = 0
            
            logger.info(f"共获取 {total_count} 条原始打卡记录")
            
            # 逐条处理
            for i, record in enumerate(raw_records, 1):
                logger.info(f"处理进度: {i}/{total_count}")
                
                result = self.process_raw_record(record)
                
                if result.get('success'):
                    success_count += 1
                else:
                    failed_count += 1
                    if result.get('reason') in ['缺少学号', '没有打卡项目']:
                        skipped_count += 1
            
            summary = {
                "total": total_count,
                "success": success_count,
                "failed": failed_count,
                "skipped": skipped_count
            }
            
            logger.info(f"历史数据处理完成: 总数={total_count}, "
                       f"成功={success_count}, 失败={failed_count}, 跳过={skipped_count}")
            
            return summary
            
        except Exception as e:
            logger.error(f"处理历史数据失败: {e}", exc_info=True)
            raise


# 创建全局处理器实例
_global_processor = None

def get_data_processor() -> DataProcessor:
    """
    获取全局数据处理器实例（单例模式）
    
    Returns:
        DataProcessor: 数据处理器实例
    """
    global _global_processor
    if _global_processor is None:
        _global_processor = DataProcessor()
    return _global_processor


if __name__ == "__main__":
    # 简单测试
    print("测试数据处理器...")
    print("=" * 60)
    
    try:
        processor = DataProcessor()
        
        # 测试加载项目库
        print("\n【测试 1：加载活动项目库】")
        project_cache = processor._load_project_cache()
        print(f"✓ 成功加载 {len(project_cache)} 个项目")
        for name, score in list(project_cache.items())[:3]:
            print(f"  - {name}: {score} 分")
        
        # 测试获取项目分值
        print("\n【测试 2：获取项目分值】")
        if project_cache:
            first_project = list(project_cache.keys())[0]
            score = processor.get_project_score(first_project)
            print(f"✓ 项目 '{first_project}' 的分值: {score}")
        
        print("\n" + "=" * 60)
        print("✓ 数据处理器基础测试完成")
        print("\n⚠️  注意：完整的记录处理测试需要实际的原始打卡数据")
        
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()

