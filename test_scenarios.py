#!/usr/bin/env python3
"""
Scenario Test Script
Tests all 9 ready scenarios to validate the MCP Assistant capabilities
"""

# Test Queries for Each Scenario
SCENARIO_TESTS = {
    "Scenario 1: Dependency Failure Analysis": [
        "Show me the dependencies for pipeline PL_Copy_CSV_to_SQL",
        "Why did pipeline PL_Copy_CSV_to_SQL fail? Check if it depends on other pipelines."
    ],
    
    "Scenario 2: Environment Drift (Dev vs Prod)": [
        "Compare pipeline PL_Copy_CSV_to_SQL with itself to test drift detection",
        # Note: Would need a second pipeline for real comparison
    ],
    
    "Scenario 3: Hidden Performance Bottleneck": [
        "Show me the recent runs of PL_Copy_CSV_to_SQL and analyze performance",
        "Has the runtime of PL_Copy_CSV_to_SQL increased recently?"
    ],
    
    "Scenario 4: Secret Access Failure": [
        "Why did pipeline PL_Copy_CSV_to_SQL fail? Is it related to Key Vault?",
        "Check if secret WrongPassword123 exists in Key Vault"
    ],
    
    "Scenario 5: Secret Rotation Impact Analysis": [
        "If I rotate secret WrongPassword123, what will break?",
        "Which pipelines use the secret WrongPassword123?"
    ],
    
    "Scenario 6: ADF Insight - Risk Analysis": [
        "List all pipelines in my Data Factory",
        "Which pipelines are risky based on recent failures?"
    ],
    
    "Scenario 7: Change Impact Prediction": [
        "If I change secret WrongPassword123, what pipelines will be affected?",
        "Show me the impact of changing WrongPassword123"
    ],
    
    "Scenario 9: Policy Violation Detection": [
        "List all secrets in Key Vault",
        "Check if any pipelines are using secrets they shouldn't"
    ],
    
    "Scenario 10: Audit & Compliance": [
        "Show all secrets in Key Vault and which pipelines use them",
        "Generate a compliance report for secret usage"
    ]
}FF

# Print test plan
print("=" * 80)
print("SCENARIO TEST PLAN")
print("=" * 80)
print()

for scenario, queries in SCENARIO_TESTS.items():
    print(f"\n{scenario}")
    print("-" * 80)
    for i, query in enumerate(queries, 1):
        print(f"  {i}. {query}")

print("\n" + "=" * 80)
print("To execute tests, run the client and paste these queries one by one.")
print("=" * 80)
