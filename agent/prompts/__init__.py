# 声明prompts为Python包，用于存放Prompt模板文件
# 后续若需添加模板路径管理、模板缓存等逻辑，可在此补充
import os

# 可选：定义模板文件夹路径，便于内部模块引用（避免硬编码路径）
PROMPT_DIR = os.path.dirname(os.path.abspath(__file__))

__all__ = ["PROMPT_DIR"]  # 暴露路径常量，供内部parser/nodes使用