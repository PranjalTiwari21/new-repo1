#!/usr/bin/env python3
"""
AI Reasoner for Terraform Plans
Analyzes plan.json and generates plain English summary with risk level
"""
import json
import sys

def analyze_plan(plan_file):
    """Parse Terraform plan and generate AI-friendly summary"""
    with open(plan_file, 'r') as f:
        plan = json.load(f)
    
    changes = {
        "create": [],
        "update": [],
        "delete": [],
        "replace": []
    }
    
    # Parse resource changes
    for rc in plan.get("resource_changes", []):
        actions = rc["change"]["actions"]
        resource_id = f"{rc['type']}.{rc['name']}"
        
        if "delete" in actions and "create" in actions:
            changes["replace"].append(resource_id)
        elif "delete" in actions:
            changes["delete"].append(resource_id)
        elif "create" in actions:
            changes["create"].append(resource_id)
        elif "update" in actions:
            changes["update"].append(resource_id)
    
    # Determine risk level
    if changes["delete"] or changes["replace"]:
        risk_level = "🔴 HIGH RISK"
        risk_icon = "🚨"
    elif changes["update"]:
        risk_level = "🟡 MEDIUM RISK"
        risk_icon = "⚠️"
    else:
        risk_level = "🟢 LOW RISK"
        risk_icon = "✅"
    
    # Generate markdown output
    total_changes = sum(len(v) for v in changes.values())
    
    output = f"""## {risk_icon} Terraform Plan Analysis

**Risk Level:** {risk_level}

### 📊 Change Summary

| Action | Count | Resources |
|--------|-------|-----------|
| ✅ Create | {len(changes['create'])} | {', '.join(changes['create'][:3]) if changes['create'] else 'None'} |
| 🔄 Update | {len(changes['update'])} | {', '.join(changes['update'][:3]) if changes['update'] else 'None'} |
| ❌ Delete | {len(changes['delete'])} | {', '.join(changes['delete'][:3]) if changes['delete'] else 'None'} |
| 🔁 Replace | {len(changes['replace'])} | {', '.join(changes['replace'][:3]) if changes['replace'] else 'None'} |

**Total Changes:** {total_changes}

### 🤖 AI Analysis

"""
    
    # Add risk-specific analysis
    if changes["delete"]:
        output += f"⚠️ **DESTRUCTIVE CHANGES DETECTED:**\n"
        for resource in changes["delete"]:
            output += f"- `{resource}` will be **DELETED**\n"
        output += "\n⚠️ **WARNING:** Deletions may cause data loss or service disruptions.\n\n"
    
    if changes["replace"]:
        output += f"⚠️ **REPLACEMENT DETECTED:**\n"
        for resource in changes["replace"]:
            output += f"- `{resource}` will be **RECREATED** (deleted then created)\n"
        output += "\n⚠️ **WARNING:** Replacements cause temporary downtime.\n\n"
    
    if changes["create"] and not changes["delete"] and not changes["replace"]:
        output += "✅ **SAFE CHANGES:** Only creating new resources, no deletions or modifications.\n\n"
    
    output += f"---\n💡 **Next Steps:** Review the changes above. If acceptable, apply the plan.\n"
    
    return output

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python reasoner.py plan.json")
        sys.exit(1)
    
    plan_file = sys.argv[1]
    result = analyze_plan(plan_file)
    print(result)
