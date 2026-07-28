from agents import Agent, output_guardrail, Runner, GuardrailFunctionOutput
from email_review import EmailReview
from models import gemini_model

checker = Agent(name="Checker", instructions="You review potential sales emails", model=gemini_model, output_type=EmailReview)

@output_guardrail
async def email_guardrail(ctx, agent, message):
    result = await Runner.run(checker, message, context=ctx.context)
    review = result.final_output
    is_problem = review.contains_placeholders or not review.is_professional
    return GuardrailFunctionOutput(output_info={"review": review}, tripwire_triggered=is_problem)