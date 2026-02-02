import json
import sys
from datetime import datetime, timedelta, timezone
from mcp.server.fastmcp import FastMCP
from azure.mgmt.datafactory import DataFactoryManagementClient
from azure.core.exceptions import ResourceNotFoundError
from .common import credential, SUBSCRIPTION_ID, RESOURCE_GROUP, FACTORY_NAME, log

def register_adf_tools(mcp: FastMCP):
    
    # ---------------------------------------------------------
    # TOOL 1: Get Pipeline Runs (For Scenario 4 - Debugging)
    # ---------------------------------------------------------
    @mcp.tool()
    def get_pipeline_runs(pipeline_name: str, days: int = 7) -> str:
        """
        Fetches the last 5 pipeline runs to diagnose failures.
        Improved to find errors even if the latest run was successful.
        """
        try:
            log(f"🔎 DEBUG: Searching for pipeline '{pipeline_name}' in ADF...")
            
            client = DataFactoryManagementClient(credential, SUBSCRIPTION_ID)
            end_time = datetime.now(timezone.utc)
            start_time = end_time - timedelta(days=days)
            
            filter_params = {
                "lastUpdatedAfter": start_time.isoformat(),
                "lastUpdatedBefore": end_time.isoformat(),
                "filters": [{
                    "operand": "PipelineName",
                    "operator": "Equals",
                    "values": [pipeline_name]
                }]
            }
            
            # Query Azure
            runs = client.pipeline_runs.query_by_factory(RESOURCE_GROUP, FACTORY_NAME, filter_params)
            
            # Check raw response
            if not runs.value:
                log("❌ DEBUG: Azure returned NO runs.")
                return json.dumps({
                    "source": "REAL_AZURE_API",
                    "status": "Not Found",
                    "message": f"No triggered runs found for '{pipeline_name}'. (Note: Debug runs are often excluded by API. Please use 'Trigger Now'.)"
                })

            log(f"✅ DEBUG: Found {len(runs.value)} runs.")
            
            # Sort runs by run_start (newest first) - Azure API doesn't guarantee order
            sorted_runs = sorted(
                runs.value, 
                key=lambda r: r.run_start if r.run_start else datetime.min.replace(tzinfo=timezone.utc),
                reverse=True
            )
            
            # Process last 5 runs (Latest first)
            run_history = []
            failed_run_details = None

            for run in sorted_runs[:5]:
                # Error Details capture karna
                error_msg = "None"
                if run.status == "Failed":
                    error_msg = run.message if run.message else "Unknown Error"
                    # Agar ye failure hai, toh isse save kar lo detail analysis ke liye
                    if not failed_run_details:
                        failed_run_details = error_msg

                run_history.append({
                    "run_id": run.run_id,
                    "status": run.status,
                    "run_start": run.run_start.isoformat() if run.run_start else None,
                    "error": error_msg
                })

            # AI ke liye final data structure
            return json.dumps({
                "source": "REAL_AZURE_API",
                "pipeline": pipeline_name,
                "latest_status": run_history[0]['status'],
                "run_history_count": len(run_history),
                "recent_runs": run_history,
                "primary_error_analysis": failed_run_details if failed_run_details else "No recent failures found."
            }, indent=2)

        except Exception as e:
            log(f"🔥 ERROR: {str(e)}")
            return json.dumps({"status": "Error", "details": str(e)})

    # ---------------------------------------------------------
    # TOOL 2: List All Pipelines (For Scenario 6 - Inventory)
    # ---------------------------------------------------------
    @mcp.tool()
    def list_all_pipelines() -> str:
        """
        Lists all pipelines in the Azure Data Factory.
        Useful for Discovery, Inventory & Risk Analysis.
        """
        try:
            client = DataFactoryManagementClient(credential, SUBSCRIPTION_ID)
            
            # Fetch List from Azure
            pipelines = client.pipelines.list_by_factory(RESOURCE_GROUP, FACTORY_NAME)
            
            pipeline_names = []
            for p in pipelines:
                pipeline_names.append(p.name)
            
            return json.dumps({
                "source": "REAL_AZURE_API",
                "factory_name": FACTORY_NAME,
                "total_pipelines": len(pipeline_names),
                "pipelines": pipeline_names
            }, indent=2)
        
        except Exception as e:
            return json.dumps({"status": "Error", "details": str(e)})

    # ---------------------------------------------------------
    # TOOL 3: Dependencies (For Scenario 1 - Lineage)
    # ---------------------------------------------------------
    @mcp.tool()
    def get_pipeline_dependencies(pipeline_name: str) -> str:
        """Find upstream dependencies (ExecutePipeline activity)."""
        try:
            client = DataFactoryManagementClient(credential, SUBSCRIPTION_ID)
            pipeline = client.pipelines.get(RESOURCE_GROUP, FACTORY_NAME, pipeline_name)
            
            dependencies = []
            # Check for ExecutePipeline Activity
            for activity in pipeline.activities:
                if activity.type == "ExecutePipeline":
                    # Dependency extraction logic differs slightly by SDK version
                    if hasattr(activity, 'pipeline') and hasattr(activity.pipeline, 'reference_name'):
                         dependencies.append(activity.pipeline.reference_name)
                    elif hasattr(activity, 'type_properties') and hasattr(activity.type_properties, 'pipeline'):
                         dependencies.append(activity.type_properties.pipeline.reference_name)

            return json.dumps({
                "pipeline": pipeline_name, 
                "depends_on": list(set(dependencies))
            }, indent=2)
        except Exception as e:
            return json.dumps({"status": "Error", "details": str(e)})

    # ---------------------------------------------------------
    # TOOL 4: Compare Configs (For Scenario 2 - Drift)
    # ---------------------------------------------------------
    @mcp.tool()
    def compare_pipeline_configs(pipeline_a: str, pipeline_b: str) -> str:
        """Compare two pipelines structure for Drift Analysis."""
        try:
            client = DataFactoryManagementClient(credential, SUBSCRIPTION_ID)
            p1 = client.pipelines.get(RESOURCE_GROUP, FACTORY_NAME, pipeline_a)
            p2 = client.pipelines.get(RESOURCE_GROUP, FACTORY_NAME, pipeline_b)
            
            return json.dumps({
                "pipeline_a": pipeline_a,
                "pipeline_a_activities": len(p1.activities),
                "pipeline_b": pipeline_b,
                "pipeline_b_activities": len(p2.activities),
                "structure_match": len(p1.activities) == len(p2.activities)
            }, indent=2)
        except Exception as e:
            return json.dumps({"status": "Error", "details": str(e)})