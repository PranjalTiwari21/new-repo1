#!/usr/bin/env python3
"""
MCP Server for Azure Data Factory (REAL DATA ONLY)
"""
import json
import sys
from datetime import datetime, timedelta, timezone
from mcp.server.fastmcp import FastMCP
from azure.identity import DefaultAzureCredential
from azure.mgmt.datafactory import DataFactoryManagementClient
from azure.keyvault.secrets import SecretClient
from azure.core.exceptions import ClientAuthenticationError, ResourceNotFoundError

# ==========================================
# ⚙️ CONFIGURATION
# ==========================================
SUBSCRIPTION_ID = "b39e360d-3b40-4285-bc7d-11ef4344990d"
RESOURCE_GROUP = "rg_techdemo_2026"
FACTORY_NAME = "adf-demo-dev-adf"
KEY_VAULT_NAME = "kv-demo-user123"  # TODO: Update if you have a Key Vault
# ==========================================

mcp = FastMCP("Azure Real-Time Agent")
credential = DefaultAzureCredential()

def test_connection():
    """
    Checks Azure connectivity on startup. 
    If this fails, the server will warn you immediately.
    """
    print(f"🔌 Testing connection to Azure ADF: {FACTORY_NAME}...", file=sys.stderr)
    try:
        client = DataFactoryManagementClient(credential, SUBSCRIPTION_ID)
        # Try to get the factory metadata to verify access
        factory = client.factories.get(RESOURCE_GROUP, FACTORY_NAME)
        print(f"✅ SUCCESS: Connected to Data Factory '{factory.name}' (Location: {factory.location})", file=sys.stderr)
        return True
    except Exception as e:
        print(f"❌ CONNECTION FAILED: Could not connect to ADF.", file=sys.stderr)
        print(f"   Error: {str(e)}", file=sys.stderr)
        print("   👉 Tip: Run 'az login' in your terminal.", file=sys.stderr)
        return False

@mcp.tool()
def get_pipeline_logs(pipeline_name: str) -> str:
    """
    Fetch REAL logs from Azure ADF for the last 7 days.
    Returns 'Not Found' if no runs exist, instead of fake data.
    """
    try:
        client = DataFactoryManagementClient(credential, SUBSCRIPTION_ID)
        end_time = datetime.now(timezone.utc)
        start_time = end_time - timedelta(days=7)
        
        filter_params = {
            "lastUpdatedAfter": start_time.isoformat(),
            "lastUpdatedBefore": end_time.isoformat(),
            "filters": [{"operand": "PipelineName", "operator": "Equals", "values": [pipeline_name]}]
        }
        
        runs = client.pipeline_runs.query_by_factory(RESOURCE_GROUP, FACTORY_NAME, filter_params)
        
        if runs.value:
            latest = runs.value[0]
            # Capture error message if status is Failed
            error_msg = latest.message if latest.status == "Failed" else "No error message."
            
            return json.dumps({
                "source": "REAL_AZURE_API",
                "pipeline": pipeline_name,
                "run_id": latest.run_id,
                "status": latest.status,
                "run_start": latest.run_start.isoformat() if latest.run_start else None,
                "error_details": error_msg
            }, indent=2)
        
        return json.dumps({
            "source": "REAL_AZURE_API",
            "status": "Not Found", 
            "message": f"No runs found for '{pipeline_name}' in the last 7 days."
        })

    except Exception as e:
        return json.dumps({"status": "Error", "details": str(e)})

@mcp.tool()
def validate_keyvault_secret(secret_name: str) -> str:
    """Check if secret exists in Real Key Vault."""
    try:
        kv_url = f"https://{KEY_VAULT_NAME}.vault.azure.net/"
        # print(f"🔐 Connecting to Key Vault: {kv_url}...", file=sys.stderr)
        client = SecretClient(kv_url, credential)
        
        # Real call to verify existence
        client.get_secret(secret_name)
        
        return json.dumps({
            "source": "REAL_KEY_VAULT",
            "status": "Exists", 
            "secret": secret_name,
            "message": "Secret exists and is accessible."
        })
    except ResourceNotFoundError:
        return json.dumps({
            "source": "REAL_KEY_VAULT",
            "status": "Not Found",
            "details": f"Secret '{secret_name}' was not found in Key Vault."
        })
    except ClientAuthenticationError:
        return json.dumps({
            "source": "REAL_KEY_VAULT",
            "status": "Access Denied",
            "details": "Authentication failed. Check access policies."
        })
    except Exception as e:
        return json.dumps({
            "source": "REAL_KEY_VAULT",
            "status": "Error", 
            "details": str(e).split('\\n')[0] # Only take the first line
        })

if __name__ == "__main__":
    # 1. Run Connection Test FIRST
    if not test_connection():
        print("⚠️ WARNING: Azure connection failed. Tools will likely return errors.", file=sys.stderr)
    
    # 2. Start Server
    mcp.run(transport="stdio")