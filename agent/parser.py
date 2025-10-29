# 结构化提取

import json
import re
from typing import Dict, Any, Optional

class RouterParser:
    @staticmethod
    def parse_requirements(llm_output: str) -> Optional[Dict[str, Any]]:
        """从LLM输出中解析需求（源节点、目标节点、KE）"""
        # 匹配```json ... ```格式的内容
        json_match = re.search(r"```json(.*?)```", llm_output, re.DOTALL)
        if not json_match:
            return None
        try:
            # 提取并解析JSON
            return json.loads(json_match.group(1).strip())
        except json.JSONDecodeError:
            return None

    @staticmethod
    def parse_path_result(llm_output: str) -> Optional[Dict[str, Any]]:
        """解析最终路径规划结果"""
        try:
            # 尝试直接解析JSON（若LLM输出纯JSON）
            return json.loads(llm_output)
        except json.JSONDecodeError:
            # 若包含在```json中，再次尝试提取
            json_match = re.search(r"```json(.*?)```", llm_output, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group(1).strip())
                except json.JSONDecodeError:
                    return None
            return None