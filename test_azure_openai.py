#!/usr/bin/env python3
"""
Test Azure OpenAI GPT-4o-mini Integration
Verifies the endpoint and API key work correctly
"""
from openai import AzureOpenAI

# Azure OpenAI Configuration
AZURE_OPENAI_KEY = "YOUR_AZURE_OPENAI_KEY"
AZURE_OPENAI_API_VERSION = "2025-01-01-preview"
DEPLOYMENT_NAME = "gpt-4o-mini"

# Initialize Azure OpenAI client
client = AzureOpenAI(
    azure_endpoint="https://ai-techdemo-2026.cognitiveservices.azure.com",
    api_key=AZURE_OPENAI_KEY,
    api_version=AZURE_OPENAI_API_VERSION
)

print("=" * 70)
print("🧪 Testing Azure OpenAI GPT-4o-mini Integration")
print("=" * 70)
print()
print("Endpoint: https://ai-techdemo-2026.cognitiveservices.azure.com")
print("Deployment: gpt-4o-mini")
print("API Version: 2025-01-01-preview")
print()
print("=" * 70)
print()

try:
    # Simple test message
    print("📤 Sending test message to Azure OpenAI...")
    response = client.chat.completions.create(
        model=DEPLOYMENT_NAME,
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Say 'Hello! Azure OpenAI GPT-4o-mini is working!' in one sentence."}
        ],
        max_tokens=100,
        temperature=0.7
    )
    
    print("✅ SUCCESS! Azure OpenAI Response:")
    print("-" * 70)
    print(response.choices[0].message.content)
    print("-" * 70)
    print()
    print(f"Model: {response.model}")
    print(f"Tokens used: {response.usage.total_tokens}")
    print()
    print("=" * 70)
    print("✅ Azure OpenAI GPT-4o-mini is fully operational!")
    print("=" * 70)
    
except Exception as e:
    print("❌ ERROR:", str(e))
    import traceback
    traceback.print_exc()
