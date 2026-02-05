# Resource Group Outputs
output "resource_group_name" {
  description = "Name of the resource group"
  value       = data.azurerm_resource_group.adf_rg.name
}

output "resource_group_id" {
  description = "ID of the resource group"
  value       = data.azurerm_resource_group.adf_rg.id
}

# Storage Account Outputs
output "storage_account_name" {
  description = "Name of the storage account"
  value       = azurerm_storage_account.adf_storage.name
}

output "storage_account_id" {
  description = "ID of the storage account"
  value       = azurerm_storage_account.adf_storage.id
}

output "storage_primary_blob_endpoint" {
  description = "Primary blob endpoint of the storage account"
  value       = azurerm_storage_account.adf_storage.primary_blob_endpoint
}

output "storage_primary_connection_string" {
  description = "Primary connection string for the storage account"
  value       = azurerm_storage_account.adf_storage.primary_connection_string
  sensitive   = true
}

# Data Factory Outputs
output "data_factory_name" {
  description = "Name of the Data Factory"
  value       = azurerm_data_factory.adf.name
}

output "data_factory_id" {
  description = "ID of the Data Factory"
  value       = azurerm_data_factory.adf.id
}

output "data_factory_principal_id" {
  description = "Principal ID of Data Factory managed identity"
  value       = azurerm_data_factory.adf.identity[0].principal_id
}

output "data_factory_tenant_id" {
  description = "Tenant ID of Data Factory managed identity"
  value       = azurerm_data_factory.adf.identity[0].tenant_id
}

# Container Outputs
output "data_container_name" {
  description = "Name of the data container"
  value       = azurerm_storage_container.adf_data_container.name
}

output "staging_container_name" {
  description = "Name of the staging container"
  value       = azurerm_storage_container.adf_staging_container.name
}

# Summary Output
output "deployment_summary" {
  description = "Summary of deployed resources"
  value = {
    resource_group  = data.azurerm_resource_group.adf_rg.name
    location        = data.azurerm_resource_group.adf_rg.location
    storage_account = azurerm_storage_account.adf_storage.name
    data_factory    = azurerm_data_factory.adf.name
    environment     = var.environment
  }
}
