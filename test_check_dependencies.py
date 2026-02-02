#!/usr/bin/env python3
"""Answer: Is there any dependency between pipelines?"""
import asyncio
import sys
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def check_dependencies():
    print("=" * 80)
    print("QUERY: Is there any dependency between pipelines?")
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
            
            # Step 2: Check dependencies for each pipeline
            print(f"\n📊 Step 2: Checking dependencies for each pipeline...\n")
            
            total_dependencies = 0
            dependency_map = {}
            
            for pipeline_name in pipelines:
                print(f"   Checking: {pipeline_name}...", end=" ")
                
                result = await session.call_tool("get_pipeline_dependencies", 
                                                arguments={"pipeline_name": pipeline_name})
                dep_data = json.loads(result.content[0].text)
                
                depends_on = dep_data.get("depends_on", [])
                
                if depends_on:
                    print(f"✅ Depends on {len(depends_on)} pipeline(s)")
                    dependency_map[pipeline_name] = depends_on
                    total_dependencies += len(depends_on)
                else:
                    print("❌ No dependencies")
                    dependency_map[pipeline_name] = []
            
            # Step 3: Display results
            print("\n" + "=" * 80)
            print("ANSWER:")
            print("=" * 80)
            
            if total_dependencies > 0:
                print(f"\n✅ YES - Found {total_dependencies} pipeline dependency/dependencies\n")
                
                print("Dependency Details:")
                for pipeline, deps in dependency_map.items():
                    if deps:
                        print(f"\n   📌 {pipeline}")
                        for dep in deps:
                            print(f"      └─→ depends on: {dep}")
                
                print(f"\n💡 Insight:")
                print(f"   {len([p for p in dependency_map if dependency_map[p]])} out of {total_pipelines} pipelines have dependencies")
                
            else:
                print(f"\n❌ NO - None of the pipelines have dependencies")
                print(f"\n   All {total_pipelines} pipelines run independently.")
                print(f"   They don't use 'ExecutePipeline' activities to call other pipelines.")

if __name__ == "__main__":
    asyncio.run(check_dependencies())
