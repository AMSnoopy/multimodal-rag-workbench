"""CSV 数据分析工具"""
import os
import pandas as pd
from typing import Optional, Any
from pathlib import Path
from loguru import logger

try:
    from llama_index.experimental.query_engine import PandasQueryEngine
    PANDAS_ENGINE_AVAILABLE = True
except ImportError:
    PANDAS_ENGINE_AVAILABLE = False
    logger.warning("llama-index 未安装，csv_analyzer 工具将不可用")

from langchain_core.tools import StructuredTool
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

from config.settings import settings
from .base import BaseTool


# 全局 CSV 数据存储
_csv_data_store: dict[str, pd.DataFrame] = {}
_default_csv_path: Optional[str] = None


class CSVQueryInput(BaseModel):
    """CSV 查询输入参数"""
    query: str = Field(description="要执行的数据分析查询，例如：'流失用户的平均月费是多少？'或'统计各州的客户数量'")
    csv_name: str = Field(default="default", description="要分析的CSV文件名称，默认使用 'default' 或最近上传的文件")


class CSVAnalyzerTool(BaseTool):
    """CSV 数据分析工具 - 使用 PandasQueryEngine 进行自然语言查询"""

    @property
    def name(self) -> str:
        return "csv_analyzer"

    @property
    def description(self) -> str:
        return """分析CSV数据文件。支持自然语言查询，例如：
        - 统计分析：'流失用户的平均月费是多少？'
        - 数据筛选：'列出所有月费大于70美元的用户'
        - 分组统计：'按州统计客户数量'
        - 趋势分析：'哪些特征的客户最容易流失？'
        使用前需要先上传CSV文件。"""

    def is_enabled(self) -> bool:
        """检查工具是否可用"""
        return PANDAS_ENGINE_AVAILABLE

    def get_tool(self) -> Any:
        """返回 LangChain 工具实例"""
        if not self.is_enabled():
            raise RuntimeError("CSVAnalyzer 工具不可用，请检查 llama-index 安装")

        try:
            tool = StructuredTool.from_function(
                func=self._analyze_csv,
                name=self.name,
                description=self.description,
                args_schema=CSVQueryInput
            )
            logger.info(f"✅ {self.name} 工具初始化成功")
            return tool
        except Exception as e:
            logger.error(f"❌ {self.name} 工具初始化失败: {e}")
            raise

    def _analyze_csv(self, query: str, csv_name: str = "default") -> str:
        """
        执行 CSV 数据分析

        Args:
            query: 自然语言查询
            csv_name: CSV 文件名称

        Returns:
            分析结果
        """
        try:
            # 获取 DataFrame
            df = self._get_dataframe(csv_name)
            if df is None:
                return "错误：没有可用的 CSV 数据。请先上传 CSV 文件。"

            logger.info(f"执行 CSV 分析查询: {query}")

            # 配置 LLM
            llm = ChatOpenAI(
                base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
                model="qwen3.5-plus",
                api_key=os.getenv("DASHSCOPE_API_KEY"),
                temperature=0
            )

            # 创建 PandasQueryEngine
            from llama_index.llms.langchain import LangChainLLM
            query_engine = PandasQueryEngine(
                df=df,
                verbose=False,
                synthesize_response=True,
                llm=LangChainLLM(llm=llm)
            )

            # 执行查询
            response = query_engine.query(query)
            result = str(response)

            logger.info(f"CSV 分析结果: {result[:200]}...")
            return result

        except Exception as e:
            logger.error(f"CSV 分析失败: {e}")
            return f"分析失败: {str(e)}"

    def _get_dataframe(self, csv_name: str) -> Optional[pd.DataFrame]:
        """获取指定名称的 DataFrame"""
        global _csv_data_store, _default_csv_path

        # 优先查找指定名称的数据
        if csv_name in _csv_data_store:
            return _csv_data_store[csv_name]

        # 如果指定名称找不到，尝试使用默认路径
        if _default_csv_path and os.path.exists(_default_csv_path):
            try:
                df = pd.read_csv(_default_csv_path)
                _csv_data_store["default"] = df
                return df
            except Exception as e:
                logger.error(f"读取默认 CSV 文件失败: {e}")

        # 返回最近上传的数据
        if _csv_data_store:
            latest_key = list(_csv_data_store.keys())[-1]
            logger.info(f"使用最近上传的数据: {latest_key}")
            return _csv_data_store[latest_key]

        return None


def load_default_csv(csv_path: str) -> bool:
    """
    加载默认 CSV 文件

    Args:
        csv_path: CSV 文件路径

    Returns:
        是否加载成功
    """
    global _default_csv_path, _csv_data_store

    try:
        if not os.path.exists(csv_path):
            logger.warning(f"CSV 文件不存在: {csv_path}")
            return False

        df = pd.read_csv(csv_path)
        _csv_data_store["default"] = df
        _default_csv_path = csv_path
        logger.info(f"✅ 默认 CSV 文件已加载: {csv_path}, 形状: {df.shape}")
        return True
    except Exception as e:
        logger.error(f"❌ 加载 CSV 文件失败: {e}")
        return False


def upload_csv_data(csv_name: str, df: pd.DataFrame) -> bool:
    """
    上传并存储 CSV 数据

    Args:
        csv_name: 数据名称
        df: DataFrame 对象

    Returns:
        是否上传成功
    """
    global _csv_data_store

    try:
        _csv_data_store[csv_name] = df
        logger.info(f"✅ CSV 数据已上传: {csv_name}, 形状: {df.shape}")
        return True
    except Exception as e:
        logger.error(f"❌ CSV 数据上传失败: {e}")
        return False


def get_available_csvs() -> list[dict[str, Any]]:
    """获取所有可用的 CSV 数据列表"""
    global _csv_data_store

    result = []
    for name, df in _csv_data_store.items():
        result.append({
            "name": name,
            "rows": len(df),
            "columns": len(df.columns),
            "column_names": list(df.columns[:10])  # 限制显示列名数量
        })
    return result


def clear_csv_data(csv_name: Optional[str] = None) -> bool:
    """
    清除 CSV 数据

    Args:
        csv_name: 要清除的数据名称，None 表示清除所有

    Returns:
        是否清除成功
    """
    global _csv_data_store, _default_csv_path

    try:
        if csv_name:
            if csv_name in _csv_data_store:
                del _csv_data_store[csv_name]
                logger.info(f"✅ 已清除 CSV 数据: {csv_name}")
                return True
            return False
        else:
            _csv_data_store.clear()
            _default_csv_path = None
            logger.info("✅ 已清除所有 CSV 数据")
            return True
    except Exception as e:
        logger.error(f"❌ 清除 CSV 数据失败: {e}")
        return False


# 尝试自动加载默认 CSV 文件
def _auto_load_default_csv():
    """自动加载默认 CSV 文件"""
    default_paths = [
        "telco_data.csv",
        "data/telco_data.csv",
        "../telco_data.csv",
    ]

    for path in default_paths:
        if os.path.exists(path):
            load_default_csv(path)
            break


# 模块初始化时自动加载
_auto_load_default_csv()
