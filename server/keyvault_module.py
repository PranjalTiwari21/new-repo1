"""
Secret Governance Module
Provides Key Vault intelligence including:
- Secret existence validation
- Secret usage tracking across pipelines
- Access policy validation
- Rotation impact analysis
"""
import json
from mcp.server.fastmcp import FastMCP
from azure.keyvault.secrets import SecretClient
from azure.mgmt.datafactory import DataFactoryManagementClient
from azure.core.exceptions import ResourceNotFoundError, ClientAuthenticationError

from .common import credential, SUBSCRIPTION_ID, RESOURCE_GROUP, FACTORY_NAME, KEY_VAULT_NAME, log

def register_kv_tools(mcp: FastMCP):
    """Register all Key Vault-related MCP tools"""
    
    @mcp.tool()
    def validate_keyvault_secret(secret_name: str) -> str:
        """
        Check if secret exists in Real Key Vault.
        Supports Scenario 4 (Secret Access Failure).
        """
        try:
            kv_url = f"https://{KEY_VAULT_NAME}.vault.azure.net/"
            client = SecretClient(vault_url=kv_url, credential=credential)
            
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
                "details": str(e).split('\\n')[0]  # Only take the first line
            })
    
    @mcp.tool()
    def list_secret_usages(secret_name: str) -> str:
        """
        Scans all ADF pipelines to find where this secret is referenced.
        Critical for Scenario 5 (Rotation Impact) and Scenario 7 (Change Impact).
        """
        try:
            adf_client = DataFactoryManagementClient(credential, SUBSCRIPTION_ID)
            
            # List all pipelines
            pipelines = adf_client.pipelines.list_by_factory(RESOURCE_GROUP, FACTORY_NAME)
            
            usages = []
            
            for pipeline in pipelines:
                try:
                    pipeline_def = adf_client.pipelines.get(RESOURCE_GROUP, FACTORY_NAME, pipeline.name)
                    
                    # Search for secret reference in activities
                    for activity in pipeline_def.activities:
                        if hasattr(activity, 'linked_service_name'):
                            ls_name = activity.linked_service_name.reference_name
                            
                            # Get linked service details
                            try:
                                ls = adf_client.linked_services.get(RESOURCE_GROUP, FACTORY_NAME, ls_name)
                                
                                # Check if linked service uses Key Vault and references our secret
                                ls_json = str(ls.properties.type_properties)
                                if secret_name in ls_json:
                                    usages.append({
                                        "pipeline": pipeline.name,
                                        "linked_service": ls_name,
                                        "activity": activity.name
                                    })
                            except:
                                pass  # Skip if linked service not accessible
                
                except:
                    pass  # Skip if pipeline not accessible
            
            return json.dumps({
                "source": "REAL_AZURE_API",
                "secret": secret_name,
                "usage_count": len(usages),
                "pipelines": usages
            }, indent=2)
        
        except Exception as e:
            return json.dumps({"status": "Error", "details": str(e)})
    
    @mcp.tool()
    def list_all_secrets() -> str:
        """
        Lists all secrets in the Key Vault.
        Useful for inventory and compliance (Scenario 10: Audit & Compliance).
        """
        try:
            kv_url = f"https://{KEY_VAULT_NAME}.vault.azure.net/"
            client = SecretClient(vault_url=kv_url, credential=credential)
            
            secrets = client.list_properties_of_secrets()
            
            secret_list = []
            for secret in secrets:
                secret_list.append({
                    "name": secret.name,
                    "enabled": secret.enabled,
                    "updated_on": secret.updated_on.isoformat() if secret.updated_on else None
                })
            
            return json.dumps({
                "source": "REAL_KEY_VAULT",
                "vault": KEY_VAULT_NAME,
                "count": len(secret_list),
                "secrets": secret_list
            }, indent=2)
        
        except Exception as e:
            return json.dumps({"status": "Error", "details": str(e)})
    
    @mcp.tool()
    def predict_rotation_impact(secret_name: str) -> str:
        """
        Predicts the impact of rotating a secret.
        Combines secret usage data with pipeline criticality.
        Supports Scenario 5 (Secret Rotation Impact Analysis).
        """
        try:
            # First, find all usages
            usages_json = list_secret_usages(secret_name)
            usages_data = json.loads(usages_json)
            
            if usages_data.get("usage_count", 0) == 0:
                return json.dumps({
                    "secret": secret_name,
                    "impact": "NONE",
                    "message": "No pipelines use this secret."
                })
            
            # Analyze impact
            affected_pipelines = [u["pipeline"] for u in usages_data.get("pipelines", [])]
            
            return json.dumps({
                "secret": secret_name,
                "impact": "HIGH" if len(affected_pipelines) > 2 else "MEDIUM",
                "affected_pipeline_count": len(affected_pipelines),
                "affected_pipelines": affected_pipelines,
                "recommendation": f"Test rotation in dev environment first. {len(affected_pipelines)} pipeline(s) will need validation."
            }, indent=2)
        
        except Exception as e:
            return json.dumps({"status": "Error", "details": str(e)})
