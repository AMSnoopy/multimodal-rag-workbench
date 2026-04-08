"""工具基类"""
from typing import Any
from abc import ABC, abstractmethod


class BaseTool(ABC):
    """工具基类"""

    @property
    @abstractmethod
    def name(self) -> str:
        """工具名称"""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """工具描述"""
        pass

    @abstractmethod
    def get_tool(self) -> Any:
        """返回 LangChain 工具实例"""
        pass

    def is_enabled(self) -> bool:
        """工具是否启用"""
        return True