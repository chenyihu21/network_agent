# 知识库检索

from typing import List

class KBClient:
    """知识库客户端（模拟向量数据库检索，实际使用时可替换为Milvus/Chroma等）"""
    def __init__(self, kb_path: str = "knowledge_base/"):
        self.kb = self._load_kb()  # 加载知识库内容
    
    def _load_kb(self) -> List[str]:
        """加载知识库（示例数据，实际可从文件/数据库读取）"""
        return [
            "历史案例1：节点A到B，带宽需求100Mbps，选择路径A-C-B（时延15ms）",
            "历史案例2：节点C到D，高可靠性需求（0.999），选择双路径冗余",
            "配置规则：核心节点（如A、B）间优先使用带宽>200Mbps的链路"
        ]
    
    def retrieve(self, query: str, top_k: int = 2) -> List[str]:
        """检索与查询相关的知识库内容（简化为返回前top_k条）"""
        # 实际应用中应使用向量相似度计算（如余弦相似度）
        return self.kb[:top_k]