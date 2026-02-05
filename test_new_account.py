#!/usr/bin/env python3
"""Test MCP ADF tools with current Azure account"""
import asyncio
from server.main import mcp

async def test_list_pipelines():
    """Test listing all ADF pipelines"""
    print("Testing MCP ADF Tools...")
    print("=" * 50)
    
    # Test list_all_pipelines tool
    result = await mcp.call_tool('list_all_pipelines', {
        'resource_group': 'rg_techdemo_2026',
        'factory_name': 'adf-demo-dev-adf'
    })
    
    if result:
        print("✅ MCP Tool Response:")
        print(result[0].text)
    else:
        print("❌ No result from MCP tool")

if __name__ == "__main__":
    asyncio.run(test_list_pipelines())
