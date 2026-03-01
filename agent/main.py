from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path

import openai
from dotenv import load_dotenv

from agent.skills.travel.Scripts.amap import create_amap_mcp_server
from agent.skills.travel.Scripts.weather import WeatherMCPServer

load_dotenv()


def _load_skills() -> str:
    """自动扫描 skills/ 各子目录下的 SKILL.md 文件并合并为 system prompt。"""
    skills_dir = Path(__file__).parent / "skills"
    md_files = sorted(skills_dir.glob("*/SKILL.md"))
    if not md_files:
        return ""
    sections = []
    for md_file in md_files:
        raw = md_file.read_text(encoding="utf-8", errors="surrogateescape")
        content = raw.encode(encoding="utf-8", errors="replace").decode("utf-8").strip()
        sections.append(f"# Skill: {md_file.stem}\n\n{content}")
    return "\n---\n\n".join(sections)


_SYSTEM_PROMPT = (
    f"{_load_skills()}\n\n"
    "【重要】你必须严格按照上述 Skill 中定义的策略执行任务，"
    "尤其是天气与出行方式的对应规则，不得根据自身判断调整推荐优先级。"
)


def _build_client() -> tuple[openai.OpenAI, str]:
    """构建 OpenAI 兼容客户端，使用阿里百炼接口。"""
    # 优先读取 QWEN_* 配置，其次 DASHSCOPE_*，最后 CLAUDE_*
    api_key = (
        os.getenv("QWEN_API_KEY")
        or os.getenv("DASHSCOPE_API_KEY")
        or os.getenv("CLAUDE_API_KEY")
    )

    base_url = (
        os.getenv("QWEN_BASE_URL")
        or os.getenv("CLAUDE_BASE_URL")
        or "https://dashscope.aliyuncs.com/compatible-mode/v1"
    )

    model = (
        os.getenv("QWEN_MODEL")
        or os.getenv("CLAUDE_MODEL")
        or "qwen-plus"
    )

    if not api_key:
        raise RuntimeError("未配置 DASHSCOPE_API_KEY 或 CLAUDE_API_KEY")

    client = openai.OpenAI(
        api_key=api_key,
        base_url=base_url,
    )
    return client, model


async def _fetch_mcp_tools(mcp_server) -> list[dict]:
    """从 MCP Server 获取工具列表，转换为 OpenAI tools 格式。"""
    raw_tools = await mcp_server.list_tools()
    tools = []
    for t in raw_tools:
        tools.append({
            "type": "function",
            "function": {
                "name": t.name,
                "description": t.description or "",
                "parameters": t.inputSchema,
            },
        })
    return tools


def _sanitize_text(text: str) -> str:
    """过滤掉无法被 UTF-8 编码的 surrogate 字符。"""
    return text.encode(encoding="utf-8", errors="replace").decode("utf-8")


async def _call_mcp_tool(mcp_server, tool_name: str, tool_input: dict) -> str:
    """调用 MCP 工具并返回结果字符串。"""
    result = await mcp_server.call_tool(tool_name, tool_input)
    parts = []
    for item in result.content:
        if hasattr(item, "text"):
            parts.append(_sanitize_text(item.text))
        else:
            parts.append(_sanitize_text(str(item)))
    return "\n".join(parts)


async def chat_loop() -> None:
    client, model = _build_client()

    # 初始化所有 MCP Server
    mcp_servers = [
        create_amap_mcp_server(),
        WeatherMCPServer(),
    ]

    print("正在连接 MCP 服务...")
    for server in mcp_servers:
        await server.connect()

    # 合并所有工具，并记录每个工具归属哪个 server
    tools: list[dict] = []
    tool_server_map: dict[str, object] = {}
    for server in mcp_servers:
        server_tools = await _fetch_mcp_tools(server)
        for t in server_tools:
            tool_server_map[t["function"]["name"]] = server
        tools.extend(server_tools)

    print(f"已加载 {len(tools)} 个工具，Agent 已启动，输入 'exit' 结束。")

    try:
        while True:
            user_input = input("你: ").strip()
            if not user_input:
                continue
            if user_input.lower() in {"exit", "quit"}:
                print("再见！")
                break

            # 构建对话消息
            messages = [
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": user_input},
            ]

            # 多轮工具调用循环
            while True:
                response = client.chat.completions.create(
                    model=model,
                    max_tokens=4096,
                    tools=tools,
                    messages=messages,
                )

                choice = response.choices[0]
                msg = choice.message

                # 将 assistant 回复加入消息历史
                messages.append(msg)

                # 判断是否需要调用工具
                if choice.finish_reason != "tool_calls" or not msg.tool_calls:
                    print("Agent:", msg.content or "（无文本回复）")
                    break

                # 执行所有工具调用
                for tool_call in msg.tool_calls:
                    tool_name = tool_call.function.name
                    try:
                        tool_input = json.loads(tool_call.function.arguments)
                    except json.JSONDecodeError:
                        tool_input = {}

                    print(f"  [调用工具] {tool_name}({json.dumps(tool_input, ensure_ascii=False)})")

                    try:
                        target_server = tool_server_map.get(tool_name)
                        if target_server is None:
                            raise ValueError(f"未找到工具 {tool_name} 对应的 MCP Server")
                        result_text = await _call_mcp_tool(target_server, tool_name, tool_input)
                    except Exception as e:
                        result_text = f"工具调用失败: {e}"

                    # 将工具结果加入消息历史
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result_text,
                    })
    finally:
        for server in mcp_servers:
            await server.cleanup()


def main() -> None:
    asyncio.run(chat_loop())


if __name__ == "__main__":
    main()