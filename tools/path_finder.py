# 备选路径计算算法

import heapq
from typing import List, Dict, Any

class PathFinder:
    @staticmethod
    def dijkstra(
        topology: Dict[str, Any], 
        source: str, 
        target: str, 
        metric: str = "delay"  # 支持"delay"/"bandwidth"/"reliability"
    ) -> List[str]:
        """基于Dijkstra算法计算最优路径"""
        # 构建图结构：{节点: [(邻居, 权重)]}
        graph = {node: [] for node in topology["nodes"]}
        for edge in topology["edges"].values():
            # 带宽取负值（因为Dijkstra默认找最小值，而带宽需要最大化）
            weight = edge[metric] if metric != "bandwidth" else -edge[metric]
            graph[edge["source"]].append((edge["target"], weight))
            graph[edge["target"]].append((edge["source"], weight))  # 假设链路双向
        
        # Dijkstra算法核心逻辑
        dist = {node: float('inf') for node in topology["nodes"]}
        dist[source] = 0
        prev = {node: None for node in topology["nodes"]}
        heap = [(0, source)]
        
        while heap:
            current_dist, u = heapq.heappop(heap)
            if current_dist > dist[u]:
                continue
            for v, weight in graph[u]:
                if dist[v] > dist[u] + weight:
                    dist[v] = dist[u] + weight
                    prev[v] = u
                    heapq.heappush(heap, (dist[v], v))
        
        # 从目标节点回溯重建路径
        path = []
        current = target
        while current:
            path.append(current)
            current = prev[current]
        return path[::-1] if path and path[-1] == source else []  # 反转路径（源→目标）

    @staticmethod
    def calculate_metrics(path: List[str], topology: Dict[str, Any]) -> Dict[str, float]:
        """计算路径的带宽、时延、可靠性指标"""
        edges = topology["edges"]
        metrics = {
            "bandwidth": float('inf'),  # 路径带宽由最小链路带宽决定
            "delay": 0.0,  # 总时延为各链路时延之和
            "reliability": 1.0  # 总可靠性为各链路可靠性乘积（假设链路独立）
        }
        
        for i in range(len(path) - 1):
            u, v = path[i], path[i+1]
            # 查找连接u和v的链路（简化逻辑）
            for edge in edges.values():
                if (edge["source"] == u and edge["target"] == v) or (edge["source"] == v and edge["target"] == u):
                    metrics["bandwidth"] = min(metrics["bandwidth"], edge["bandwidth"])
                    metrics["delay"] += edge["delay"]
                    metrics["reliability"] *= edge.get("reliability", 1.0)  # 默认为1.0
                    break
        return metrics