import asyncio
import sys
import os
from anthropic import Anthropic
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from dotenv import load_dotenv

load_dotenv()

async def chat_loop():
    venv_python = os.path.join(os.path.dirname(sys.executable), "python.exe")
    server_params = StdioServerParameters(command=venv_python, args=["weather_Israel.py"])
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools_response = await session.list_tools()
            print("\n=== MCP Server Connected Successfully! ===")
            print("Available tools:", [t.name for t in tools_response.tools])
            
            # יצירת רשימת כלים בפורמט שמתאים למודל
            available_tools = [{
                "name": tool.name,
                "description": tool.description,
                "input_schema": tool.inputSchema
            } for tool in tools_response.tools]

            anthropic = Anthropic()

            print("\nType your queries or 'quit' to exit.")
            while True:
                try:
                    query = input("\nQuery: ").strip()
                    if query.lower() in ['quit', 'exit']:
                        break
                    if not query:
                        continue

                    messages = [{"role": "user", "content": query}]
                    
                    # קריאה למודל של אנתרופיק עם הכלים
                    response = anthropic.messages.create(
                        model="claude-3-5-sonnet-20241022",
                        max_tokens=1000,
                        tools=available_tools,
                        messages=messages
                    )

                    print("\nAI Response:", response.content)

                except Exception as e:
                    print(f"\nError in chat loop: {e}")

if __name__ == "__main__":
    asyncio.run(chat_loop())
