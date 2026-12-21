import inspect

class ToolSchema:
    def python_type_to_schema_type(self, python_type):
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
        required = []
        signature = inspect.signature(function)
        for name, parameter in signature.parameters.items():
            if parameter.default is inspect.Parameter.empty:
                required.append(name)
        return required

    def generate_properties(self, function):
        properties = {}
        signature = inspect.signature(function)

        for name, parameter in signature.parameters.items():
            if parameter.annotation is inspect.Parameter.empty:
                raise TypeError(f"Parameter {name} in function {function} is missing a type annotation.")
            type_value = self.python_type_to_schema_type(parameter.annotation)
            properties[name] = {"type":type_value}
        return properties

    def generate_tool_schema(self, function):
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