import json
import sys
from datetime import datetime, timedelta, timezone
from mcp.server.fastmcp import FastMCP
from azure.mgmt.datafactory import DataFactoryManagementClient
from azure.core.exceptions import ResourceNotFoundError
from .common import credential, SUBSCRIPTION_ID, RESOURCE_GROUP, FACTORY_NAME, log

def register_adf_tools(mcp: FastMCP):
    
    # TOOL 1: Get Pipeline Runs
    @mcp.tool()
    def get_pipeline_runs(pipeline_name: str, days: int = 7) -> str:
        """Fetches pipeline run history for debugging."""
        try:
            log(f"🔎 Searching for pipeline '{pipeline_name}'...")
            client = DataFactoryManagementClient(credential, SUBSCRIPTION_ID)
            end_time = datetime.now(timezone.utc)
            start_time = end_time - timedelta(days=days)
            
            filter_params = {
                "lastUpdatedAfter": start_time.isoformat(),
                "lastUpdatedBefore": end_time.isoformat(),
                "filters": [{"operand": "PipelineName", "operator": "Equals", "values": [pipeline_name]}]
            }
            
            runs = client.pipeline_runs.query_by_factory(RESOURCE_GROUP, FACTORY_NAME, filter_params)
            
            if not runs.value:
                return json.dumps({"source": "REAL_AZURE_API", "status": "Not Found", "message": f"No runs found for '{pipeline_name}'"})

            sorted_runs = sorted(runs.value, key=lambda r: r.run_start if r.run_start else datetime.min.replace(tzinfo=timezone.utc), reverse=True)
            
            run_history = []
            failed_run_details = None
            failed_runs = []
            succeeded_runs = []

            for run in sorted_runs[:5]:
                run_info = {"run_id": run.run_id, "status": run.status, "run_start": run.run_start.isoformat() if run.run_start else None}
                
                if run.status == "Failed":
                    error_msg = run.message if run.message else "Unknown Error"
                    if not failed_run_details:
                        failed_run_details = error_msg
                    failed_runs.append(run_info)
                elif run.status == "Succeeded":
                    succeeded_runs.append(run_info)
                
                run_history.append(run_info)

            return json.dumps({
                "source": "REAL_AZURE_API",
                "pipeline": pipeline_name,
                "latest_status": run_history[0]['status'],
                "total_runs_analyzed": len(run_history),
                "failed_runs": {"count": len(failed_runs), "run_ids": [r["run_id"] for r in failed_runs], "timestamps": [r["run_start"] for r in failed_runs], "common_error": failed_run_details},
                "succeeded_runs": {"count": len(succeeded_runs), "run_ids": [r["run_id"] for r in succeeded_runs]},
                "all_runs": run_history
            }, indent=2)

        except Exception as e:
            return json.dumps({"status": "Error", "details": str(e)})
    
    # TOOL 2: Get Pipeline Status Summary
    @mcp.tool()
    def get_pipeline_status_summary(days: int = 7) -> str:
        """Returns summary of all pipelines categorized by status."""
        try:
            client = DataFactoryManagementClient(credential, SUBSCRIPTION_ID)
            all_pipelines = client.pipelines.list_by_factory(RESOURCE_GROUP, FACTORY_NAME)
            pipeline_names = [p.name for p in all_pipelines]
            
            failed_pipelines = []
            succeeded_pipelines = []
            in_progress_pipelines = []
            unknown_pipelines = []
            
            end_time = datetime.now(timezone.utc)
            start_time = end_time - timedelta(days=days)
            
            for pipeline_name in pipeline_names:
                try:
                    filter_params = {
                        "lastUpdatedAfter": start_time.isoformat(),
                        "lastUpdatedBefore": end_time.isoformat(),
                        "filters": [{"operand": "PipelineName", "operator": "Equals", "values": [pipeline_name]}]
                    }
                    runs = client.pipeline_runs.query_by_factory(RESOURCE_GROUP, FACTORY_NAME, filter_params)
                    
                    if runs.value:
                        latest_run = sorted(runs.value, key=lambda r: r.run_start if r.run_start else datetime.min.replace(tzinfo=timezone.utc), reverse=True)[0]
                        pipeline_info = {"name": pipeline_name, "last_run": latest_run.run_start.isoformat() if latest_run.run_start else None, "run_id": latest_run.run_id}
                        
                        if latest_run.status == "Failed":
                            pipeline_info["error"] = latest_run.message if latest_run.message else "Unknown error"
                            failed_pipelines.append(pipeline_info)
                        elif latest_run.status == "Succeeded":
                            succeeded_pipelines.append(pipeline_info)
                        elif latest_run.status in ["InProgress", "Queued"]:
                            in_progress_pipelines.append(pipeline_info)
                        else:
                            pipeline_info["status"] = latest_run.status
                            unknown_pipelines.append(pipeline_info)
                    else:
                        unknown_pipelines.append({"name": pipeline_name, "reason": f"No runs in last {days} days"})
                except:
                    pass
            
            return json.dumps({
                "source": "REAL_AZURE_API",
                "factory_name": FACTORY_NAME,
                "time_range_days": days,
                "total_pipelines": len(pipeline_names),
                "summary": {"failed": len(failed_pipelines), "succeeded": len(succeeded_pipelines), "in_progress": len(in_progress_pipelines), "unknown": len(unknown_pipelines)},
                "failed_pipelines": failed_pipelines,
                "succeeded_pipelines": succeeded_pipelines,
                "in_progress_pipelines": in_progress_pipelines,
                "unknown_pipelines": unknown_pipelines
            }, indent=2)
            
        except Exception as e:
            return json.dumps({"status": "Error", "details": str(e)})

    # TOOL 2B: Get Failed Pipelines Only
    @mcp.tool()
    def get_failed_pipelines(days: int = 7) -> str:
        """Returns ONLY failed pipeline names for concise responses."""
        try:
            client = DataFactoryManagementClient(credential, SUBSCRIPTION_ID)
            all_pipelines = client.pipelines.list_by_factory(RESOURCE_GROUP, FACTORY_NAME)
            pipeline_names = [p.name for p in all_pipelines]
            
            failed = []
            end_time = datetime.now(timezone.utc)
            start_time = end_time - timedelta(days=days)
            
            for pipeline_name in pipeline_names:
                try:
                    filter_params = {
                        "lastUpdatedAfter": start_time.isoformat(),
                        "lastUpdatedBefore": end_time.isoformat(),
                        "filters": [{"operand": "PipelineName", "operator": "Equals", "values": [pipeline_name]}]
                    }
                    runs = client.pipeline_runs.query_by_factory(RESOURCE_GROUP, FACTORY_NAME, filter_params)
                    
                    if runs.value:
                        sorted_runs = sorted(runs.value, key=lambda r: r.run_start if r.run_start else datetime.min.replace(tzinfo=timezone.utc), reverse=True)
                        if sorted_runs[0].status == "Failed":
                            failed.append(pipeline_name)
                except:
                    pass
            
            return json.dumps({"failed_count": len(failed), "failed_pipelines": failed, "message": f"Found {len(failed)} failed pipeline(s) in the last {days} days"}, indent=2)
            
        except Exception as e:
            return json.dumps({"status": "Error", "details": str(e)})

    # TOOL 3: List All Pipelines
    @mcp.tool()
    def list_all_pipelines() -> str:
        """Lists all pipelines in Azure Data Factory."""
        try:
            client = DataFactoryManagementClient(credential, SUBSCRIPTION_ID)
            pipelines = client.pipelines.list_by_factory(RESOURCE_GROUP, FACTORY_NAME)
            pipeline_names = [p.name for p in pipelines]
            
            return json.dumps({"source": "REAL_AZURE_API", "factory_name": FACTORY_NAME, "total_pipelines": len(pipeline_names), "pipelines": pipeline_names}, indent=2)
        except Exception as e:
            return json.dumps({"status": "Error", "details": str(e)})

    # TOOL 4: Get Pipeline Dependencies
    @mcp.tool()
    def get_pipeline_dependencies(pipeline_name: str) -> str:
        """Find upstream dependencies (ExecutePipeline activity)."""
        try:
            client = DataFactoryManagementClient(credential, SUBSCRIPTION_ID)
            pipeline = client.pipelines.get(RESOURCE_GROUP, FACTORY_NAME, pipeline_name)
            
            dependencies = []
            for activity in pipeline.activities:
                if activity.type == "ExecutePipeline":
                    if hasattr(activity, 'pipeline') and hasattr(activity.pipeline, 'reference_name'):
                        dependencies.append(activity.pipeline.reference_name)
                    elif hasattr(activity, 'type_properties') and hasattr(activity.type_properties, 'pipeline'):
                        dependencies.append(activity.type_properties.pipeline.reference_name)

            return json.dumps({"pipeline": pipeline_name, "depends_on": list(set(dependencies))}, indent=2)
        except Exception as e:
            return json.dumps({"status": "Error", "details": str(e)})

    # TOOL 4B: Check All Pipeline Dependencies
    @mcp.tool()
    def check_all_pipeline_dependencies(scope: str = "all") -> str:
        """Check dependencies for multiple pipelines. Use when user asks 'is there any dependency?' without specifying pipeline."""
        try:
            client = DataFactoryManagementClient(credential, SUBSCRIPTION_ID)
            
            if scope == "all":
                all_pipelines = client.pipelines.list_by_factory(RESOURCE_GROUP, FACTORY_NAME)
                pipeline_names = [p.name for p in all_pipelines]
                description = "all pipelines"
            elif scope == "failed":
                all_pipelines = client.pipelines.list_by_factory(RESOURCE_GROUP, FACTORY_NAME)
                pipeline_names_list = [p.name for p in all_pipelines]
                pipeline_names = []
                end_time = datetime.now(timezone.utc)
                start_time = end_time - timedelta(days=7)
                
                for pname in pipeline_names_list:
                    try:
                        filter_params = {
                            "lastUpdatedAfter": start_time.isoformat(),
                            "lastUpdatedBefore": end_time.isoformat(),
                            "filters": [{"operand": "PipelineName", "operator": "Equals", "values": [pname]}]
                        }
                        runs = client.pipeline_runs.query_by_factory(RESOURCE_GROUP, FACTORY_NAME, filter_params)
                        if runs.value:
                            sorted_runs = sorted(runs.value, key=lambda r: r.run_start if r.run_start else datetime.min.replace(tzinfo=timezone.utc), reverse=True)
                            if sorted_runs[0].status == "Failed":
                                pipeline_names.append(pname)
                    except:
                        pass
                description = "failed pipelines"
            else:
                return json.dumps({"error": "Invalid scope. Use 'all' or 'failed'"})
            
            results = []
            pipelines_with_dependencies = []
            pipelines_without_dependencies = []
            
            for pipeline_name in pipeline_names:
                try:
                    pipeline = client.pipelines.get(RESOURCE_GROUP, FACTORY_NAME, pipeline_name)
                    dependencies = []
                    
                    for activity in pipeline.activities:
                        if activity.type == "ExecutePipeline":
                            if hasattr(activity, 'pipeline') and hasattr(activity.pipeline, 'reference_name'):
                                dependencies.append(activity.pipeline.reference_name)
                            elif hasattr(activity, 'type_properties') and hasattr(activity.type_properties, 'pipeline'):
                                dependencies.append(activity.type_properties.pipeline.reference_name)
                    
                    unique_deps = list(set(dependencies))
                    result = {"pipeline": pipeline_name, "has_dependencies": len(unique_deps) > 0, "dependencies": unique_deps}
                    results.append(result)
                    
                    if unique_deps:
                        pipelines_with_dependencies.append(pipeline_name)
                    else:
                        pipelines_without_dependencies.append(pipeline_name)
                except Exception as e:
                    results.append({"pipeline": pipeline_name, "error": str(e)})
            
            return json.dumps({
                "scope": description,
                "total_checked": len(pipeline_names),
                "summary": {"with_dependencies": len(pipelines_with_dependencies), "without_dependencies": len(pipelines_without_dependencies)},
                "pipelines_with_dependencies": pipelines_with_dependencies,
                "pipelines_without_dependencies": pipelines_without_dependencies,
                "detailed_results": results
            }, indent=2)
            
        except Exception as e:
            return json.dumps({"status": "Error", "details": str(e)})

    # TOOL 5: Compare Pipeline Configs
    @mcp.tool()
    def compare_pipeline_configs(pipeline_a: str, pipeline_b: str) -> str:
        """Compare two pipelines for drift analysis."""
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