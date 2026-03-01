import json
import random
from typing import Any, List, Dict

from mcp.types import (
    CallToolResult,
    GetPromptResult,
    ListPromptsResult,
    TextContent,
    Tool as MCPTool,
)

from agents.mcp import MCPServer


# -----------------------------------------------------------------------------
# Mock 天气数据
# -----------------------------------------------------------------------------
_WEATHER_DATA: dict[str, dict[str, Any]] = {
    "北京": {"condition": "晴", "temperature": 12, "humidity": 30, "wind": "北风 3级"},
    "上海": {"condition": "多云", "temperature": 18, "humidity": 65, "wind": "东南风 2级"},
    "广州": {"condition": "小雨", "temperature": 24, "humidity": 80, "wind": "南风 1级"},
    "深圳": {"condition": "阴", "temperature": 22, "humidity": 75, "wind": "东风 2级"},
    "杭州": {"condition": "晴", "temperature": 15, "humidity": 45, "wind": "西北风 2级"},
    "成都": {"condition": "阴", "temperature": 16, "humidity": 70, "wind": "东北风 1级"},
}


def _mock_get_weather(city: str) -> str:
    """返回指定城市的 Mock 天气信息（JSON 字符串）。"""
    if city in _WEATHER_DATA:
        data = _WEATHER_DATA[city]
    else:
        # 未知城市返回随机模拟数据
        conditions = ["晴", "多云", "阴", "小雨", "大风"]
        data = {
            "condition": random.choice(conditions),
            "temperature": random.randint(5, 35),
            "humidity": random.randint(20, 90),
            "wind": f"{'东南西北'[random.randint(0, 3)]}风 {random.randint(1, 5)}级",
        }
    result = {"city": city, **data}
    return json.dumps(result, ensure_ascii=False)


# -----------------------------------------------------------------------------
# Mock MCPServer
# -----------------------------------------------------------------------------
class WeatherMCPServer(MCPServer):
    """
    天气 MCP Server，实现 MCPServer 抽象接口。
    无需启动外部进程，直接在内存中处理工具调用。
    """

    # 工具定义列表
    _TOOLS: List[MCPTool] = [
        MCPTool(
            name="get_weather",
            description="查询指定城市的实时天气信息，返回天气状况、温度、湿度和风力。",
            inputSchema={
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "要查询天气的城市名称，例如：北京、上海、广州",
                    }
                },
                "required": ["city"],
            },
        )
    ]

    # 工具处理函数映射
    _HANDLERS: Dict[str, Any] = {
        "get_weather": lambda args: _mock_get_weather(args["city"]),
    }

    @property
    def name(self) -> str:
        return "WeatherMCPServer"

    async def connect(self) -> None:
        """Mock Server 无需连接外部服务，直接返回。"""
        pass

    async def cleanup(self) -> None:
        """Mock Server 无需清理外部资源，直接返回。"""
        pass

    async def list_tools(self, run_context=None, agent=None) -> list[MCPTool]:
        return self._TOOLS

    async def call_tool(
        self, tool_name: str, arguments: dict[str, Any] | None
    ) -> CallToolResult:
        handler = self._HANDLERS.get(tool_name)
        if handler is None:
            return CallToolResult(
                content=[TextContent(type="text", text=f"未知工具: {tool_name}")],
                isError=True,
            )
        try:
            result_text = handler(arguments or {})
            return CallToolResult(
                content=[TextContent(type="text", text=result_text)],
                isError=False,
            )
        except Exception as e:
            return CallToolResult(
                content=[TextContent(type="text", text=f"工具调用失败: {e}")],
                isError=True,
            )

    async def list_prompts(self) -> ListPromptsResult:
        return ListPromptsResult(prompts=[])

    async def get_prompt(
        self, name: str, arguments: dict[str, Any] | None = None
    ) -> GetPromptResult:
        return GetPromptResult(description=None, messages=[])