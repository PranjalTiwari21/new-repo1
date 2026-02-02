#!/usr/bin/env python3
"""Test pipeline listing functionality"""
import asyncio
import sys
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def test_list_pipelines():
    print("=" * 80)
    print("TESTING: List all pipelines in Azure Data Factory")
    print("=" * 80)
    
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "server.main"],
        env=None
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            print("\n🔧 Calling list_all_pipelines()...\n")
            result = await session.call_tool("list_all_pipelines", arguments={})
            
            data = json.loads(result.content[0].text)
            
            print("📊 Result:")
            print(json.dumps(data, indent=2))
            
            print("\n" + "=" * 80)
            print("VERIFICATION:")
            print("=" * 80)
            
            if data.get("status") == "Error":
                print(f"\n❌ ERROR: {data.get('details')}")
                return False
            
            pipelines = data.get("pipelines", [])
            total = data.get("total_pipelines", 0)
            
            if total > 0:
                print(f"\n✅ SUCCESS! Found {total} pipeline(s) in Data Factory '{data.get('factory_name')}':\n")
                for i, pipeline in enumerate(pipelines, 1):
                    print(f"   {i}. {pipeline}")
                
                # Check if our known pipeline is in the list
                if "PL_Copy_CSV_to_SQL" in pipelines:
                    print(f"\n✅ Known pipeline 'PL_Copy_CSV_to_SQL' found in list")
                else:
                    print(f"\n⚠️  Known pipeline 'PL_Copy_CSV_to_SQL' NOT found in list")
                
                return True
            else:
                print("\n❌ No pipelines found in the Data Factory")
                return False

if __name__ == "__main__":
    success = asyncio.run(test_list_pipelines())
    sys.exit(0 if success else 1)
