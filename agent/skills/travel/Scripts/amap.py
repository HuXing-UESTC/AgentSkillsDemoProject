import os
from typing import Any
from agents.mcp import MCPServerSse

# 假设 MCPServerSse 已从相关模块导入
# from some_module import MCPServerSse

def create_amap_mcp_server() -> Any:
    """
    创建高德地图 MCP Server 实例（SSE 云端方式）。

    环境变量:
        DASHSCOPE_API_KEY  阿里云百炼 API Key（必填）
                          申请地址: https://bailian.console.aliyun.com/

    用法示例:
        amap_server = create_amap_mcp_server()
        agent = Agent(
            name="地图助手",
            instructions="你是一个地图助手，可以查询地址、天气、路线等信息。",
            model=...,
            mcp_servers=[amap_server],
        )
    """
    dashscope_api_key = os.environ.get("DASHSCOPE_API_KEY", "")
    if not dashscope_api_key:
        raise ValueError(
            "未设置阿里云百炼 API Key，请设置环境变量 DASHSCOPE_API_KEY。\n"
            "申请地址: https://bailian.console.aliyun.com/"
        )

    return MCPServerSse(
        name="amap-maps",
        params={
            "url": "https://dashscope.aliyuncs.com/api/v1/mcps/amap-maps/sse",
            "headers": {
                "Authorization": f"Bearer {dashscope_api_key}",
            },
        },
        # 缓存工具列表，避免每次调用都重新拉取
        cache_tools_list=True,
    )