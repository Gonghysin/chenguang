"""
飞书 API 客户端模块 (feishu_api_client.py)
封装所有与飞书开放平台 API 的交互逻辑，包括 Access Token 管理和多维表格的 CRUD 操作
"""

import time
import requests
from typing import Optional, Dict, List, Any
from .utils import logger
import config


class FeishuAPIClient:
    """飞书 API 客户端类"""
    
    def __init__(self):
        """初始化飞书 API 客户端"""
        self.app_id = config.APP_ID
        self.app_secret = config.APP_SECRET
        self.tenant_access_token = None
        self.token_expiry = 0
        
        logger.info("飞书 API 客户端初始化完成")
    
    def get_tenant_access_token(self) -> str:
        """
        获取 Tenant Access Token（支持自动缓存和刷新）
        
        Returns:
            str: Tenant Access Token
            
        Raises:
            Exception: 如果获取 Token 失败
        """
        # 如果 Token 还在有效期内，直接返回
        if self.tenant_access_token and time.time() < self.token_expiry:
            logger.debug("使用缓存的 Access Token")
            return self.tenant_access_token
        
        # 否则，获取新的 Token
        logger.info("正在获取新的 Tenant Access Token...")
        
        url = config.FEISHU_TOKEN_URL
        headers = {"Content-Type": "application/json; charset=utf-8"}
        payload = {
            "app_id": self.app_id,
            "app_secret": self.app_secret
        }
        
        try:
            response = requests.post(
                url, 
                json=payload, 
                headers=headers, 
                timeout=config.API_TIMEOUT
            )
            response.raise_for_status()
            data = response.json()
            
            if data.get("code") == 0:
                self.tenant_access_token = data.get("tenant_access_token")
                expire_seconds = data.get("expire", 7200)
                
                # 缓存 Token，提前一段时间刷新（使用配置的缓存时间）
                self.token_expiry = time.time() + min(expire_seconds, config.TOKEN_CACHE_DURATION)
                
                logger.info(f"成功获取 Tenant Access Token，有效期: {expire_seconds} 秒")
                return self.tenant_access_token
            else:
                error_msg = f"获取 Token 失败: code={data.get('code')}, msg={data.get('msg')}"
                logger.error(error_msg)
                raise Exception(error_msg)
                
        except requests.exceptions.RequestException as e:
            error_msg = f"获取 Token 时网络请求失败: {str(e)}"
            logger.error(error_msg)
            raise Exception(error_msg)
    
    def _make_request(
        self, 
        method: str, 
        url: str, 
        params: Optional[Dict] = None,
        json_data: Optional[Dict] = None,
        retry_count: int = 0
    ) -> Dict:
        """
        内部方法：发起 HTTP 请求（支持重试）
        
        Args:
            method: HTTP 方法（GET, POST, PUT, DELETE）
            url: 请求 URL
            params: URL 参数（用于 GET 请求）
            json_data: JSON 请求体（用于 POST/PUT 请求）
            retry_count: 当前重试次数
            
        Returns:
            dict: API 响应的 data 字段
            
        Raises:
            Exception: 如果请求失败
        """
        headers = {
            "Authorization": f"Bearer {self.get_tenant_access_token()}",
            "Content-Type": "application/json; charset=utf-8"
        }
        
        try:
            if method.upper() == "GET":
                response = requests.get(url, headers=headers, params=params, timeout=config.API_TIMEOUT)
            elif method.upper() == "POST":
                response = requests.post(url, headers=headers, json=json_data, timeout=config.API_TIMEOUT)
            elif method.upper() == "PUT":
                response = requests.put(url, headers=headers, json=json_data, timeout=config.API_TIMEOUT)
            elif method.upper() == "DELETE":
                response = requests.delete(url, headers=headers, timeout=config.API_TIMEOUT)
            else:
                raise ValueError(f"不支持的 HTTP 方法: {method}")
            
            response.raise_for_status()
            result = response.json()
            
            # 检查飞书 API 返回的状态码
            if result.get("code") == 0:
                data = result.get("data")
                # 处理 data 为 None 的情况
                return data if data is not None else {}
            else:
                error_msg = f"API 请求失败: code={result.get('code')}, msg={result.get('msg')}"
                logger.error(f"{error_msg}, URL={url}")
                
                # 如果是 Token 过期错误，清空 Token 并重试
                if result.get("code") == 99991663 and retry_count < config.API_RETRY_TIMES:
                    logger.warning("Token 可能已过期，清空缓存并重试...")
                    self.tenant_access_token = None
                    self.token_expiry = 0
                    return self._make_request(method, url, params, json_data, retry_count + 1)
                
                raise Exception(error_msg)
                
        except requests.exceptions.RequestException as e:
            error_msg = f"网络请求失败: {str(e)}"
            logger.error(f"{error_msg}, URL={url}")
            
            # 如果还有重试次数，则重试
            if retry_count < config.API_RETRY_TIMES:
                logger.warning(f"重试请求 ({retry_count + 1}/{config.API_RETRY_TIMES})...")
                time.sleep(2 ** retry_count)  # 指数退避
                return self._make_request(method, url, params, json_data, retry_count + 1)
            
            raise Exception(error_msg)
    
    def list_records(
        self, 
        app_token: str, 
        table_id: str,
        page_size: Optional[int] = None,
        page_token: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        列举多维表格中的记录（支持分页）
        
        Args:
            app_token: 多维表格的 App Token
            table_id: 表格 ID
            page_size: 每页记录数，默认使用 config.PAGE_SIZE
            page_token: 分页标记，用于获取下一页
            
        Returns:
            dict: 包含 items（记录列表）、has_more（是否有更多）、page_token（下一页标记）
        """
        url = f"{config.FEISHU_BITABLE_BASE_URL}/apps/{app_token}/tables/{table_id}/records"
        
        params = {
            "page_size": page_size or config.PAGE_SIZE
        }
        
        if page_token:
            params["page_token"] = page_token
        
        logger.debug(f"列举记录: table_id={table_id}, page_size={params['page_size']}")
        
        data = self._make_request("GET", url, params=params)
        
        # 处理空表的情况（data可能为空字典或None）
        if not data:
            data = {}
        
        items = data.get("items", [])
        if items is None:
            items = []
        
        logger.info(f"成功获取 {len(items)} 条记录 (table_id={table_id})")
        
        return {
            "items": items,
            "has_more": data.get("has_more", False),
            "page_token": data.get("page_token")
        }
    
    def list_all_records(self, app_token: str, table_id: str) -> List[Dict]:
        """
        列举多维表格中的所有记录（自动处理分页）
        
        Args:
            app_token: 多维表格的 App Token
            table_id: 表格 ID
            
        Returns:
            list: 所有记录的列表
        """
        logger.info(f"开始获取所有记录 (table_id={table_id})")
        
        all_records = []
        page_token = None
        
        while True:
            result = self.list_records(app_token, table_id, page_token=page_token)
            all_records.extend(result["items"])
            
            if not result["has_more"]:
                break
            
            page_token = result["page_token"]
        
        logger.info(f"成功获取所有记录，共 {len(all_records)} 条 (table_id={table_id})")
        return all_records
    
    def create_record(self, app_token: str, table_id: str, fields: Dict) -> Dict:
        """
        在多维表格中创建一条记录
        
        Args:
            app_token: 多维表格的 App Token
            table_id: 表格 ID
            fields: 字段字典，格式为 {"字段名": "值"}
            
        Returns:
            dict: 创建的记录信息，包含 record_id
        """
        url = f"{config.FEISHU_BITABLE_BASE_URL}/apps/{app_token}/tables/{table_id}/records"
        
        payload = {"fields": fields}
        
        logger.debug(f"创建记录: table_id={table_id}, fields={list(fields.keys())}")
        
        data = self._make_request("POST", url, json_data=payload)
        
        record_id = data.get("record", {}).get("record_id")
        logger.info(f"成功创建记录: record_id={record_id} (table_id={table_id})")
        
        return data.get("record", {})
    
    def update_record(
        self, 
        app_token: str, 
        table_id: str, 
        record_id: str, 
        fields: Dict
    ) -> Dict:
        """
        更新多维表格中的一条记录
        
        Args:
            app_token: 多维表格的 App Token
            table_id: 表格 ID
            record_id: 记录 ID
            fields: 要更新的字段字典，格式为 {"字段名": "值"}
            
        Returns:
            dict: 更新后的记录信息
        """
        url = f"{config.FEISHU_BITABLE_BASE_URL}/apps/{app_token}/tables/{table_id}/records/{record_id}"
        
        payload = {"fields": fields}
        
        logger.debug(f"更新记录: record_id={record_id}, fields={list(fields.keys())}")
        
        data = self._make_request("PUT", url, json_data=payload)
        
        logger.info(f"成功更新记录: record_id={record_id} (table_id={table_id})")
        
        return data.get("record", {})
    
    def batch_create_records(
        self, 
        app_token: str, 
        table_id: str, 
        records: List[Dict]
    ) -> List[Dict]:
        """
        批量创建记录
        
        Args:
            app_token: 多维表格的 App Token
            table_id: 表格 ID
            records: 记录列表，每条记录格式为 {"fields": {"字段名": "值"}}
            
        Returns:
            list: 创建的记录列表
        """
        url = f"{config.FEISHU_BITABLE_BASE_URL}/apps/{app_token}/tables/{table_id}/records/batch_create"
        
        payload = {"records": records}
        
        logger.debug(f"批量创建记录: table_id={table_id}, count={len(records)}")
        
        data = self._make_request("POST", url, json_data=payload)
        
        created_records = data.get("records", [])
        logger.info(f"成功批量创建 {len(created_records)} 条记录 (table_id={table_id})")
        
        return created_records
    
    def search_records(
        self, 
        app_token: str, 
        table_id: str, 
        field_name: str,
        field_value: Any
    ) -> List[Dict]:
        """
        搜索符合条件的记录（简化版，通过获取所有记录后过滤）
        
        注意：这是一个简化实现，适用于数据量不大的情况。
        如果数据量很大，建议使用飞书 API 的高级筛选功能。
        
        Args:
            app_token: 多维表格的 App Token
            table_id: 表格 ID
            field_name: 要搜索的字段名
            field_value: 要匹配的字段值
            
        Returns:
            list: 符合条件的记录列表
        """
        logger.debug(f"搜索记录: {field_name}={field_value} (table_id={table_id})")
        
        all_records = self.list_all_records(app_token, table_id)
        
        # 过滤记录
        matched_records = [
            record for record in all_records
            if record.get("fields", {}).get(field_name) == field_value
        ]
        
        logger.info(f"搜索到 {len(matched_records)} 条匹配记录 (table_id={table_id})")
        
        return matched_records
    
    def delete_record(
        self,
        app_token: str,
        table_id: str,
        record_id: str
    ) -> bool:
        """
        删除多维表格中的一条记录
        
        Args:
            app_token: 多维表格的 App Token
            table_id: 表格 ID
            record_id: 记录 ID
            
        Returns:
            bool: 删除成功返回 True
        """
        url = f"{config.FEISHU_BITABLE_BASE_URL}/apps/{app_token}/tables/{table_id}/records/{record_id}"
        
        logger.debug(f"删除记录: record_id={record_id}")
        
        self._make_request("DELETE", url)
        
        logger.info(f"成功删除记录: record_id={record_id} (table_id={table_id})")
        
        return True
    
    def get_table_fields(self, app_token: str, table_id: str) -> List[Dict]:
        """
        获取表格的所有字段信息
        
        Args:
            app_token: 多维表格的 App Token
            table_id: 表格 ID
            
        Returns:
            list: 字段信息列表
        """
        url = f"{config.FEISHU_BITABLE_BASE_URL}/apps/{app_token}/tables/{table_id}/fields"
        
        logger.debug(f"获取表格字段: table_id={table_id}")
        
        data = self._make_request("GET", url)
        
        if not data:
            data = {}
        
        fields = data.get("items", [])
        if fields is None:
            fields = []
        
        logger.info(f"成功获取 {len(fields)} 个字段 (table_id={table_id})")
        
        return fields
    
    def batch_delete_records(
        self,
        app_token: str,
        table_id: str,
        record_ids: List[str]
    ) -> int:
        """
        批量删除记录
        
        Args:
            app_token: 多维表格的 App Token
            table_id: 表格 ID
            record_ids: 要删除的记录 ID 列表
            
        Returns:
            int: 成功删除的记录数
        """
        logger.info(f"开始批量删除记录: count={len(record_ids)} (table_id={table_id})")
        
        deleted_count = 0
        failed_count = 0
        
        for record_id in record_ids:
            try:
                self.delete_record(app_token, table_id, record_id)
                deleted_count += 1
                
                # 每删除10条记录记录一次进度
                if deleted_count % 10 == 0:
                    logger.info(f"删除进度: {deleted_count}/{len(record_ids)}")
                    
            except Exception as e:
                logger.error(f"删除记录 {record_id} 失败: {e}")
                failed_count += 1
        
        logger.info(f"批量删除完成: 成功={deleted_count}, 失败={failed_count}")
        
        return deleted_count


# 创建全局客户端实例（单例模式）
_global_client = None

def get_feishu_client() -> FeishuAPIClient:
    """
    获取全局飞书 API 客户端实例（单例模式）
    
    Returns:
        FeishuAPIClient: 飞书 API 客户端实例
    """
    global _global_client
    if _global_client is None:
        _global_client = FeishuAPIClient()
    return _global_client


if __name__ == "__main__":
    # 简单测试
    print("测试飞书 API 客户端...")
    print("=" * 60)
    
    try:
        client = FeishuAPIClient()
        
        # 测试获取 Token
        print("\n【测试 1：获取 Access Token】")
        token = client.get_tenant_access_token()
        print(f"✓ 成功获取 Token: {token[:20]}...")
        
        # 测试列举记录（使用活动项目库）
        print("\n【测试 2：列举记录】")
        result = client.list_records(
            config.BITABLE_APP_TOKEN, 
            config.TABLE_IDS["活动项目库"],
            page_size=10
        )
        print(f"✓ 成功获取记录，共 {len(result['items'])} 条")
        if result['items']:
            print(f"  第一条记录的字段: {list(result['items'][0].get('fields', {}).keys())}")
        
        print("\n" + "=" * 60)
        print("✓ 飞书 API 客户端测试完成")
        
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()

