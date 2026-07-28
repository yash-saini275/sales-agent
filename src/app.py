from agents import Agent, Runner, trace
import asyncio
from guardrails import email_guardrail
from models import gemini_model
from prompts import SALES_MANAGER_INSTRUCTION, TASK
from tools import tools

async def main():
    sales_manager = Agent(name="Sales Manager", instructions=SALES_MANAGER_INSTRUCTION, tools=tools, model=gemini_model, output_guardrails=[email_guardrail])

    with trace("Sales Manager across different models"):
        result = await Runner.run(sales_manager, TASK)
    print(result.final_output)

if __name__ == "__main__":
    asyncio.run(main())