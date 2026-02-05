#!/usr/bin/env python3
"""
FastAPI Backend Server - Azure MCP Intelligence Platform
Bridges frontend with Azure OpenAI and MCP server
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict
from openai import AzureOpenAI
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# ==========================================
# Configuration
# ==========================================
AZURE_OPENAI_KEY = "YOUR_AZURE_OPENAI_KEY"
AZURE_OPENAI_API_VERSION = "2025-01-01-preview"
DEPLOYMENT_NAME = "gpt-4o-mini"

# Initialize Azure OpenAI client
client = AzureOpenAI(
    azure_endpoint="https://ai-techdemo-2026.cognitiveservices.azure.com",
    api_key=AZURE_OPENAI_KEY,
    api_version=AZURE_OPENAI_API_VERSION
)

# ==========================================
# FastAPI App
# ==========================================
app = FastAPI(
    title="Azure MCP Intelligence API",
    description="Backend API for Azure infrastructure intelligence platform",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================
# Request/Response Models
# ==========================================
class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None

class ToolCall(BaseModel):
    tool: str
    result: Dict

class ChatResponse(BaseModel):
    response: str
    tool_calls: List[ToolCall] = []
    tokens_used: int

# ==========================================
# MCP Session Manager
# ==========================================
class MCPSessionManager:
    def __init__(self):
        self.session = None
        self.tools_list = None

    async def get_session(self):
        """Get or create MCP session"""
        if self.session:
            return self.session, self.tools_list

        # Start MCP server
        server_params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "server.main"],
            env=None
        )

        # This creates a context that we can't easily reuse
        # For now, we'll create new sessions per request
        return None, None

    async def call_with_session(self, callback):
        """Execute callback with MCP session"""
        server_params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "server.main"],
            env=None
        )

        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                tools_list = await session.list_tools()
                return await callback(session, tools_list)

mcp_manager = MCPSessionManager()

# ==========================================
# Routes
# ==========================================

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "mcp_server": "connected",
        "azure_openai": "operational"
    }

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Chat with Azure OpenAI using MCP tools"""
    try:
        async def process_chat(session, tools_list):
            # Convert MCP tools to OpenAI format
            openai_tools = [{
                'type': 'function',
                'function': {
                    'name': t.name,
                    'description': t.description,
                    'parameters': t.inputSchema
                }
            } for t in tools_list.tools]

            # Prepare messages
            messages = [
                {'role': 'system', 'content': 'You are an Azure Data Factory assistant. Use available tools to answer questions about ADF pipelines and infrastructure.'},
                {'role': 'user', 'content': request.message}
            ]

            # First call to Azure OpenAI
            response = client.chat.completions.create(
                model=DEPLOYMENT_NAME,
                messages=messages,
                tools=openai_tools,
                tool_choice="auto"
            )

            response_message = response.choices[0].message
            tool_calls_log = []

            # Check if tools were called
            if response_message.tool_calls:
                messages.append(response_message)

                for tool_call in response_message.tool_calls:
                    fn_name = tool_call.function.name
                    fn_args = eval(tool_call.function.arguments) if tool_call.function.arguments else {}

                    # Execute tool via MCP
                    result = await session.call_tool(fn_name, arguments=fn_args)
                    output = result.content[0].text

                    # Log tool call
                    tool_calls_log.append({
                        "tool": fn_name,
                        "result": eval(output) if output.startswith('{') else {"data": output}
                    })

                    # Add to messages
                    messages.append({
                        'role': 'tool',
                        'content': output,
                        'tool_call_id': tool_call.id
                    })

                # Second call to synthesize answer
                final_response = client.chat.completions.create(
                    model=DEPLOYMENT_NAME,
                    messages=messages
                )

                return ChatResponse(
                    response=final_response.choices[0].message.content,
                    tool_calls=tool_calls_log,
                    tokens_used=final_response.usage.total_tokens
                )
            else:
                # Direct response without tools
                return ChatResponse(
                    response=response_message.content,
                    tool_calls=[],
                    tokens_used=response.usage.total_tokens
                )

        return await mcp_manager.call_with_session(process_chat)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/pipelines")
async def get_pipelines():
    """Get all Azure Data Factory pipelines with last run info"""
    try:
        async def fetch_pipelines(session, tools_list):
            # Step 1: Get all pipeline names
            result = await session.call_tool("list_all_pipelines", arguments={})
            output = result.content[0].text
            data = eval(output)
            
            pipelines = []
            
            if "pipelines" in data:
                # Step 2: For each pipeline, get run history
                for pipeline_name in data["pipelines"]:
                    # Get last run data
                    try:
                        run_result = await session.call_tool(
                            "get_pipeline_runs", 
                            arguments={"pipeline_name": pipeline_name, "days": 30}
                        )
                        run_output = run_result.content[0].text
                        run_data = eval(run_output)
                        
                        # Extract latest run info
                        last_run = None
                        status = "unknown"
                        
                        if "recent_runs" in run_data and len(run_data["recent_runs"]) > 0:
                            latest = run_data["recent_runs"][0]
                            last_run = latest.get("run_start")
                            status = latest.get("status", "unknown").lower()
                        
                        pipelines.append({
                            "name": pipeline_name,
                            "status": status,
                            "last_run": last_run
                        })
                    except Exception as e:
                        # If run data fetch fails, still include pipeline
                        print(f"Warning: Could not fetch run data for {pipeline_name}: {e}")
                        pipelines.append({
                            "name": pipeline_name,
                            "status": "unknown",
                            "last_run": None
                        })
            
            return {"pipelines": pipelines}
        
        return await mcp_manager.call_with_session(fetch_pipelines)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==========================================
# Main
# ==========================================
if __name__ == "__main__":
    import uvicorn
    print("=" * 70)
    print("🚀 Starting Azure MCP Intelligence Backend")
    print("=" * 70)
    print("📍 Server: http://localhost:8001")
    print("📍 API Docs: http://localhost:8001/docs")
    print("=" * 70)
    uvicorn.run(app, host="0.0.0.0", port=8001, log_level="info")
