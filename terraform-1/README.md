# Azure Data Factory Terraform Configuration

This Terraform configuration creates a complete Azure Data Factory (ADF) environment with supporting infrastructure.

## Resources Created

- **Resource Group**: Container for all ADF-related resources
- **Storage Account**: General-Purpose v2 storage with blob containers
  - `adf-data`: Container for data files
  - `adf-staging`: Container for staging data
- **Azure Data Factory**: Data Factory v2 instance with managed identity
- **Linked Service**: Azure Blob Storage connection using managed identity
- **RBAC Role Assignment**: Grants ADF managed identity access to storage

## Prerequisites

1. **Azure CLI**: Install and authenticate
   ```bash
   az login
   az account show  # Verify correct subscription
   ```

2. **Terraform**: Install Terraform >= 1.0
   ```bash
   terraform version
   ```

3. **Azure Subscription**: Ensure you have appropriate permissions to create resources

## Quick Start

### 1. Initialize Terraform
```bash
cd terraform
terraform init
```

### 2. Review Configuration
Edit `terraform.tfvars` to customize:
- Project name
- Environment (dev/staging/prod)
- Azure region
- Resource tags

### 3. Validate Configuration
```bash
terraform validate
terraform fmt
```

### 4. Preview Changes
```bash
terraform plan
```

### 5. Deploy Infrastructure
```bash
terraform apply
```
Type `yes` when prompted to confirm deployment.

### 6. View Outputs
```bash
terraform output
terraform output -json > outputs.json
```

## Configuration Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `project_name` | Project name for resource naming | `adf-demo` |
| `environment` | Environment (dev/staging/prod) | `dev` |
| `location` | Azure region | `eastus` |
| `storage_account_tier` | Storage performance tier | `Standard` |
| `storage_account_replication` | Storage replication type | `LRS` |
| `adf_public_network_enabled` | Enable public network access | `true` |

## Outputs

After deployment, the following outputs are available:

- `resource_group_name`: Name of the resource group
- `storage_account_name`: Name of the storage account
- `data_factory_name`: Name of the Data Factory
- `data_factory_principal_id`: Managed identity principal ID
- `deployment_summary`: Overview of all deployed resources

## Common Operations

### Access Data Factory
```bash
# Get Data Factory name
terraform output data_factory_name

# Open in Azure Portal
az datafactory show --resource-group <rg-name> --factory-name <adf-name>
```

### Update Configuration
1. Modify `terraform.tfvars` or `variables.tf`
2. Run `terraform plan` to preview changes
3. Run `terraform apply` to apply changes

### Destroy Infrastructure
```bash
terraform destroy
```
⚠️ **Warning**: This will delete all resources. Ensure you have backups if needed.

## Troubleshooting

### Authentication Issues
```bash
# Re-authenticate with Azure
az login
az account set --subscription <subscription-id>
```

### State File Issues
```bash
# If state is corrupted
terraform state list
terraform state pull
```

### Resource Already Exists
If resources already exist:
```bash
# Import existing resource
terraform import azurerm_resource_group.adf_rg /subscriptions/<sub-id>/resourceGroups/<rg-name>
```

## Next Steps

1. **Configure Git Integration**: Enable GitHub/Azure DevOps integration in ADF
2. **Create Pipelines**: Build data pipelines in the ADF UI or via Terraform
3. **Add Linked Services**: Connect to additional data sources
4. **Set Up Monitoring**: Configure alerts and monitoring
5. **Implement CI/CD**: Set up automated deployment pipeline

## Security Considerations

- Managed Identity is used for authentication (no connection strings in code)
- HTTPS-only traffic is enforced
- TLS 1.2 minimum version
- Private blob containers
- RBAC for granular access control

## Cost Optimization

- Storage uses LRS replication (lowest cost)
- Standard tier storage
- Monitor ADF execution costs in Azure Cost Management

## Support

For issues or questions:
- Review Terraform documentation: https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs
- Check Azure Data Factory documentation: https://docs.microsoft.com/azure/data-factory/
