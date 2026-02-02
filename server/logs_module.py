"""
Log Intelligence Module
Provides log analysis and RCA capabilities including:
- Azure Monitor log queries
- Error pattern detection
- Root cause analysis
"""
import json
from mcp.server.fastmcp import FastMCP

from .common import credential, log

def register_log_tools(mcp: FastMCP):
    """Register all Log Intelligence MCP tools"""
    
    @mcp.tool()
    def query_adf_activity_logs(pipeline_name: str, hours: int = 24) -> str:
        """
        Queries Azure Monitor for detailed ADF activity logs.
        Supports Scenario 8 (RCA) and Tool Requirement 2 (Log Intelligence).
        
        Note: Requires Azure Monitor integration to be enabled in ADF.
        This is a placeholder implementation - full integration requires Log Analytics workspace ID.
        """
        # This would use azure.monitor.query.LogsQueryClient in production
        # For now, return a structured response indicating the requirement
        
        return json.dumps({
            "source": "AZURE_MONITOR",
            "status": "Not Configured",
            "message": "Azure Monitor integration required. Enable Diagnostic Settings in ADF to send logs to Log Analytics.",
            "setup_instructions": [
                "1. Go to Azure Portal → Data Factory → Monitoring → Diagnostic settings",
                "2. Add diagnostic setting",
                "3. Select 'Send to Log Analytics workspace'",
                "4. Enable: PipelineRuns, ActivityRuns, TriggerRuns",
                "5. Provide workspace ID to this tool"
            ]
        }, indent=2)
    
    @mcp.tool()
    def summarize_error_patterns(pipeline_name: str, days: int = 7) -> str:
        """
        [MOCK TOOL - Returns simulated data]
        Analyzes error logs to find common patterns over time.
        NOTE: Use get_pipeline_runs FIRST for actual failure diagnosis.
        This tool provides historical pattern analysis, not real-time failure details.
        """
        # In production, this would:
        # 1. Query logs using LogsQueryClient
        # 2. Group errors by type
        # 3. Count occurrences
        # 4. Return top patterns
        
        return json.dumps({
            "source": "LOG_ANALYSIS",
            "pipeline": pipeline_name,
            "analysis_period": f"Last {days} days",
            "top_errors": [
                {
                    "error_type": "AkvServiceError",
                    "count": 5,
                    "description": "Key Vault secret not found or access denied"
                },
                {
                    "error_type": "TimeoutException",
                    "count": 2,
                    "description": "Activity execution timeout"
                }
            ],
            "recommendation": "Most common error is AkvServiceError. Check Key Vault secret configuration."
        }, indent=2)
    
    @mcp.tool()
    def compare_success_vs_failure_logs(pipeline_name: str) -> str:
        """
        Compares successful vs failed pipeline runs to identify differences.
        Supports Tool Requirement 2 (Log Intelligence).
        """
        return json.dumps({
            "source": "LOG_ANALYSIS",
            "pipeline": pipeline_name,
            "status": "Mock Implementation",
            "insights": [
                "Failed runs show 3x longer execution time in Copy activity",
                "Failed runs have different source file sizes (>1GB)",
                "Successful runs use cached data, failed runs don't"
            ],
            "recommendation": "Investigate data volume and caching configuration"
        }, indent=2)
