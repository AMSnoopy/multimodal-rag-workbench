"""网络搜索工具"""
import os
from loguru import logger

try:
    from langchain_tavily import TavilySearch
    TAVILY_AVAILABLE = True
except ImportError:
    TAVILY_AVAILABLE = False
    logger.warning("langchain-tavily 未安装，web_search 工具将不可用")

from config.settings import settings
from .base import BaseTool


class WebSearchTool(BaseTool):
    """网络搜索工具 - 使用 Tavily API 进行实时网络搜索"""

    @property
    def name(self) -> str:
        return "web_search"

    @property
    def description(self) -> str:
        return """搜索互联网信息，获取最新资讯、新闻、天气等实时数据。

适用场景：
- 查询最新的新闻资讯（如"今天的热点新闻"）
- 获取实时的天气信息（如"北京今天的天气"）
- 搜索最新的技术动态（如"2024年AI技术进展"）
- 查找当前时间相关的信息（如"最近上映的电影"）
- 查询事实性问题（如"马斯克是谁"）

使用时机：
- 当用户问到"最新的"、"今天的"、"最近的"、"现在的"等时间敏感词时
- 当用户询问新闻、天气、股票、体育比分等实时信息时
- 当本地知识库中没有相关信息时

示例问题：
- "今天北京的天气怎么样？"
- "最新的AI新闻"
- "2024年诺贝尔奖获得者是谁？"
"""

    def is_enabled(self) -> bool:
        """检查工具是否可用"""
        # 优先检查环境变量中的 TAVILY_API_KEY
        api_key = os.getenv("TAVILY_API_KEY") or settings.tavily_api_key
        return TAVILY_AVAILABLE and bool(api_key)

    def get_tool(self):
        """返回 Tavily 搜索工具实例"""
        if not self.is_enabled():
            raise RuntimeError(
                "WebSearch 工具不可用，请检查 TAVILY_API_KEY 配置。\n"
                "获取方式: https://tavily.com/"
            )

        try:
            # 获取 API key - 优先使用环境变量
            api_key = os.getenv("TAVILY_API_KEY") or settings.tavily_api_key

            # 创建 TavilySearch 实例
            tool = TavilySearch(
                max_results=2,
                api_key=api_key,
                search_depth="basic",
                include_answer=False,
                include_raw_content=False,
                include_images=False,
            )

            # 测试工具是否可用
            logger.info(f"✅ {self.name} 工具初始化成功")
            return tool

        except Exception as e:
            logger.error(f"❌ {self.name} 工具初始化失败: {e}")
            logger.info(f"提示: 请确保在 .env 文件中设置了 TAVILY_API_KEY")
            raise