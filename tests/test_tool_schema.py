import unittest
from agentlens.tools.schema import ToolSchema
import datetime

class TestToolSchema(unittest.TestCase):
    def setUp(self):
        self.schema = ToolSchema()
    def test_generate_properties_returns_correct_types(self):
        def transfer_money(
            amount: float,
            recipient: str,
            currency: str = "EUR"
        ) -> dict:
            """Transfer money to a recipient."""
            return {}
        expected = {
                "amount": {
                    "type": "number"
                },
                "recipient": {
                    "type": "string"
                },
                "currency": {
                    "type": "string"
                }
                }
        actual = self.schema.generate_properties(transfer_money)

        self.assertEqual(actual, expected)
    
    def test_generate_tool_schema_returns_correct_types(self):
        def transfer_money(
                    amount: float,
                    recipient: str,
                    currency: str = "EUR"
                ) -> dict:
                    """Transfer money to a recipient."""
                    return {}
        expected = {
            "amount": {"type": "number"},
            "recipient": {"type": "string"},
            "currency": {"type": "string"}
        }
        actual = self.schema.generate_properties(transfer_money)

        self.assertEqual(actual, expected)

    def test_valid_function_generates_schema(self):
        def transfer_money(
                    amount: float,
                    recipient: str,
                    currency: str = "EUR"
                ) -> dict:
                    """Transfer money to a recipient."""
                    return {}
        expected = {
            "name": "transfer_money",
            "description": "Transfer money to a recipient.",
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {"type": "number"},
                    "recipient": {"type": "string"},
                    "currency": {"type": "string"}
                },
                "required": ["amount", "recipient"]
            }
        }
        actual = self.schema.generate_tool_schema(transfer_money)

        self.assertEqual(actual, expected)

    def test_missing_annotation_raises_type_error(self):
        def transfer_money(
                    amount,
                    recipient,
                    currency
                ) -> dict:
                    """Transfer money to a recipient."""
                    return {}
        with self.assertRaises(TypeError):
            self.schema.generate_tool_schema(transfer_money)
        
    def test_unsupported_type_raises_type_error(self):
        def transfer_money(
                    amount: datetime.datetime,
                    recipient: str,
                    currency: str = "EUR"
                ) -> dict:
                    """Transfer money to a recipient."""
                    return {}
        with self.assertRaises(TypeError):
            self.schema.generate_tool_schema(transfer_money)

    def test_missing_docstring_raises_value_error(self):
        def transfer_money(
                    amount: float,
                    recipient: str,
                    currency: str = "EUR"
                ) -> dict:
                    return {}
        with self.assertRaises(ValueError):
            self.schema.generate_tool_schema(transfer_money)

    def test_empty_docstring_raises_value_error(self):
        def transfer_money(
                    amount: float,
                    recipient: str,
                    currency: str = "EUR"
                ) -> dict:
                    """  """
                    return {}
        with self.assertRaises(ValueError):
            self.schema.generate_tool_schema(transfer_money)

    def test_function_without_parameters(self):
        def transfer_money(
                ) -> dict:
                    """Transfer money to a recipient."""
                    return {}
        expected = {
            "name": "transfer_money",
            "description": "Transfer money to a recipient.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
        actual = self.schema.generate_tool_schema(transfer_money)
        
        self.assertEqual(actual, expected)

    def test_function_with_only_optional_parameters(self):
        def get_currency(currency: str = "EUR"):
            """Get currency information."""
            return {}
        expected = {
            "name": "get_currency",
            "description": "Get currency information.",
            "parameters": {
                "type": "object",
                "properties": {
                    "currency": {"type": "string"}
                },
                "required": []
            }
        }
           
        actual = self.schema.generate_tool_schema(get_currency)
        self.assertEqual(actual, expected)

