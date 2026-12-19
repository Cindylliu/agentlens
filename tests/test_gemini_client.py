import os 
import unittest
from unittest.mock import patch
from agentlens.gemini_client import GeminiClient
from google import genai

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
                    mock_client.return_value.interactions.create.return_value.output_text = "Hello"
                    test_model = GeminiClient()
                    result = test_model.generate("test")

        self.assertEqual(result, "Hello") 
        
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
        