#!/usr/bin/env python3
"""
Direct test of ADF module without MCP framework
Tests if ADF tools work with current Azure account
"""

import sys
sys.path.insert(0, '/home/lenovo/my-demo-project')

from server.adf_module import list_all_pipelines
import asyncio

async def test():
    print("=" * 60)
    print("Testing ADF Connection with New Azure Account")
    print("=" * 60)
    print()
    print("Account: pranjal.tiwari@Sigmoidanalytics.com")
    print("Subscription: Microsoft Azure Sponsorship (Prassana)")
    print("ADF: adf-demo-dev-adf")
    print("Resource Group: rg_techdemo_2026")
    print()
    print("=" * 60)
    print()
    
    try:
        result = await list_all_pipelines(
            resource_group="rg_techdemo_2026",
            factory_name="adf-demo-dev-adf"
        )
        
        print("✅ SUCCESS! MCP ADF Tools are working!")
        print()
        print(result)
        
    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test())
