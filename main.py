import argparse
from pathlib import Path
from agent.graph import create_router_graph

def load_input_from_file(file_path: str) -> str:
    """从文档文件读取需求（支持txt/md格式）"""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"文件不存在：{file_path}")
    return path.read_text(encoding="utf-8").strip()

def main():
    # 解析命令行参数
    parser = argparse.ArgumentParser(description="路由规划Agent")
    parser.add_argument("--input", "-i", help="输入文件路径（txt/md），若不指定则交互式输入")
    parser.add_argument("--history", action="store_true", help="使用历史记录")
    parser.add_argument("--kb", action="store_true", help="使用知识库")
    parser.add_argument("--sensor-url", help="网络感知接口地址", default="http://127.0.0.1:8000/api")
    args = parser.parse_args()

    # 创建Agent
    agent = create_router_graph()

    # 获取用户输入（文件或交互式）
    if args.input:
        try:
            user_input = load_input_from_file(args.input)
            print(f"已加载输入文件：{args.input}")
        except Exception as e:
            print(f"加载文件失败：{e}")
            return
    else:
        user_input = input("请输入路由需求：")

    # 运行Agent（传入控制参数）
    result = agent.invoke({
        "raw_input": user_input,
        "use_history": args.history,  # 命令行控制是否使用历史
        "use_kb": args.kb,            # 命令行控制是否使用知识库
        # "sensor_api_url": args.sensor_url    # 网络感知接口地址
    })

    # 输出结果
    print("\n===== 路由规划结果 =====")
    print(result["messages"][-1].content)

if __name__ == "__main__":
    main()