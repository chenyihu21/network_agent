# 节点逻辑

from typing import Dict, Any
from langchain_core.messages import HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
from jinja2 import Environment, FileSystemLoader
from pathlib import Path
import time  # 新增：用于生成时间戳

from .state import (
    RouterState, NetworkTopology, KERequirement, 
    PathCandidate, HistoricalRecord  # 新增历史记录模型
)
from .parser import RouterParser
from tools.path_finder import PathFinder
from tools.kb import KBClient
from tools.history_manager import HistoryManager  # 新增历史管理工具

class RouterNodes:
    def __init__(self, llm=None):
        self.llm = llm or ChatOpenAI(model="gpt-3.5-turbo", temperature=0)
        self.prompt_env = Environment(loader=FileSystemLoader(Path("agent/prompts")))
        self.parser = RouterParser()
        self.path_finder = PathFinder()
        self.kb_client = KBClient()
        self.history_manager = HistoryManager()  # 初始化历史管理工具

    # 1. 初始化节点（新增历史记录加载）
    def init_state(self, state: RouterState) -> Dict[str, Any]:
        """初始化状态：加载知识库和历史记录"""
        # 加载历史记录
        historical_records = self.history_manager.load_records()
        return {
            "current_iteration": 0,
            "kb_context": self.kb_client.retrieve(state.raw_input),
            "historical_records": historical_records  # 加载所有历史记录到状态
        }

    # 2. 解析输入（不变）
    def parse_input(self, state: RouterState) -> Dict[str, Any]:
        return {
            "topology": NetworkTopology(
                nodes=["A", "B", "C", "D"],
                edges={
                    "e1": {"source": "A", "target": "C", "bandwidth": 100, "delay": 10, "reliability": 0.99},
                    "e2": {"source": "C", "target": "B", "bandwidth": 50, "delay": 5, "reliability": 0.98},
                    "e3": {"source": "A", "target": "D", "bandwidth": 200, "delay": 15, "reliability": 0.99},
                    "e4": {"source": "D", "target": "B", "bandwidth": 150, "delay": 8, "reliability": 0.99}
                }
            ),
            "ke_requirement": KERequirement(bandwidth=80, delay=20)
        }

    # 3. 需求分析（不变）
    def analyze_requirements(self, state: RouterState) -> Dict[str, Any]:
        template = self.prompt_env.get_template("analyze.md")
        prompt = template.render(raw_input=state.raw_input)
        response = self.llm.invoke([HumanMessage(content=prompt)])
        requirements = self.parser.parse_requirements(response.content)
        return {"requirements": requirements or {}}

    # # 4. 新增：历史记录检索节点
    # def retrieve_history(self, state: RouterState) -> Dict[str, Any]:
    #     """检索相似的历史记录"""
    #     if not state.requirements:
    #         return {"similar_records": [], "history_context": []}
        
    #     source = state.requirements.get("source", "")
    #     target = state.requirements.get("target", "")
    #     # 调用历史管理工具检索相似记录
    #     similar_records = self.history_manager.find_similar(
    #         query=state.raw_input,
    #         source=source,
    #         target=target
    #     )
    #     # 将相似记录转换为文本描述（用于Prompt）
    #     history_context = [
    #         f"历史案例：{r.query} → 选择路径{r.path}（带宽{r.metrics['bandwidth']}Mbps，时延{r.metrics['delay']}ms）"
    #         for r in similar_records
    #     ]
    #     return {
    #         "similar_records": similar_records,
    #         "history_context": history_context
    #     }

    # # 5. 知识库检索（不变）
    # def retrieve_kb(self, state: RouterState) -> Dict[str, Any]:
    #     query = f"源节点{state.requirements.get('source')}到目标节点{state.requirements.get('target')}，需求：{state.requirements.get('ke')}"
    #     return {"kb_context": self.kb_client.retrieve(query)}

    # 新增：合并历史和知识库检索，构建Prompt上下文
    def retrieve_and_build_prompt(self, state: RouterState) -> Dict[str, Any]:
        """
        根据use_history和use_kb参数，检索相关内容并合并为Prompt上下文
        输出格式："历史记录：[...]\n知识库：[...]"
        """
        context_parts = []

        # 1. 历史记录检索（若启用）
        if state.use_history and state.requirements:
            source = state.requirements.get("source", "")
            target = state.requirements.get("target", "")
            similar_records = self.history_manager.find_similar(
                query=state.raw_input,
                source=source,
                target=target
            )
            if similar_records:
                history_text = "\n".join([
                    f"- {r.query} → 路径{r.path}（带宽{r.metrics['bandwidth']}Mbps，时延{r.metrics['delay']}ms）"
                    for r in similar_records
                ])
                context_parts.append(f"历史记录参考：\n{history_text}")

        # 2. 知识库检索（若启用）
        if state.use_kb and state.requirements:
            query = f"源节点{state.requirements.get('source')}到目标节点{state.requirements.get('target')}，需求：{state.requirements.get('ke')}"
            kb_results = self.kb_client.retrieve(query)
            if kb_results:
                kb_text = "\n".join([f"- {item}" for item in kb_results])
                context_parts.append(f"知识库参考：\n{kb_text}")

        # 合并为最终Prompt上下文
        prompt_context = "\n\n".join(context_parts) if context_parts else "无参考信息"
        return {
            "prompt_context": prompt_context,
            # 保留原始检索结果（可选，用于调试）
            "history_context": [p for p in context_parts if p.startswith("历史记录")],
            "kb_context": [p for p in context_parts if p.startswith("知识库")]
        }


    # 6. 备选路径计算（不变）
    def calculate_paths(self, state: RouterState) -> Dict[str, Any]:
        if not state.topology or not state.requirements:
            return {"candidates": []}
        
        topology_dict = state.topology.model_dump()
        source = state.requirements.get("source", "A")
        target = state.requirements.get("target", "B")
        
        candidates = []
        for metric in ["delay", "bandwidth"]:
            path = self.path_finder.dijkstra(topology_dict, source, target, metric)
            if path:
                metrics = self.path_finder.calculate_metrics(path, topology_dict)
                candidates.append(PathCandidate(path=path, metrics=metrics))
        
        return {"candidates": candidates[:state.max_candidates]}

    # 7. 验证结果（不变）
    def validate(self, state: RouterState) -> Dict[str, Any]:
        if not state.ke_requirement or not state.candidates:
            return {"candidates": state.candidates, "current_iteration": state.current_iteration + 1}
        
        valid_candidates = []
        ke = state.ke_requirement
        for candidate in state.candidates:
            feasible = (
                candidate.metrics["bandwidth"] >= ke.bandwidth and
                candidate.metrics["delay"] <= ke.delay and
                candidate.metrics["reliability"] >= ke.reliability
            )
            candidate.feasibility = feasible
            valid_candidates.append(candidate)
        
        return {
            "candidates": valid_candidates,
            "current_iteration": state.current_iteration + 1
        }

    # 8. 生成回复（新增历史记录保存）
    def generate_response(self, state: RouterState) -> Dict[str, Any]:
        """生成回复并保存当前请求到历史记录"""
        template = self.prompt_env.get_template("response.md")
        prompt = template.render(
            ke=state.ke_requirement.model_dump() if state.ke_requirement else {},
            candidates=[c.model_dump() for c in state.candidates],
            kb_context=state.kb_context,
            history_context=state.history_context  # 新增：使用历史记录上下文
        )
        response = self.llm.invoke([HumanMessage(content=prompt)])
        
        # 保存当前请求到历史记录（仅当需求和路径有效时）
        if state.requirements and state.candidates:
            # 选择第一条可行路径作为记录（实际可根据LLM回复提取）
            selected_path = next(
                (c for c in state.candidates if c.feasibility),
                state.candidates[0] if state.candidates else None
            )
            if selected_path:
                record = HistoricalRecord(
                    query=state.raw_input,
                    timestamp=time.time(),  # 生成当前时间戳
                    source=state.requirements.get("source", ""),
                    target=state.requirements.get("target", ""),
                    ke_requirement=state.requirements.get("ke", {}),
                    selected_path=selected_path.path,
                    metrics=selected_path.metrics
                )
                self.history_manager.save_record(record)
        
        return {"messages": [AIMessage(content=response.content)]}