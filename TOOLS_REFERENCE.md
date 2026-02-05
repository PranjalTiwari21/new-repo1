# Quick Reference: Working Tools vs Tools Requiring Setup

## ✅ **Working Tools** (Ready to Use Now)

### Azure Data Factory Tools (4 tools)
These are **fully configured** and working with your Azure account:

1. **`list_all_pipelines`** ✅
   - **Try:** "List all pipelines" or "Show me all pipelines"
   - **Returns:** All 4 pipelines in adf-demo-dev-adf

2. **`get_pipeline_runs`** ✅
   - **Try:** "Show pipeline runs for pipeline1"
   - **Returns:** Execution history

3. **`get_pipeline_dependencies`** ✅
   - **Try:** "What depends on pipeline1?"
   - **Returns:** Upstream/downstream dependencies

4. **`compare_pipeline_configs`** ✅
   - **Try:** "Compare pipeline1 and pipeline2"
   - **Returns:** Configuration differences

### Terraform Tools (2 tools)
5. **`analyze_terraform_plan`** ✅
6. **`explain_terraform_change`** ✅

---

## ⚠️ **Tools Requiring Setup**

### Key Vault Tools (5 tools) - **NOT YET CONFIGURED**
These require a valid Azure Key Vault name:

- `list_all_secrets` ❌
- `validate_keyvault_secret` ❌
- `list_secret_usages` ❌
- `predict_rotation_impact` ❌

**Why it failed:** The KEY_VAULT_NAME is set to placeholder "kv-demo-user123"

**To fix:**
1. Find your Key Vault name:
   ```bash
   az keyvault list --query "[].name" -o table
   ```

2. Update `server/common.py` line 13:
   ```python
   KEY_VAULT_NAME = "your-actual-keyvault-name"
   ```

3. Restart the backend server

### Log Analytics Tools (3 tools) - **NOT YET CONFIGURED**
- `query_adf_activity_logs` ❌
- `summarize_error_patterns` ❌  
- `compare_success_vs_failure_logs` ❌

**Requires:** Log Analytics workspace setup

---

## 🎯 **Recommended Queries to Try Now**

Since ADF tools are working, try these:

### Pipeline Management
- "List all pipelines"
- "Show me pipeline2"
- "Get runs for sla_sales_data_ingestion_pipeline"

### Dependency Analysis
- "What are the dependencies for pipeline1?"
- "Show me upstream pipelines"

### Configuration Comparison
- "Compare pipeline1 and pipeline2 configurations"
- "What's different between these pipelines?"

---

## 🔧 **Error You Saw**

```
🔧 Used tools: list_all_secrets
Authentication error...
```

**This is expected!** The Key Vault tools need configuration before they work.

**Solution:** Stick to the working ADF tools for now, or configure your Key Vault name.

---

## 📊 **Tool Status Summary**

| Category | Working | Need Setup | Total |
|----------|---------|------------|-------|
| ADF | 4 | 0 | 4 |
| Key Vault | 0 | 5 | 5 |
| Terraform | 2 | 0 | 2 |
| Logs | 0 | 3 | 3 |
| **Total** | **6** | **8** | **14** |

**6 tools are ready to use right now!** 🎉
