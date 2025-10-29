# LangGraph图定义

from typing import Literal
from langgraph.graph import StateGraph, END
from .state import RouterState
from .nodes import RouterNodes

# 条件判断函数（新增历史记录检索判断）
# def should_retrieve_history(state: RouterState) -> Literal["retrieve_history", "retrieve_kb"]:
#     """是否需要检索历史记录（若已有相似记录则跳过）"""
#     return "retrieve_history" if not state.similar_records else "retrieve_kb"

# def should_retrieve_kb(state: RouterState) -> Literal["retrieve_kb", "calculate_paths"]:
#     """是否需要检索知识库"""
#     return "retrieve_kb" if not state.kb_context else "calculate_paths"

def should_validate(state: RouterState) -> Literal["validate", "generate_response"]:
    """是否需要验证路径"""
    return "validate" if state.candidates else "generate_response"

def should_retry(state: RouterState) -> Literal["calculate_paths", "generate_response"]:
    """验证失败后是否重试"""
    has_feasible = any(c.feasibility for c in state.candidates)
    if has_feasible:
        return "generate_response"
    return "calculate_paths" if state.current_iteration < state.max_iterations else "generate_response"

def create_router_graph(llm=None) -> StateGraph:
    """创建包含历史记录管理的路由规划Agent状态图"""
    nodes = RouterNodes(llm=llm)
    graph = StateGraph(RouterState)
    
    # 添加节点（新增retrieve_history节点）
    graph.add_node("init", nodes.init_state)
    graph.add_node("parse_input", nodes.parse_input)
    graph.add_node("analyze_requirements", nodes.analyze_requirements)
    # graph.add_node("retrieve_history", nodes.retrieve_history)  # 新增：历史记录检索
    # graph.add_node("retrieve_kb", nodes.retrieve_kb)
    graph.add_node("retrieve_and_build_prompt", nodes.retrieve_and_build_prompt)  # 合并节点
    graph.add_node("calculate_paths", nodes.calculate_paths)
    graph.add_node("validate", nodes.validate)
    graph.add_node("generate_response", nodes.generate_response)
    
    # 定义流转路径（新增历史记录检索环节）
    graph.set_entry_point("init")
    graph.add_edge("init", "parse_input")
    graph.add_edge("parse_input", "analyze_requirements")
    # graph.add_conditional_edges("analyze_requirements", should_retrieve_history)  # 需求分析→历史检索
    # graph.add_conditional_edges("retrieve_history", should_retrieve_kb)  # 历史检索→知识库检索
    # graph.add_edge("retrieve_kb", "calculate_paths")
    graph.add_edge("analyze_requirements", "retrieve_and_build_prompt")  # 需求分析后直接进入合并节点
    graph.add_edge("retrieve_and_build_prompt", "calculate_paths")  # 合并节点后接入网络感知
    graph.add_conditional_edges("calculate_paths", should_validate)
    graph.add_conditional_edges("validate", should_retry)
    graph.add_edge("generate_response", END)
    
    return graph.compile()