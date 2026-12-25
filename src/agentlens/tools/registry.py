from collections.abc import Callable
from typing import Any
import inspect 
from agentlens.tools.schema import ToolSchema


class ToolRegistry:
    """Manage the registration, discovery and execution of agent tools.

    The registry maintains a mapping between registered tool names and 
    callable Python functions. It validates tool names and argument 
    structures before execution and generates tool schemas for AI models. 

    Tools must be explicitly registered before they can be executed. 

    Attributes: 
        _tools: A dictionary mapping registered tool names to callable 
            Python functions.
        _schema: a ToolSchema instance responsible for generating 
            structured descriptions of registered tools. 
    """
    
    def __init__(self) -> None:
       """Initialise an empty tool registry and its schema generator"""
       self._tools: dict[str,Callable] = {}
       self._schema = ToolSchema()

    def _validate_name(self, name: str) -> str:
        """Validate and normalise a tool name. 
        
        Remove leading and trailing whitespace and ensure that the 
        resulting name is a non-empty string.

        Args:
            name: The tool name to validate.
        
        Return: 
            The validated tool name with surrounding whitespace removed. 

        Raises: 
            TypeError: If the provided name is not a string. 
            ValueError: If that name is empty or contains only whitespace. 
        """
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
        """Register a callable function under a unique tool name. 

        Store a reference to the provided function for later execution.
        The registered name may differ from the original Python 
        function name.

        Args: 
            name: The unique name used to identify the tool. 
            function: The callable function associated with the tool. 
        
        Raises: 
            TypeError: If the name is not a string or the provided 
                function is not callable. 
            ValueError: If the name is empty or already registered. 
        """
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
        """Execute a registered tool with the provided arguments. 

        Retrieve the registered function and validate the supplied 
        arguments against its signature before invoking it. 

        Signature validation checks argument names and required
        parameter. The individual tool remains responsible for 
        validating argument types and business rules. 

        Args:
            name: The registered name of the tool to execute. 
            arguments: A dictionary mapping parameter names to their 
                corresponding argument values. 
        
        Returns:
            The result returned by the executed tool.

        Raises: 
            TypeError: If the name is not a string, arguments are not
                a dictionry, or the arguments do not match the 
                function signature. 
            ValueError: If the tool name is empty or the collable's 
                signature cannot be determined. 
            KeyError: If the requested tool is not registered. 

        Notes: 
            Exceptions raised during tool execution are propagated 
            to the caller.
        """
        name = self._validate_name(name)
        if not isinstance(arguments, dict):
            raise  TypeError("the provided arguments should be dictionaries")
        if name not in self._tools:
            raise KeyError("the tool doesn't exist")

        tool = self._tools[name]
        sig = inspect.signature(tool)
        try: 
            # Signature.bind() maps the set of positional and keyword arguments to a function's parameters without actually calling the function
            bound= sig.bind(**arguments)
        except TypeError as exc: 
            raise TypeError(f"Invalid arguments for tool '{name}': {exc}") from exc
        
        return tool(*bound.args, **bound.kwargs)
        
    def list_tools(self) -> list[str]:
        """Return the name of all registered tools.

        Return: 
            A list of registered tool name in registration order. 
            Returns an empty list if no tools have been registered. 
        """
        return list(self._tools.keys())

    def has_tool(self, name: str) -> bool:
        """Check whether a tool is registered under the given name.

        Args: 
            name: The tool name to look up.

        Returns: 
            True if the tool is registered, otherwise False.

        Raises: 
            TypeError: If the provided name is not a string. 
            ValueError: If the name is empty or contains only whitespace. 
        """
        name = self._validate_name(name)
        return name in self._tools
    
    def list_tool_schemas(self) -> list[dict]:
        """Generate structured schemas for all registered tools. 
        
        Generate a schema for each registered function using its 
        signature, type annotations and docstring. 

        Each schema uses the registered tool name so that AI models
        can request tools using the same identifiers recognised by
        the registry.

        Schema generation dose not execute the registered functions.

        Returns: 
            A list of dictionaries describing the registered tools, 
            their descriptions, parameter types and required parameters. 
            Returns an empty list if no tools have been registered 

        Raises: 
            TypeError: If a tool parameter has a missing or unsupported 
                type annotations.
            ValueError: If a registered function has a missing or 
            empty docstring, or its signature cannot be determined. 
        """
        tool_schemas = []
        for name, function in self._tools.items(): 
            schema = self._schema.generate_tool_schema(function)
            schema["name"] = name
            tool_schemas.append(schema)
        return tool_schemas
        
        