# 状态定义

from typing import List, Dict, Any, Optional
from langgraph.graph import MessagesState
from pydantic import BaseModel, Field
import time  # 新增：用于生成时间戳

# 新增：历史记录数据模型
class HistoricalRecord(BaseModel):
    query: str = Field(..., description="用户原始查询")
    timestamp: float = Field(..., description="处理时间戳（Unix时间）")
    source: str = Field(..., description="源节点")
    target: str = Field(..., description="目标节点")
    ke_requirement: Dict[str, float] = Field(..., description="KE需求")
    selected_path: List[str] = Field(..., description="最终选择的路径")
    metrics: Dict[str, float] = Field(..., description="路径指标")

# 网络拓扑数据模型（不变）
class NetworkTopology(BaseModel):
    nodes: List[str] = Field(..., description="网络节点列表")
    edges: Dict[str, Dict[str, Any]] = Field(..., description="链路信息")

# KE需求数据模型（不变）
class KERequirement(BaseModel):
    bandwidth: float = Field(..., description="最小带宽需求(Mbps)")
    delay: float = Field(..., description="最大时延需求(ms)")
    reliability: float = Field(0.99, description="最小可靠性需求(0-1)")

# 备选路径数据模型（不变）
class PathCandidate(BaseModel):
    path: List[str] = Field(..., description="路径节点序列")
    metrics: Dict[str, float] = Field(..., description="路径指标")
    feasibility: bool = Field(True, description="是否满足KE需求")

# Agent状态（新增历史记录相关字段）
class RouterState(MessagesState):
    # 原有字段（不变）
    raw_input: str = ""
    topology: Optional[NetworkTopology] = None
    ke_requirement: Optional[KERequirement] = None
    requirements: Dict[str, Any] = {}
    kb_context: List[str] = []
    history_context: List[str] = []  # 改为存储相似历史记录的文本描述
    candidates: List[PathCandidate] = []
    max_candidates: int = 3
    max_iterations: int = 2
    current_iteration: int = 0

    # 新增：历史记录相关字段
    historical_records: List[HistoricalRecord] = []  # 所有历史记录
    similar_records: List[HistoricalRecord] = []  # 检索到的相似历史记录
    history_db_path: str = "history_records.json"  # 历史记录存储路径

    # 新增：检索控制参数（从命令行传入）
    use_history: bool = False  # 是否使用历史记录
    use_kb: bool = False       # 是否使用知识库
    prompt_context: str = ""  # 合并后的Prompt上下文（历史+知识库内容）