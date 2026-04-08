"""工具注册中心"""
from typing import List, Dict, Any
from loguru import logger

from .base import BaseTool
from .web_search import WebSearchTool
from .csv_analyzer import CSVAnalyzerTool
from .multimodal_rag import MultiModalRAGTool


class ToolRegistry:
    """工具注册中心"""

    def __init__(self):
        self._tools: Dict[str, BaseTool] = {}

    def register(self, tool: BaseTool):
        """注册工具"""
        self._tools[tool.name] = tool
        logger.info(f"📦 工具已注册: {tool.name}")

    def get(self, name: str) -> BaseTool:
        """获取工具"""
        return self._tools.get(name)

    def get_all_tools(self) -> List[Any]:
        """获取所有启用的 LangChain 工具实例"""
        tools = []
        for tool in self._tools.values():
            if tool.is_enabled():
                tools.append(tool.get_tool())
        return tools

    def list_tools(self) -> List[Dict[str, Any]]:
        """列出所有工具信息"""
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "enabled": tool.is_enabled()
            }
            for tool in self._tools.values()
        ]


# 全局工具注册表实例
tool_registry = ToolRegistry()


def init_tools():
    """初始化所有工具"""
    # 注册网络搜索工具
    tool_registry.register(WebSearchTool())

    # 注册 CSV 分析工具
    tool_registry.register(CSVAnalyzerTool())

    # 注册多模态文档检索工具
    tool_registry.register(MultiModalRAGTool())

    enabled_count = sum(1 for t in tool_registry._tools.values() if t.is_enabled())
    logger.info(f"✅ 工具初始化完成，共 {len(tool_registry._tools)} 个工具，{enabled_count} 个已启用")
    return tool_registry