#!/usr/bin/env python3
"""Test dependency query"""
import asyncio
import sys
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def test_dependencies():
    print("=" * 80)
    print("TESTING: Does PL_Copy_CSV_to_SQL have any dependencies?")
    print("=" * 80)
    
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "server.main"],
        env=None
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            print("\n🔧 Calling get_pipeline_dependencies('PL_Copy_CSV_to_SQL')...\n")
            result = await session.call_tool("get_pipeline_dependencies", arguments={"pipeline_name": "PL_Copy_CSV_to_SQL"})
            
            data = json.loads(result.content[0].text)
            
            print("📊 Result:")
            print(json.dumps(data, indent=2))
            
            print("\n" + "=" * 80)
            print("INTERPRETATION:")
            print("=" * 80)
            
            dependencies = data.get("depends_on", [])
            
            if dependencies:
                print(f"\n✅ YES - This pipeline depends on {len(dependencies)} other pipeline(s):")
                for dep in dependencies:
                    print(f"   - {dep}")
            else:
                print("\n❌ NO - This pipeline has NO dependencies (ExecutePipeline activities)")
                print("   It runs independently.")

if __name__ == "__main__":
    asyncio.run(test_dependencies())
