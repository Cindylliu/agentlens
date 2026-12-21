from collections.abc import Callable
from typing import Any
import inspect 
from agentlens.tools.schema import ToolSchema


class ToolRegistry:
    def __init__(self) -> None:
       self._tools: dict[str,Callable] = {}
       self._schema = ToolSchema()

    def _validate_name(self, name: str) -> str:
        if not isinstance(name, str):
            raise TypeError("the provided register name should be string")
        cleaned = name.strip()
        if not cleaned:
            raise ValueError("the provided register name is empty")
        return cleaned

    def register(
        self,
        name: str,
        function: Callable
    ) -> None:
        name = self._validate_name(name)
        if not callable(function):
            raise TypeError("the function provided is not callable")
        if name in self._tools:
            raise ValueError("the provided register name is already in the tool register")

        self._tools[name] = function

    def execute(
        self,
        name: str,
        arguments: dict[str, Any]
    ) -> Any:
        name = self._validate_name(name)
        if not isinstance(arguments, dict):
            raise  TypeError("the provided arguments should be dictionaries")
        if name not in self._tools:
            raise KeyError("the tool doesn't exist")

        tool = self._tools[name]
        sig = inspect.signature(tool)
        try: 
            bound= sig.bind(**arguments)
        except TypeError as exc: 
            raise TypeError(f"Invalid arguments for tool '{name}': {exc}") from exc
        
        return tool(*bound.args, **bound.kwargs)
        
    def list_tools(self) -> list[str]:
        return list(self._tools.keys())

    def has_tool(self, name: str) -> bool:
        name = self._validate_name(name)
        return name in self._tools
    
    def list_tool_schemas(self) -> list[dict]:
        tool_schemas = []
        for name, function in self._tools.items(): 
            schema = self._schema.generate_tool_schema(function)
            schema["name"] = name
            tool_schemas.append(schema)
        return tool_schemas
        
        