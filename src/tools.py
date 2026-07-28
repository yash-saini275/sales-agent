from agents import function_tool
from messanger import send_email, push
from sales_agents import sales_agent1, sales_agent2, sales_agent3

USE_EMAIL = True
TOOL_DESCRIPTION = "Use this tool to write a sales email. In the input, just instruct it to write a sales email."

def send_message(subject, text_body, html_body):
    if USE_EMAIL:
        send_email(subject, text_body, html_body)
    else:
        push(f"Subject: {subject}\n\n{text_body}")

@function_tool
def send_email_tool(subject: str, text_body: str, html_body: str) -> str:
    """
    Send out an email with the given subject and body to all sales prospects
    
    Args:
        subject: The subject of the email
        text_body: The body of the email as plain text
        html_body: The HTML body of the mmail
    """
    send_message(subject, text_body, html_body)
    return "Email send successfully"

sales_agent_tool1 = sales_agent1.as_tool(tool_name="sales_agent1", tool_description=TOOL_DESCRIPTION)
sales_agent_tool2 = sales_agent2.as_tool(tool_name="sales_agent2", tool_description=TOOL_DESCRIPTION)
sales_agent_tool3 = sales_agent3.as_tool(tool_name="sales_agent3", tool_description=TOOL_DESCRIPTION)

tools = [sales_agent_tool1, sales_agent_tool2, sales_agent_tool3, send_email_tool]