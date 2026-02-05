import asyncio
import sys
from openai import AzureOpenAI
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from colorama import init, Fore, Style

# Initialize colors for Windows/Linux
init(autoreset=True)

# Azure OpenAI Configuration
AZURE_OPENAI_ENDPOINT = "https://ai-techdemo-2026.cognitiveservices.azure.com/openai/deployments/gpt-4o-mini/chat/completions"
AZURE_OPENAI_KEY = "YOUR_AZURE_OPENAI_KEY"
AZURE_OPENAI_API_VERSION = "2025-01-01-preview"
DEPLOYMENT_NAME = "gpt-4o-mini"

# Initialize Azure OpenAI client
client = AzureOpenAI(
    azure_endpoint="https://ai-techdemo-2026.cognitiveservices.azure.com",
    api_key=AZURE_OPENAI_KEY,
    api_version=AZURE_OPENAI_API_VERSION
)

async def run_agent():
    print(f"{Fore.CYAN}🚀 Starting Client with Azure OpenAI (GPT-4o-mini)...{Style.RESET_ALL}")
    
    # Start the server defined above
    # We use sys.executable to ensure we use the same Python environment
    # Start MCP server as subprocess
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "server.main"],  # Use module syntax for server/main.py
        env=None
    )

    print(f"{Fore.CYAN}🔌 Connecting to Azure Intelligence Platform (server/main.py)...{Style.RESET_ALL}")

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools_list = await session.list_tools()
            
            print(f"{Fore.GREEN}✅ Connected to Server! Tools available:{Style.RESET_ALL}")
            for t in tools_list.tools:
                print(f"   - {t.name}")
            
            messages = [
                {'role': 'system', 'content': 'You are an Azure Diagnostics assistant. When explaining errors, be extremely concise. State the root cause directly in one sentence. Do NOT provide generic troubleshooting steps, "Actionable Advice", or "Help Links" unless explicitly asked.'}
            ]
            print(f"\n{Fore.YELLOW}🤖 AI Assistant Ready (Azure OpenAI GPT-4o-mini). Type 'exit' to quit.{Style.RESET_ALL}")

            while True:
                user_input = input(f"\n{Fore.WHITE}You: {Style.RESET_ALL}")
                if user_input.lower() in ["exit", "quit"]: break

                messages.append({'role': 'user', 'content': user_input})
                
                # Convert MCP tools format to Azure OpenAI format
                openai_tools = [{
                    'type': 'function',
                    'function': {
                        'name': t.name,
                        'description': t.description,
                        'parameters': t.inputSchema
                    }
                } for t in tools_list.tools]

                print(f"{Fore.YELLOW}🤔 Thinking...{Style.RESET_ALL}")
                
                # First call to Azure OpenAI (Brain)
                response = client.chat.completions.create(
                    model=DEPLOYMENT_NAME,
                    messages=messages,
                    tools=openai_tools,
                    tool_choice="auto"
                )

                response_message = response.choices[0].message
                
                # Check if Azure OpenAI wants to run a tool (Hands)
                if response_message.tool_calls:
                    messages.append(response_message)
                    
                    for tool_call in response_message.tool_calls:
                        fn_name = tool_call.function.name
                        fn_args = eval(tool_call.function.arguments)  # Parse JSON string to dict
                        
                        print(f"{Fore.MAGENTA}> Action: Calling {fn_name} via MCP...{Style.RESET_ALL}")
                        
                        # Execute tool on mcp_server.py
                        result = await session.call_tool(fn_name, arguments=fn_args)
                        output = result.content[0].text
                        
                        print(f"{Fore.BLUE}> Output: {output}{Style.RESET_ALL}")
                        
                        messages.append({
                            'role': 'tool',
                            'content': output,
                            'tool_call_id': tool_call.id
                        })
                    
                    # Second call to Azure OpenAI to synthesize answer
                    final_response = client.chat.completions.create(
                        model=DEPLOYMENT_NAME,
                        messages=messages
                    )
                    final_message = final_response.choices[0].message.content
                    print(f"\n{Fore.CYAN}🤖 Answer:{Style.RESET_ALL} {final_message}")
                    messages.append({'role': 'assistant', 'content': final_message})
                else:
                    answer = response_message.content
                    print(f"\n{Fore.CYAN}🤖 Answer:{Style.RESET_ALL} {answer}")
                    messages.append({'role': 'assistant', 'content': answer})

if __name__ == "__main__":
    try:
        asyncio.run(run_agent())
    except KeyboardInterrupt:
        print("\nGoodbye!")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()