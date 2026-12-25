import os 
import unittest
from unittest.mock import patch
from agentlens.gemini_client import GeminiClient
from google import genai
from unittest.mock import Mock

class GeminiCleintTest(unittest.TestCase):

    def test_missing_apiKey(self):
        test_env = {
            "GEMINI_MODEL": "gemini-3.5-flash-lite",
        }
        with patch("agentlens.gemini_client.load_dotenv"):
            with patch.dict(os.environ, test_env, clear=True):
                with self.assertRaises(ValueError):
                    GeminiClient()

    def test_missing_model_config(self):
        test_env = {
            "GEMINI_API_KEY": "api_key",
        }
        with patch("agentlens.gemini_client.load_dotenv"):
            with patch.dict(os.environ, test_env, clear=True):
                with self.assertRaises(ValueError):
                    GeminiClient()

    def test_valid_config(self):
        test_env = {
            "GEMINI_API_KEY": "api_key",
            "GEMINI_MODEL": "gemini-3.5-flash-lite",
        }
        
        with patch("agentlens.gemini_client.load_dotenv"):
            with patch.dict(os.environ, test_env, clear=True):
                with patch("agentlens.gemini_client.genai.Client") as mock_client:
                    test_model = GeminiClient()

        mock_client.assert_called_once_with(api_key="api_key")
        self.assertEqual(test_model.client, mock_client.return_value)
        self.assertEqual(test_model.model, "gemini-3.5-flash-lite")

    def test_successful_generation(self):
        test_env = {
                    "GEMINI_API_KEY": "api_key",
                    "GEMINI_MODEL": "gemini-3.5-flash-lite",
                }
        
        with patch("agentlens.gemini_client.load_dotenv"):
            with patch.dict(os.environ, test_env, clear=True):
                with patch("agentlens.gemini_client.genai.Client") as mock_client:
                    response = Mock()
                    response.output_text = "Hello"
                    response.steps = []
                    response.usage.total_tokens = 150
                    sdk = mock_client.return_value
                    create = sdk.interactions.create
                    create.return_value = response
                    mock_model = GeminiClient()

        self.assertIs(response, mock_model.generate("test")) 
        
    def test_api_connection_failure(self):
        test_env = {
            "GEMINI_API_KEY": "api_key",
            "GEMINI_MODEL": "gemini-3.5-flash-lite",
        }
        with patch("agentlens.gemini_client.load_dotenv"):
            with patch.dict(os.environ, test_env, clear=True):
                with patch("agentlens.gemini_client.genai.Client") as mock_client:
                    mock_client.return_value.interactions.create.side_effect = ConnectionError("Network unavailable")
                    gemini = GeminiClient()

        with self.assertRaises(ConnectionError):
            gemini.generate("test")

    def test_client_sends_tools_to_gemini(self):
        test_env = {
            "GEMINI_API_KEY": "api_key",
            "GEMINI_MODEL": "gemini-3.5-flash-lite"
        }

        prompt = "Read invoice INV_001"

        tools =[
            {
                "type": "function",
                "name": "read_invoice",
                "description": "Read an invoice"
            }
        ]

        with patch("agentlens.gemini_client.load_dotenv"):
            with patch.dict(os.environ, test_env, clear = True):
                with patch("agentlens.gemini_client.genai.Client") as mock_client:
                    sdk = mock_client.return_value
                    create = sdk.interactions.create
                    create.return_value.output_text = "Hello"

                    gemini = GeminiClient()

                    result = gemini.generate(prompt, tools=tools)

                    create.assert_called_once_with(
                        model = test_env["GEMINI_MODEL"],
                        input = prompt,
                        tools = tools,
                        timeout = 60.0
                    )

                    self.assertEqual(result, create.return_value)

    def test_client_sends_tool_result_with_previous_interaction_id(self):
        test_env = {
            "GEMINI_API_KEY": "api_key",
            "GEMINI_MODEL": "gemini-3.5-flash-lite"
        }

        prompt = "Read invoice INV_001"

        tools = [
            {
                "type": "function",
                "name": "read_invoice",
                "description": "Read an invoice"
            }
        ]
        tool_result = [
            {
                "type": "function_result",
                "name": "read_invoice",
                "call_id": "call_001",
                "result": [
                    {
                        "type": "text",
                        "text": '{"amount": 780}'
                    }
                ]
            }
        ]

        interaction_id = "interaction_001"

        with patch("agentlens.gemini_client.load_dotenv"):
            with patch.dict(os.environ, test_env, clear = True):
                with patch("agentlens.gemini_client.genai.Client") as mock_client:
                    sdk = mock_client.return_value
                    create = sdk.interactions.create
                    create.return_value.output_text = "Hello"

                    gemini = GeminiClient()

                    result = gemini.generate(
                        tool_result,
                        tools= tools,
                        previous_interaction_id=interaction_id
                    )
                    
                    create.assert_called_once_with(
                        model = test_env["GEMINI_MODEL"],
                        input = tool_result,
                        tools = tools,
                        previous_interaction_id = interaction_id,
                        timeout = 60.0
                    )

                    self.assertEqual(result.output_text, "Hello")
