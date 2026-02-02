#!/usr/bin/env python3
"""Direct test of MCP Key Vault tools"""
import asyncio
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def test_kv_tools():
    print("🚀 Testing Key Vault MCP Tools\n")
    
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "server.main"],
        env=None
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # Test 1: List all secrets
            print("=" * 60)
            print("TEST 1: list_all_secrets")
            print("=" * 60)
            result = await session.call_tool("list_all_secrets", arguments={})
            print(result.content[0].text)
            
            # Test 2: Validate specific secret (correct casing)
            print("\n" + "=" * 60)
            print("TEST 2: validate_keyvault_secret (SQLDbPassword)")
            print("=" * 60)
            result = await session.call_tool("validate_keyvault_secret", arguments={"secret_name": "SQLDbPassword"})
            print(result.content[0].text)
            
            # Test 3: List secret usages
            print("\n" + "=" * 60)
            print("TEST 3: list_secret_usages (SQLDbPassword)")
            print("=" * 60)
            result = await session.call_tool("list_secret_usages", arguments={"secret_name": "SQLDbPassword"})
            print(result.content[0].text)
            
            # Test 4: Predict rotation impact
            print("\n" + "=" * 60)
            print("TEST 4: predict_rotation_impact (SQLDbPassword)")
            print("=" * 60)
            result = await session.call_tool("predict_rotation_impact", arguments={"secret_name": "SQLDbPassword"})
            print(result.content[0].text)

if __name__ == "__main__":
    asyncio.run(test_kv_tools())
