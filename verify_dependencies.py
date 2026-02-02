#!/usr/bin/env python3
"""Verify dependency result by checking pipeline activities"""
import sys
from azure.mgmt.datafactory import DataFactoryManagementClient
from azure.identity import DefaultAzureCredential

SUBSCRIPTION_ID = "11db554d-ae99-4053-8a1a-b964316d1bc9"
RESOURCE_GROUP = "ai-demo"
FACTORY_NAME = "my-demo-adf123"
PIPELINE_NAME = "PL_Copy_CSV_to_SQL"

credential = DefaultAzureCredential()
client = DataFactoryManagementClient(credential, SUBSCRIPTION_ID)

print("=" * 80)
print(f"VERIFYING: {PIPELINE_NAME} Activities")
print("=" * 80)

pipeline = client.pipelines.get(RESOURCE_GROUP, FACTORY_NAME, PIPELINE_NAME)

print(f"\n📋 Pipeline: {pipeline.name}")
print(f"📊 Total Activities: {len(pipeline.activities)}")
print("\nActivity Details:")
print("-" * 80)

for i, activity in enumerate(pipeline.activities, 1):
    print(f"\n{i}. Activity Name: {activity.name}")
    print(f"   Type: {activity.type}")
    
    if activity.type == "ExecutePipeline":
        print(f"   ⚠️  DEPENDENCY DETECTED!")
        if hasattr(activity, 'pipeline') and hasattr(activity.pipeline, 'reference_name'):
            print(f"   → Depends on: {activity.pipeline.reference_name}")
    elif activity.type == "Copy":
        print(f"   → Copy activity (no pipeline dependency)")
    
print("\n" + "=" * 80)
print("CONCLUSION:")
print("=" * 80)

has_dependencies = any(a.type == "ExecutePipeline" for a in pipeline.activities)

if has_dependencies:
    print("\n✅ Pipeline HAS dependencies (ExecutePipeline activities found)")
else:
    print("\n✅ Pipeline has NO dependencies (no ExecutePipeline activities)")
    print("   → The dependency tool result is CORRECT")
