"""
Common utilities and configuration for all MCP modules
"""
import sys
from azure.identity import DefaultAzureCredential

# ==========================================
# ⚙️ SHARED CONFIGURATION
# ==========================================
SUBSCRIPTION_ID = "11db554d-ae99-4053-8a1a-b964316d1bc9"
RESOURCE_GROUP = "ai-demo"
FACTORY_NAME = "my-demo-adf123"
KEY_VAULT_NAME = "kv-demo-user123"

# ==========================================
# 🔐 SHARED AUTHENTICATION
# ==========================================
credential = DefaultAzureCredential()

def log(message: str):
    """Print to stderr to avoid breaking MCP stdio protocol"""
    print(message, file=sys.stderr)
