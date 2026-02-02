#!/usr/bin/env python3
"""Direct query demonstration - bypassing Ollama to show what tools would return"""
import asyncio
import sys
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def diagnose_pipeline_failure():
    print("=" * 80)
    print("SIMULATING: Why did PL_Copy_CSV_to_SQL fail?")
    print("=" * 80)
    print("\n🧠 AI Decision: I need to check the pipeline run history\n")
    
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "server.main"],
        env=None
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # Step 1: Get pipeline runs
            print("🔧 Step 1: Calling get_pipeline_runs('PL_Copy_CSV_to_SQL')...")
            result = await session.call_tool("get_pipeline_runs", arguments={"pipeline_name": "PL_Copy_CSV_to_SQL"})
            pipeline_data = json.loads(result.content[0].text)
            
            print("\n📊 Pipeline Run Data:")
            print(json.dumps(pipeline_data, indent=2))
            
            # Step 2: Check if there's a Key Vault related error
            if pipeline_data.get("status") == "Failed":
                error_msg = pipeline_data.get("error_details", "")
                print(f"\n❌ Status: FAILED")
                print(f"💡 Error Message: {error_msg}")
                
                # Check if it's Key Vault related
                if "Key" in error_msg or "Vault" in error_msg or "secret" in error_msg.lower():
                    print("\n🔍 Detected Key Vault issue. Checking Key Vault...")
                    
                    # Try to extract secret name (simple heuristic)
                    print("\n🔧 Step 2: Listing all secrets in Key Vault...")
                    result2 = await session.call_tool("list_all_secrets", arguments={})
                    secrets_data = json.loads(result2.content[0].text)
                    print("\n📋 Available Secrets:")
                    print(json.dumps(secrets_data, indent=2))
            
            print("\n" + "=" * 80)
            print("🤖 AI CONCLUSION:")
            print("=" * 80)
            if pipeline_data.get("status") == "Failed":
                error = pipeline_data.get("error_details", "Unknown error")
                print(f"\nThe pipeline PL_Copy_CSV_to_SQL failed due to:")
                print(f"❌ {error}")
                print("\nRoot Cause: Key Vault access or configuration issue.")
            else:
                print(f"\nStatus: {pipeline_data.get('status')}")
            print("=" * 80)

if __name__ == "__main__":
    asyncio.run(diagnose_pipeline_failure())
