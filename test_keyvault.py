#!/usr/bin/env python3
"""Test Key Vault connectivity"""
import sys
sys.path.insert(0, '/home/lenovo/my-demo-project')

from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

KEY_VAULT_NAME = "kv-demo-user123"
credential = DefaultAzureCredential()

try:
    kv_url = f"https://{KEY_VAULT_NAME}.vault.azure.net/"
    print(f"🔍 Connecting to Key Vault: {kv_url}")
    client = SecretClient(vault_url=kv_url, credential=credential)
    
    print("\n📋 Listing all secrets...")
    secrets = list(client.list_properties_of_secrets())
    
    print(f"\n✅ Found {len(secrets)} secret(s):")
    for secret in secrets:
        print(f"  - {secret.name} (Enabled: {secret.enabled})")
    
    # Test specific secret from screenshot
    print("\n🔍 Testing specific secret 'SQLDBPassword'...")
    try:
        secret = client.get_secret("SQLDBPassword")
        print(f"✅ SUCCESS: Secret 'SQLDBPassword' found and accessible!")
        print(f"   (Value length: {len(secret.value)} characters)")
    except Exception as e:
        print(f"❌ ERROR: {e}")
        
except Exception as e:
    print(f"❌ Connection failed: {e}")
    print("\n💡 Tip: Run 'az login' if you see authentication errors")
