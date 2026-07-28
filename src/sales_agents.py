from agents import Agent
from models import gemini_model, ollama_model
from prompts import SALES_AGENT_INSTRUCTIONS

sales_agent1 = Agent(name = "Gemini Sales Agent", instructions=SALES_AGENT_INSTRUCTIONS, model=gemini_model)
sales_agent2 = Agent(name = "Ollama Sales Agent", instructions=SALES_AGENT_INSTRUCTIONS, model=ollama_model)
sales_agent3 = Agent(name = "Cowboy Sales Agent", instructions=SALES_AGENT_INSTRUCTIONS + "Speak like a cowboy", model=ollama_model)