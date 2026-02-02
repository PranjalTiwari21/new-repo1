#!/usr/bin/env python3
"""Check for recent pipeline runs - investigating data freshness"""
import asyncio
import sys
import json
from datetime import datetime, timezone, timedelta
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def check_data_freshness():
    print("=" * 80)
    print("DATA FRESHNESS INVESTIGATION")
    print("=" * 80)
    
    current_time = datetime.now(timezone.utc)
    print(f"\n🕐 Current Time (UTC): {current_time.isoformat()}")
    print(f"🕐 7 Days Ago: {(current_time - timedelta(days=7)).isoformat()}")
    print(f"🕐 1 Day Ago: {(current_time - timedelta(days=1)).isoformat()}")
    
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "server.main"],
        env=None
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # Check with different time ranges
            print("\n" + "=" * 80)
            print("TEST 1: Default Query (Last 7 Days)")
            print("=" * 80)
            result = await session.call_tool("get_pipeline_runs", arguments={"pipeline_name": "PL_Copy_CSV_to_SQL"})
            data = json.loads(result.content[0].text)
            
            if data.get("recent_runs"):
                print(f"\n✅ Found {len(data['recent_runs'])} runs")
                print("\nMost Recent Run:")
                latest = data['recent_runs'][0]
                print(f"  Run ID: {latest['run_id']}")
                print(f"  Status: {latest['status']}")
                print(f"  Started: {latest['run_start']}")
                
                # Calculate how old
                run_time = datetime.fromisoformat(latest['run_start'].replace('Z', '+00:00'))
                age = current_time - run_time
                print(f"  Age: {age.total_seconds() / 3600:.2f} hours ago")
                
                print("\nAll Run Times:")
                for i, run in enumerate(data['recent_runs'], 1):
                    run_time = datetime.fromisoformat(run['run_start'].replace('Z', '+00:00'))
                    age = current_time - run_time
                    print(f"  {i}. {run['run_start']} ({age.total_seconds() / 3600:.1f}h ago) - {run['status']}")
            else:
                print("❌ No runs found")
            
            # Try extending the range
            print("\n" + "=" * 80)
            print("TEST 2: Extended Query (Last 30 Days)")
            print("=" * 80)
            result2 = await session.call_tool("get_pipeline_runs", arguments={"pipeline_name": "PL_Copy_CSV_to_SQL", "days": 30})
            data2 = json.loads(result2.content[0].text)
            
            if data2.get("recent_runs"):
                print(f"\n✅ Found {len(data2['recent_runs'])} runs in 30-day window")
                print(f"   (vs {len(data.get('recent_runs', []))} in 7-day window)")
            
            print("\n" + "=" * 80)
            print("CONCLUSION")
            print("=" * 80)
            
            if data.get("recent_runs"):
                latest_run = data['recent_runs'][0]
                run_time = datetime.fromisoformat(latest_run['run_start'].replace('Z', '+00:00'))
                age_hours = (current_time - run_time).total_seconds() / 3600
                
                if age_hours > 24:
                    print(f"\n⚠️  Most recent run is {age_hours:.1f} hours old (>{int(age_hours/24)} days)")
                    print("💡 The pipeline hasn't run recently. Have you triggered it today?")
                else:
                    print(f"\n✅ Data is relatively fresh ({age_hours:.1f} hours old)")
            else:
                print("\n❌ No runs found in query window")

if __name__ == "__main__":
    asyncio.run(check_data_freshness())
