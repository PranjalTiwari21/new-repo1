#!/usr/bin/env python3
"""Test MCP Server ADF Tools"""
import asyncio
import json

async def test_mcp_server():
    print("=" * 60)
    print("Testing MCP Server with New Azure Account")
    print("=" * 60)
    print()
    print("Account: pranjal.tiwari@Sigmoidanalytics.com")
    print("Subscription: Microsoft Azure Sponsorship (Prassana)")
    print("=" * 60)
    print()
    
    # Import the MCP server
    from server.main import mcp
    
    # Test 1: List all pipelines
    print("🧪 Test 1: Listing All Pipelines")
    print("-" * 60)
    try:
        result = await mcp.call_tool('list_all_pipelines', {})
        if result:
            print("✅ SUCCESS!")
            # MCP returns a list, access the content properly
            if isinstance(result, list) and len(result) > 0:
                # Result might be TextContent with .text or just the dict
                if hasattr(result[0], 'text'):
                    print(result[0].text)
                else:
                    print(result[0])
            else:
                print(result)
        else:
            print("❌ No result returned")
    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
    
    print()
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(test_mcp_server())
