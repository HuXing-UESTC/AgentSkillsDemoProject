# Travel Agent
✨ 基于 OpenAI Agents SDK + MCP 协议的智能出行规划助手

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![OpenAI Agents](https://img.shields.io/badge/OpenAI%20Agents-SDK-green)](https://github.com/openai/openai-agents-python)
[![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey.svg)]()

智能出行规划 Agent，集成**实时天气**、**高德地图路线规划**、**多模式出行推荐**，基于 MCP（Model Context Protocol）实现工具自动调用。

---

## 🌟 项目介绍
Travel Agent 是一个**可扩展、低耦合、技能化**的智能出行助手。
通过 **Skill 架构** 让 Agent 自动加载能力，无需手动编写复杂 System Prompt。

核心能力：
- 自动获取目的地**实时天气**
- 支持**驾车 / 步行 / 骑行 / 公共交通**路线规划
- 根据天气**智能推荐最优出行方式**
- 基于 MCP 协议，轻松接入地图、天气、POI 等外部服务

---

## ✨ 功能特性
- 🌤 **实时天气查询**
  支持全国主要城市天气获取，用于智能决策。

- 🗺️ **高德地图全模式路线规划**
  地理编码 + 驾车 / 步行 / 骑行 / 公交一体化路线。

- 🧠 **天气驱动的智能推荐策略**
  - 晴天：优先步行/骑行
  - 阴天：优先公共交通/自驾
  - 雨天：强制推荐公共交通

- 🧩 **可插拔 Skill 架构**
  新增功能只需新增目录，系统**自动扫描、自动加载**。

---

## 📁 项目结构
```
AgentSkillsTestProject/
├── pyproject.toml          # 项目依赖与 uv 配置
├── .env                    # 环境变量（API KEY 等）
└── travel_agent/
    ├── main.py             # 主入口：Agent 启动、对话循环
    └── skills/
        └── travel/         # 出行技能
            ├── SKILL.md    # 技能描述（自动转为 System Prompt）
            └── Scripts/
                ├── amap.py           # 高德地图 MCP Server
                ├── weather.py        # 天气 MCP Server
                └── travel_tool.py   # 出行工具封装
```

---

## 🚀 快速开始

### 环境要求
- Python ≥ 3.11
- [uv](https://docs.astral.sh/uv/) 包管理器
- 阿里云百炼 / 通义千问 API Key

### 1. 克隆项目
```bash
git clone https://github.com/HuXing-UESTC/AgentSkillsDemoProject.git
cd AgentSkillsTestProject
```

### 2. 安装依赖
```bash
uv sync
```

### 3. 配置环境变量
在项目根目录创建 `.env` 文件：
```env
# 通义千问
QWEN_API_KEY=sk-xxxxxxxxxxxxxxxxxxxx
QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
QWEN_MODEL=qwen-plus

# 阿里云百炼（高德 MCP）
DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxxxxxx
```

### 4. 运行
```bash
uv run travel-agent
```

---

## 💬 使用示例
```
你: 帮我规划从三里屯到中关村的路线

[工具调用] maps_geo
[工具调用] get_weather
[工具调用] maps_direction_driving
[工具调用] maps_direction_walking
...

Agent:
当前北京天气晴天，18℃，推荐步行/骑行。
距离约 9km，预计 35 分钟。
```

---

## 🏗 技术架构
```
用户输入
    ↓
main.py → 自动加载 skills/*/SKILL.md
    ↓
通义千问 / 大模型
    ↓
MCP 工具调度
    ├─ 高德地图 MCP（SSE 云端）
    └─ 天气 MCP（本地）
```

---

## 📦 核心依赖
- `openai-agents` – Agent 与 MCP 协议框架
- `openai` – OpenAI 兼容接口
- `python-dotenv` – 环境变量管理
- `uv` – 现代 Python 包管理器

---

## 🧩 扩展新技能（超简单）
1. 在 `skills/` 新建目录，如 `hotel/`
2. 新建 `SKILL.md` 描述技能逻辑
3. 在 `Scripts/` 实现 MCP 工具
4. 重启 Agent → **自动生效**
```
