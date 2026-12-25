import inspect

class ToolSchema:
    """Generate structured tool schemas from python functions. 

    Use Python introspection to extract function names, docstrings,
    parameter names, type annotations and default values. 

    Convert supported Python types into their corresponding schema 
    types and distinguish required parameters from optional ones. 

    The generated schemas provide a common representation of available 
    tool that adapters can translate into provider-specific function 
    declarations. 

    Schema generation inspects functions without excuting them.
    """
    def python_type_to_schema_type(self, python_type):
        """Convert a Python type into its corresponding schema type. 
        
        Map supported Python built-in types to their string-based schema 
        representations. 

        Args:
            python_type = A Python type extracted from a parameter's
                type annotation. 

        Returns:
            A string representing the corresponding schema type. 

        Raises: 
            TypeError: If the provided Python type is unsupported. 
        """
        type_dict = {
            str: "string",
            int: "integer",
            float: "number",
            bool: "boolean",
            dict: "object",
            list: "array"
        }
        if python_type not in type_dict:
            raise TypeError(f"the provided type {python_type} is an unsupported type")
        return type_dict[python_type]

    def get_required_parameters(self, function):
        """Extract the names of parameters without default values. 

        Inspect the function signature and identify parameters whose 
        default value is inspect.Parameter.empty. 

        Parameters with explicitly defined default values, including
        None, False and zero, are treated as optional. 

        Args:
            function: The Python function whose parameters are
                inspected. 
            
        Returns:
            A list of required parameter names in declaration order.
            Returns an empty list if no parameters are required. 

        Raise:
            TypeError: If the provided object is not callable or its
                type is unsupported by inspect.signature().
            ValueError: If the function signature cannot be determined.
        """
        required = []
        signature = inspect.signature(function)
        for name, parameter in signature.parameters.items():
            if parameter.default is inspect.Parameter.empty:
                required.append(name)
        return required

    def generate_properties(self, function):
        """Generate schema properties from a function's parameters.

        Inspect each parameter's type annotation (python_type like str) 
        and convert it into its corresponding schema type.

        Include both required and optional parameters in the
        generated properties.

        Args:
            function: The Python function whose parameters are used
                to generate schema properties.

        Returns:
            A dictionary mapping parameter names to their schema
            type definitions. Returns an empty dictionary if the
            function has no parameters.

        Raises:
            TypeError: If a parameter is missing a type annotation,
                uses an unsupported type, or the provided object
                cannot be inspected as a callable.
            ValueError: If the function signature cannot be determined.
        """
        properties = {}
        signature = inspect.signature(function)

        for name, parameter in signature.parameters.items():
            if parameter.annotation is inspect.Parameter.empty:
                raise TypeError(f"Parameter {name} in function {function} is missing a type annotation.")
            type_value = self.python_type_to_schema_type(parameter.annotation)
            properties[name] = {"type":type_value}
        return properties

    def generate_tool_schema(self, function):
        """Generate a complete tool schema from a Python function.

        Extract the function name and docstring, generate parameter
        properties and identify required parameters.

        The resulting schema describes the tool's purpose and input
        requirements for use by the tool registry and AI adapters.

        Args:
            function: A Python function with a non-empty docstring
                and supported parameter type annotations.

        Returns:
            A dictionary containing the following fields:

                name: The original Python function name.
                description: The function's docstring.
                parameters: An object schema containing parameter
                    properties and required parameter names.

        Raises:
            ValueError: If the function has a missing or empty
                docstring, or its signature cannot be determined.
            TypeError: If a parameter has a missing or unsupported
                type annotation.
            AttributeError: If the provided object does not expose
                the required function metadata.
        """
        tool_schema = {}
        tool_schema["name"] = function.__name__
        if not function.__doc__ or not function.__doc__.strip():
            raise ValueError (f"The docstring for function {function} is missing")

        tool_schema["description"] = function.__doc__
        properties = self.generate_properties(function)
        required = self.get_required_parameters(function)
        tool_schema["parameters"] = {
            "type" : "object",
            "properties" : properties,
            "required" : required
        }
        return tool_schema