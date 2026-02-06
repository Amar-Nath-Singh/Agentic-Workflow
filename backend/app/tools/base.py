from abc import ABC, abstractmethod
from typing import Any, Callable, Awaitable


ToolFunction = Callable[..., Awaitable[Any]]
