#!/usr/bin/env python3
"""Test query: What is the latest run time of pipeline PL_Copy_CSV_to_SQL"""
import asyncio
import sys
import json
from datetime import datetime, timezone
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def test_latest_run_time():
    print("=" * 80)
    print("TESTING: What is the latest run time of pipeline PL_Copy_CSV_to_SQL?")
    print("=" * 80)
    
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "server.main"],
        env=None
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            print("\n🔧 Calling get_pipeline_runs('PL_Copy_CSV_to_SQL')...\n")
            result = await session.call_tool("get_pipeline_runs", arguments={"pipeline_name": "PL_Copy_CSV_to_SQL"})
            
            data = json.loads(result.content[0].text)
            
            print("📊 Full Result:")
            print(json.dumps(data, indent=2))
            
            print("\n" + "=" * 80)
            print("ANSWER TO QUERY:")
            print("=" * 80)
            
            if data.get("status") == "Not Found":
                print(f"\n❌ {data.get('message')}")
                return
            
            recent_runs = data.get("recent_runs", [])
            
            if not recent_runs:
                print("\n❌ No runs found for this pipeline")
                return
            
            # Get the most recent run (first in the sorted list)
            latest_run = recent_runs[0]
            
            run_start_utc = latest_run.get("run_start")
            status = latest_run.get("status")
            run_id = latest_run.get("run_id")
            
            if run_start_utc:
                # Parse the timestamp
                run_time = datetime.fromisoformat(run_start_utc.replace('Z', '+00:00'))
                current_time = datetime.now(timezone.utc)
                
                # Calculate how long ago
                time_diff = current_time - run_time
                hours_ago = time_diff.total_seconds() / 3600
                
                print(f"\n✅ LATEST RUN TIME:")
                print(f"   Pipeline: PL_Copy_CSV_to_SQL")
                print(f"   Run ID: {run_id}")
                print(f"   Started: {run_start_utc}")
                print(f"   Status: {status}")
                print(f"   Time Ago: {hours_ago:.1f} hours ago")
                
                # Show in IST for reference
                ist_offset = 5.5  # IST is UTC+5:30
                print(f"\n   📅 In Your Timezone (IST):")
                from datetime import timedelta
                ist_time = run_time + timedelta(hours=ist_offset)
                print(f"   {ist_time.strftime('%Y-%m-%d %I:%M:%S %p IST')}")
                
            else:
                print(f"\n⚠️  Run found but no start time available")
                print(f"   Run ID: {run_id}")
                print(f"   Status: {status}")

if __name__ == "__main__":
    asyncio.run(test_latest_run_time())
