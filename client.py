import asyncio
import sys
import ollama
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from colorama import init, Fore, Style

# Initialize colors for Windows/Linux
init(autoreset=True)

async def run_agent():
    print(f"{Fore.CYAN}🚀 Starting Client...{Style.RESET_ALL}")
    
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
            print(f"\n{Fore.YELLOW}🤖 AI Assistant Ready (Real Data Mode). Type 'exit' to quit.{Style.RESET_ALL}")

            while True:
                user_input = input(f"\n{Fore.WHITE}You: {Style.RESET_ALL}")
                if user_input.lower() in ["exit", "quit"]: break

                messages.append({'role': 'user', 'content': user_input})
                
                # Convert MCP tools format to Ollama format
                ollama_tools = [{
                    'type': 'function',
                    'function': {
                        'name': t.name,
                        'description': t.description,
                        'parameters': t.inputSchema
                    }
                } for t in tools_list.tools]

                print(f"{Fore.YELLOW}🤔 Thinking...{Style.RESET_ALL}")
                
                # First call to Ollama (Brain)
                response = ollama.chat(model='llama3.1', messages=messages, tools=ollama_tools)

                # Check if Ollama wants to run a tool (Hands)
                if response.get('message', {}).get('tool_calls'):
                    messages.append(response['message'])
                    for tool in response['message']['tool_calls']:
                        fn_name = tool['function']['name']
                        fn_args = tool['function']['arguments']
                        
                        print(f"{Fore.MAGENTA}> Action: Calling {fn_name} via MCP...{Style.RESET_ALL}")
                        
                        # Execute tool on mcp_server.py
                        result = await session.call_tool(fn_name, arguments=fn_args)
                        output = result.content[0].text
                        
                        print(f"{Fore.BLUE}> Output: {output}{Style.RESET_ALL}")
                        
                        messages.append({'role': 'tool', 'content': output})
                    
                    # Second call to Ollama to synthesize answer
                    final = ollama.chat(model='llama3.1', messages=messages)
                    print(f"\n{Fore.CYAN}🤖 Answer:{Style.RESET_ALL} {final['message']['content']}")
                    messages.append(final['message'])
                else:
                    print(f"\n{Fore.CYAN}🤖 Answer:{Style.RESET_ALL} {response['message']['content']}")
                    messages.append(response['message'])

if __name__ == "__main__":
    try:
        asyncio.run(run_agent())
    except KeyboardInterrupt:
        print("\nGoodbye!")
    except Exception as e:
        print(f"Error: {e}")