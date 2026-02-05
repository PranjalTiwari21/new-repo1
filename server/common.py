"""
Common utilities and configuration for all MCP modules
"""
import sys
from azure.identity import DefaultAzureCredential

# ==========================================
# ⚙️ SHARED CONFIGURATION
# ==========================================
import os

SUBSCRIPTION_ID = "11db554d-ae99-4053-8a1a-b964316d1bc9"
TENANT_ID = "a206026b-23d3-4929-8f98-24a045a80772"
RESOURCE_GROUP = "rg-mcp-test"
FACTORY_NAME = "adf-mcp-bea7af"
KEY_VAULT_NAME = "kv-mcp-bea7af"
STORAGE_ACCOUNT_NAME = "stmcpdemobea7af"
LOCATION = "eastus"

# Set environment variables for Azure Identity
os.environ["AZURE_SUBSCRIPTION_ID"] = SUBSCRIPTION_ID
os.environ["AZURE_TENANT_ID"] = TENANT_ID

def log(message: str):
    """Print to stderr to avoid breaking MCP stdio protocol"""
    print(message, file=sys.stderr)

# Try AzureCliCredential explicitly first (more reliable for subprocess)
from azure.identity import AzureCliCredential, DefaultAzureCredential
try:
    # Use AzureCliCredential with explicit timeout
    credential = AzureCliCredential(process_timeout=60)
    log("✅ Using AzureCliCredential for authentication")
except Exception as e:
    # Fallback to DefaultAzureCredential
    credential = DefaultAzureCredential()
    log(f"⚠️ AzureCliCredential failed, using DefaultAzureCredential: {e}")
