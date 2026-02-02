#!/usr/bin/env python3
"""Answer: How many pipelines are running successfully?"""
import asyncio
import sys
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def check_pipeline_success():
    print("=" * 80)
    print("QUERY: How many pipelines are running successfully?")
    print("=" * 80)
    
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "server.main"],
        env=None
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # Step 1: Get all pipelines
            print("\n📋 Step 1: Getting list of all pipelines...\n")
            result = await session.call_tool("list_all_pipelines", arguments={})
            data = json.loads(result.content[0].text)
            
            pipelines = data.get("pipelines", [])
            total_pipelines = len(pipelines)
            
            print(f"Found {total_pipelines} pipeline(s):")
            for i, name in enumerate(pipelines, 1):
                print(f"   {i}. {name}")
            
            # Step 2: Check status of each pipeline
            print(f"\n📊 Step 2: Checking latest run status for each pipeline...\n")
            
            success_count = 0
            failed_count = 0
            no_runs_count = 0
            
            pipeline_statuses = []
            
            for pipeline_name in pipelines:
                print(f"   Checking: {pipeline_name}...", end=" ")
                
                try:
                    result = await session.call_tool("get_pipeline_runs", 
                                                    arguments={"pipeline_name": pipeline_name, "days": 7})
                    run_data = json.loads(result.content[0].text)
                    
                    # Check if pipeline has runs
                    if run_data.get("status") == "Not Found":
                        print("❓ No runs found")
                        no_runs_count += 1
                        pipeline_statuses.append({
                            "name": pipeline_name,
                            "status": "No Runs",
                            "latest_status": None
                        })
                    else:
                        latest_status = run_data.get("latest_status")
                        
                        if latest_status == "Succeeded":
                            print(f"✅ {latest_status}")
                            success_count += 1
                            pipeline_statuses.append({
                                "name": pipeline_name,
                                "status": "Success",
                                "latest_status": latest_status
                            })
                        else:
                            print(f"❌ {latest_status}")
                            failed_count += 1
                            pipeline_statuses.append({
                                "name": pipeline_name,
                                "status": "Failed/Other",
                                "latest_status": latest_status
                            })
                
                except Exception as e:
                    print(f"⚠️  Error: {str(e)}")
                    pipeline_statuses.append({
                        "name": pipeline_name,
                        "status": "Error",
                        "latest_status": None
                    })
            
            # Step 3: Display results
            print("\n" + "=" * 80)
            print("ANSWER:")
            print("=" * 80)
            
            print(f"\n📊 Pipeline Success Summary (Last 7 Days):")
            print(f"\n   Total Pipelines: {total_pipelines}")
            print(f"   ✅ Running Successfully: {success_count}")
            print(f"   ❌ Failed/Other Status: {failed_count}")
            print(f"   ❓ No Recent Runs: {no_runs_count}")
            
            print(f"\n" + "=" * 80)
            print("DETAILED BREAKDOWN:")
            print("=" * 80)
            
            if success_count > 0:
                print(f"\n✅ Successful Pipelines ({success_count}):")
                for status in pipeline_statuses:
                    if status["status"] == "Success":
                        print(f"   • {status['name']}")
            
            if failed_count > 0:
                print(f"\n❌ Failed/Other Status Pipelines ({failed_count}):")
                for status in pipeline_statuses:
                    if status["status"] == "Failed/Other":
                        print(f"   • {status['name']} (Status: {status['latest_status']})")
            
            if no_runs_count > 0:
                print(f"\n❓ Pipelines with No Recent Runs ({no_runs_count}):")
                for status in pipeline_statuses:
                    if status["status"] == "No Runs":
                        print(f"   • {status['name']}")

if __name__ == "__main__":
    asyncio.run(check_pipeline_success())
