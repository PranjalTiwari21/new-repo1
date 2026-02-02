"""
Terraform & Infrastructure Drift Module
Provides infrastructure intelligence including:
- Terraform plan analysis
- Drift detection
- Risk assessment for infrastructure changes
"""
import json
import os
from mcp.server.fastmcp import FastMCP

from .common import log

def register_terraform_tools(mcp: FastMCP):
    """Register all Terraform-related MCP tools"""
    
    @mcp.tool()
    def analyze_terraform_plan(plan_file_path: str) -> str:
        """
        Parses a Terraform JSON plan and explains changes in plain English.
        Supports Tool Requirement 3 (Terraform & Infra Reasoning).
        
        Usage: First run 'terraform plan -out=plan.tfplan && terraform show -json plan.tfplan > plan.json'
        Then call this tool with the path to plan.json
        """
        try:
            if not os.path.exists(plan_file_path):
                return json.dumps({
                    "status": "Error",
                    "message": f"Plan file not found: {plan_file_path}"
                })
            
            with open(plan_file_path, 'r') as f:
                plan = json.load(f)
            
            changes = {
                "create": [],
                "update": [],
                "delete": []
            }
            
            # Parse resource changes
            for resource_change in plan.get("resource_changes", []):
                actions = resource_change["change"]["actions"]
                resource_type = resource_change["type"]
                resource_name = resource_change["name"]
                resource_id = f"{resource_type}.{resource_name}"
                
                if "create" in actions:
                    changes["create"].append(resource_id)
                elif "update" in actions:
                    changes["update"].append(resource_id)
                elif "delete" in actions:
                    changes["delete"].append(resource_id)
            
            # Risk analysis
            if changes["delete"]:
                risk_level = "HIGH"
                risk_reason = f"{len(changes['delete'])} resource(s) will be DELETED"
            elif changes["update"]:
                risk_level = "MEDIUM"
                risk_reason = f"{len(changes['update'])} resource(s) will be UPDATED"
            else:
                risk_level = "LOW"
                risk_reason = "Only new resources will be created"
            
            return json.dumps({
                "source": "TERRAFORM_PLAN",
                "summary": f"{len(changes['create'])} creates, {len(changes['update'])} updates, {len(changes['delete'])} deletes",
                "risk_level": risk_level,
                "risk_reason": risk_reason,
                "changes": changes
            }, indent=2)
        
        except json.JSONDecodeError:
            return json.dumps({
                "status": "Error",
                "message": "Invalid JSON in plan file. Ensure you used 'terraform show -json'"
            })
        except Exception as e:
            return json.dumps({"status": "Error", "details": str(e)})
    
    @mcp.tool()
    def explain_terraform_change(resource_type: str) -> str:
        """
        Provides plain English explanation of what a Terraform resource type does.
        Helps non-technical users understand infrastructure changes.
        """
        explanations = {
            "azurerm_storage_account": "Azure Storage Account - Stores files, blobs, and data lakes",
            "azurerm_virtual_network": "Virtual Network - Provides network isolation and connectivity",
            "azurerm_linux_virtual_machine": "Linux Virtual Machine - A cloud-based server running Linux",
            "azurerm_role_assignment": "RBAC Role Assignment - Grants permissions to users or services",
            "azurerm_data_factory": "Azure Data Factory - Orchestrates data pipelines",
            "azurerm_key_vault": "Azure Key Vault - Securely stores secrets and keys",
            "azurerm_log_analytics_workspace": "Log Analytics Workspace - Collects and analyzes logs"
        }
        
        explanation = explanations.get(resource_type, f"Azure resource of type: {resource_type}")
        
        return json.dumps({
            "resource_type": resource_type,
            "explanation": explanation
        })
