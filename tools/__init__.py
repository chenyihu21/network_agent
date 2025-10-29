from .path_finder import PathFinder
from .kb import KBClient
from .history_manager import HistoryManager  # 新增：导出历史管理工具

__all__ = [
    "PathFinder",
    "KBClient",
    "HistoryManager"  # 新增
]