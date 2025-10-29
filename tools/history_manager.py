# 历史记录的存取

import json
from typing import List, Dict, Any
from pathlib import Path
from agent.state import HistoricalRecord

class HistoryManager:
    """历史记录管理工具：负责保存、读取和检索相似历史记录"""
    def __init__(self, db_path: str = "history_records.json"):
        self.db_path = Path(db_path)
        # 初始化历史记录文件（若不存在则创建）
        if not self.db_path.exists():
            with open(self.db_path, "w", encoding="utf-8") as f:
                json.dump([], f, ensure_ascii=False)

    def load_records(self) -> List[HistoricalRecord]:
        """从文件加载所有历史记录"""
        try:
            with open(self.db_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return [HistoricalRecord(**item) for item in data]
        except Exception as e:
            print(f"加载历史记录失败: {e}")
            return []

    def save_record(self, record: HistoricalRecord) -> bool:
        """保存新的历史记录到文件"""
        try:
            records = self.load_records()
            records.append(record)
            with open(self.db_path, "w", encoding="utf-8") as f:
                json.dump([r.model_dump() for r in records], f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存历史记录失败: {e}")
            return False

    def find_similar(self, query: str, source: str, target: str, top_k: int = 2) -> List[HistoricalRecord]:
        """检索相似的历史记录（简化版：基于源/目标节点匹配）"""
        records = self.load_records()
        # 实际应用中应使用语义相似度匹配，此处简化为源/目标节点相同的记录
        similar = [
            r for r in records
            if r.source == source and r.target == target
        ]
        # 按时间戳降序排序（最新的在前）
        similar.sort(key=lambda x: x.timestamp, reverse=True)
        return similar[:top_k]