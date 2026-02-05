#!/usr/bin/env python3
"""
Automated test: Ask Azure OpenAI client to list all pipelines
This simulates a user asking the question in the interactive client
"""
import asyncio
import sys
from openai import AzureOpenAI
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Azure OpenAI Configuration
AZURE_OPENAI_KEY = "YOUR_AZURE_OPENAI_KEY"
AZURE_OPENAI_API_VERSION = "2025-01-01-preview"
DEPLOYMENT_NAME = "gpt-4o-mini"

# Initialize Azure OpenAI client
client = AzureOpenAI(
    azure_endpoint="https://ai-techdemo-2026.cognitiveservices.azure.com",
    api_key=AZURE_OPENAI_KEY,
    api_version=AZURE_OPENAI_API_VERSION
)

async def test_list_pipelines():
    print("=" * 70)
    print("🧪 Testing: Azure OpenAI + MCP Server Integration")
    print("=" * 70)
    print()
    print("Question: List all the pipelines")
    print()
    print("=" * 70)
    print()
    
    # Start MCP server
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "server.main"],
        env=None
    )

    print("🔌 Connecting to MCP Server...")
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools_list = await session.list_tools()
            
            print(f"✅ Connected! {len(tools_list.tools)} tools available")
            print()
            
            # Convert MCP tools to OpenAI format
            openai_tools = [{
                'type': 'function',
                'function': {
                    'name': t.name,
                    'description': t.description,
                    'parameters': t.inputSchema
                }
            } for t in tools_list.tools]
            
            # Prepare conversation
            messages = [
                {'role': 'system', 'content': 'You are an Azure Data Factory assistant. Use the available tools to answer questions about ADF pipelines.'},
                {'role': 'user', 'content': 'List all the pipelines'}
            ]
            
            print("🤖 Asking Azure OpenAI GPT-4o-mini...")
            
            # First call to Azure OpenAI
            response = client.chat.completions.create(
                model=DEPLOYMENT_NAME,
                messages=messages,
                tools=openai_tools,
                tool_choice="auto"
            )
            
            response_message = response.choices[0].message
            
            # Check if it wants to call a tool
            if response_message.tool_calls:
                print("✅ Azure OpenAI decided to call a tool!")
                print()
                
                messages.append(response_message)
                
                for tool_call in response_message.tool_calls:
                    fn_name = tool_call.function.name
                    fn_args = eval(tool_call.function.arguments) if tool_call.function.arguments else {}
                    
                    print(f"📞 Calling MCP Tool: {fn_name}")
                    print(f"   Arguments: {fn_args}")
                    print()
                    
                    # Execute tool via MCP
                    result = await session.call_tool(fn_name, arguments=fn_args)
                    output = result.content[0].text
                    
                    print("📊 MCP Tool Response:")
                    print("-" * 70)
                    print(output)
                    print("-" * 70)
                    print()
                    
                    # Add tool response to messages
                    messages.append({
                        'role': 'tool',
                        'content': output,
                        'tool_call_id': tool_call.id
                    })
                
                # Second call to synthesize answer
                print("🤖 Generating final answer with Azure OpenAI...")
                final_response = client.chat.completions.create(
                    model=DEPLOYMENT_NAME,
                    messages=messages
                )
                
                final_answer = final_response.choices[0].message.content
                print()
                print("=" * 70)
                print("✅ FINAL ANSWER:")
                print("=" * 70)
                print(final_answer)
                print("=" * 70)
                print()
                print(f"📊 Total tokens used: {final_response.usage.total_tokens}")
                
            else:
                print("⚠️ Azure OpenAI responded without calling tools:")
                print(response_message.content)

if __name__ == "__main__":
    asyncio.run(test_list_pipelines())
