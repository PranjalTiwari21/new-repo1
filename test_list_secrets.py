#!/usr/bin/env python3
"""Test query: List all secrets in Key Vault"""
import asyncio
import sys
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def test_list_secrets():
    print("=" * 80)
    print("TESTING: List all secrets in Key Vault")
    print("=" * 80)
    
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "server.main"],
        env=None
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            print("\n🔧 Calling list_all_secrets()...\n")
            result = await session.call_tool("list_all_secrets", arguments={})
            
            data = json.loads(result.content[0].text)
            
            print("📊 Result:")
            print(json.dumps(data, indent=2))
            
            print("\n" + "=" * 80)
            print("VERIFICATION:")
            print("=" * 80)
            
            if data.get("status") == "Error":
                print(f"\n❌ ERROR: {data.get('details')}")
                return False
            
            secrets = data.get("secrets", [])
            total = len(secrets)
            vault_name = data.get("vault_name")
            
            if total > 0:
                print(f"\n✅ SUCCESS! Found {total} secret(s) in Key Vault '{vault_name}':\n")
                for secret in secrets:
                    name = secret.get("name")
                    enabled = secret.get("enabled")
                    status = "✅ Enabled" if enabled else "❌ Disabled"
                    print(f"   • {name} ({status})")
                
                return True
            else:
                print(f"\n⚠️  No secrets found in Key Vault '{vault_name}'")
                return False

if __name__ == "__main__":
    success = asyncio.run(test_list_secrets())
    sys.exit(0 if success else 1)
