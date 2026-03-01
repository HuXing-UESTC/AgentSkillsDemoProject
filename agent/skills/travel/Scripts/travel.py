from __future__ import annotations

from agent.skills.travel.Scripts.amap import create_amap_mcp_server

# 对外暴露统一入口，供 main.py 使用
get_amap_mcp_server = create_amap_mcp_server

__all__ = ["get_amap_mcp_server"]