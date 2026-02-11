from langchain.agents import create_agent
from langchain_classic.agents import AgentExecutor
from langchain_openai import ChatOpenAI
from tools import get_access_token, search_hotels, hotel_offers, book_hotel
from smtpEmail import send_booking_email
from dotenv import load_dotenv
import os

load_dotenv()

llm = ChatOpenAI()

tools = [
    search_hotels,
    hotel_offers,
    book_hotel,
    send_booking_email,
]

prompt="""You are a hotel booking agent. Always use tools.
RULES:
- Always use tools
- Never invent hotel data
- Only return structured output
- Never return raw tool JSON
- Always provide date to tools in yyyy-mm-dd format

If a tool returns success=false:
- do not stop
- try another hotel
- inform user clearly
- never hallucinate offers

After successful booking:
- call send_booking_email tool
- never summarize booking without sending email
- ask human_input for email address if not known
"""

agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=prompt,
    debug=False
)

result = agent.invoke({
    "messages": [
        {"role": "user", "content": "check for available hotels in New-York on 2026-04-20 and book the cheapest one for me."}
    ]
})

for i, msg in enumerate(result["messages"], 1):
    print(f"\n--- Message {i} ---")

    print("Type:", msg.__class__.__name__)
    print("Content:", msg.content)

    if hasattr(msg, "tool_calls") and msg.tool_calls:
        print("Tool Calls:", msg.tool_calls)

    if hasattr(msg, "name"):
        print("Tool Name:", getattr(msg, "name", None))
        
    if hasattr(msg, "error") and msg.error:
        print("Error:", msg.error)


