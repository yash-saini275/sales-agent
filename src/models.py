from openai import AsyncOpenAI
from agents import OpenAIChatCompletionsModel
import os
from dotenv import load_dotenv

load_dotenv(override=True)

# API Keys
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Model Base URLs
GEMINI_BASE_URL = os.getenv("GEMINI_BASE_URL")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL")

# Clients
gemini_client = AsyncOpenAI(base_url=GEMINI_BASE_URL, api_key=GOOGLE_API_KEY)
ollama_client = AsyncOpenAI(base_url=OLLAMA_BASE_URL, api_key="anything")

# Model Name
GEMINI_MODEL_NAME = os.getenv("GEMINI_MODEL_NAME")
OLLAMA_MODEL_NAME = os.getenv("OLLAMA_MODEL_NAME")

# Models
gemini_model = OpenAIChatCompletionsModel(model=GEMINI_MODEL_NAME, openai_client=gemini_client)
ollama_model = OpenAIChatCompletionsModel(model=OLLAMA_MODEL_NAME, openai_client=ollama_client)
