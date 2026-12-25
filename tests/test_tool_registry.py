import unittest
from agentlens.tools.registry import ToolRegistry 
from agentlens.tools.schema import ToolSchema
from agentlens.tools.invoice import read_invoice
from agentlens.tools.invoice import find_purchase_order

class ToolRegistryTests(unittest.TestCase):

    def setUp(self):
        self.registry = ToolRegistry()
        self.schema = ToolSchema()

    # Test Cases for register function
    def test_tool_register(self):
        self.registry.register("read_invoice",read_invoice)
        self.assertEqual(self.registry.list_tools(), ["read_invoice"])

    def test_register_rejects_non_string_name(self):
        with self.assertRaises(TypeError):
            self.registry.register(234, read_invoice)

    def test_invalid_tool_function_registerFunction(self):
        with self.assertRaises(TypeError):
            self.registry.register("read_invoice", {"wrong"})

    def test_empty_tool_name_registerFunction(self):
        with self.assertRaises(ValueError):
            self.registry.register("", read_invoice)
    
    def test_whitespace_only_tool_name_registerFunction(self):
        with self.assertRaises(ValueError):
            self.registry.register("    ", read_invoice)

    def test_duplicate_register(self):
        self.registry.register("read_invoice", read_invoice)
        with self.assertRaises(ValueError):
            self.registry.register( "read_invoice", read_invoice)

    def test_registry_instances_are_independent(self):
        register_A = ToolRegistry()
        register_B = ToolRegistry()

        register_A.register("read_invoice", read_invoice)
        self.assertEqual(register_B.list_tools(), [])

    def test_register_strips_surrounding_whitespace(self):
        self.registry.register("   read_invoice   ", read_invoice)
        self.assertEqual(self.registry.list_tools(), ["read_invoice"])

    # Test Cases for execute function
    def test_tool_execute(self):
        self.registry.register("read_invoice",read_invoice)
        result = self.registry.execute("read_invoice", {"invoice_id": "INV-001"})
        expected_result = {
            "invoice_id": "INV-001",
            "supplier": "Müller GmbH",
            "purchase_order_id": "PO-001",
            "amount": 1500,
            "currency": "EUR"
        }
        self.assertEqual(result, expected_result)

    def test_invalid_tool_name_excuteFunction(self):
        tool_name = 234
        arguments = {"invoice_id": "INV-001"}
        with self.assertRaises(TypeError):
            self.registry.execute(tool_name, arguments)

    def test_invalid_tool_arguments_excuteFunction(self):
        tool_name = "read_invoice"
        arguments = ["123"]
        with self.assertRaises(TypeError):
            self.registry.execute(tool_name, arguments)

    def test_non_exisitent_tool_name_executeFunction(self):
        tool_name = "nonexistent tool"
        arguments = {"invoice_id": "INV-001"}
        with self.assertRaises(KeyError):
            self.registry.execute(tool_name, arguments)

    def test_empty_tool_name_executeFunction(self):
        tool_name = ""
        arguments = {"invoice_id": "INV-001"}
        with self.assertRaises(ValueError):
            self.registry.execute(tool_name, arguments)

    def test_whitespace_only_tool_name_executeFunction(self):
        tool_name = "     "
        arguments = {"invoice_id": "INV-001"}
        with self.assertRaises(ValueError):
            self.registry.execute(tool_name, arguments)

    def test_sig_executeFunction(self):
        self.registry.register("read_invoice", read_invoice)
        arguments = {"Cindy": "INV-001"}
        with self.assertRaises(TypeError):
            self.registry.execute("read_invoice", arguments)

    def test_execute_rejects_missing_arguments(self):
        self.registry.register("read_invoice", read_invoice)
        arguments = {}
        with self.assertRaises(TypeError):
            self.registry.execute("read_invoice", arguments)

    def test_execute_propagates_tool_error(self):
         # Arrange
        def failing_tool():
            raise ConnectionError("Database unavailable")

        self.registry.register("failing_tool", failing_tool)

        # Act and Assert
        with self.assertRaises(ConnectionError):
            self.registry.execute("failing_tool", {})

    # Test Cases for list_tools function
    def test_list_tool(self):
        self.registry.register("read_invoice",read_invoice)
        self.registry.register("find_purchase_order",find_purchase_order)
        self.assertEqual(self.registry.list_tools(), ["read_invoice", "find_purchase_order"])

    # Test Cases for has_tools function
    def test_has_tool(self):
        self.registry.register("read_invoice",read_invoice)
        self.assertTrue(self.registry.has_tool("read_invoice"))

    def test_empty_tool_name_hasToolFunction(self):
        with self.assertRaises(ValueError):
            self.registry.has_tool("")

    def test_has_tool_returns_false_for_unknown_tool(self):
        self.assertFalse(
            self.registry.has_tool("unknown_tool")
        )
    
    def test_whitespace_only_tool_name_hasToolFunction(self):
        with self.assertRaises(ValueError):
            self.registry.has_tool("  ")

    def test_empty_registry_returns_empty_schemas(self):
        self.assertEqual(self.registry.list_tool_schemas(), [])

    def test_single_registered_tool_returns_schema(self):
        def read_invoice(invoice_id: str) -> dict:
            """Retrieve a single invoice record by its ID."""
            return {}
        self.registry.register("read_invoice",read_invoice)

        expected = [
        {
            "name": "read_invoice",
            "description": "Retrieve a single invoice record by its ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "invoice_id": {"type": "string"}
                },
                "required": ["invoice_id"]
            }
        }]

        self.assertEqual(self.registry.list_tool_schemas(), expected)

    def test_multiple_registered_tools_return_schemas(self):
        def read_invoice(invoice_id: str) -> dict:
            """Retrieve a single invoice record by its ID."""
            return {}

        def find_purchase_order(purchase_order_id: str) -> dict:
            """Retrieve a single purchase order by its ID."""
            return {}
        
        self.registry.register("read_invoice",read_invoice)
        self.registry.register("find_purchase_order",find_purchase_order)

        expected = [
            {
                "name": "read_invoice",
                "description": "Retrieve a single invoice record by its ID.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "invoice_id": {"type": "string"}
                    },
                    "required": ["invoice_id"]
                }
            },
            {
                "name": "find_purchase_order",
                "description": "Retrieve a single purchase order by its ID.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "purchase_order_id": {"type": "string"}
                    },
                    "required": ["purchase_order_id"]
                }
            }
        ]

        self.assertEqual(self.registry.list_tool_schemas(), expected)

    def test_schema_uses_registered_name(self):
        def read_invoice(invoice_id: str) -> dict:
            """Retrieve a single invoice record by its ID."""
            return {}
        self.registry.register("get_invoice", read_invoice)
        expected = [
        {
            "name": "get_invoice",
            "description": "Retrieve a single invoice record by its ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "invoice_id": {"type": "string"}
                },
                "required": ["invoice_id"]
            }
        }]
        self.assertEqual(self.registry.list_tool_schemas(), expected)

    def test_invalid_tool_schema_propagates_error(self):
        def transfer_money(amount, recipient, currency):
            """Transfer money to a recipient."""
            return {}
        self.registry.register("transfer_money", transfer_money)

        with self.assertRaisesRegex(TypeError, "missing a type annotation"):
            self.registry.list_tool_schemas()


    

    


        




    