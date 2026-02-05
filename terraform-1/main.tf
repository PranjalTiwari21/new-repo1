# Use existing Resource Group
data "azurerm_resource_group" "adf_rg" {
  name = "rg_techdemo_2026"
}

resource "azurerm_storage_account" "adf_storage" {
  name                     = "adfdemosa2026"
  resource_group_name      = data.azurerm_resource_group.adf_rg.name
  location                 = data.azurerm_resource_group.adf_rg.location
  account_tier             = var.storage_account_tier
  account_replication_type = var.storage_account_replication
  account_kind             = "StorageV2"

  # Security settings
  min_tls_version                 = "TLS1_2"
  https_traffic_only_enabled      = true
  allow_nested_items_to_be_public = false

  tags = var.resource_tags
}

# Blob Container for ADF data
resource "azurerm_storage_container" "adf_data_container" {
  name                  = "adf-data"
  storage_account_name  = azurerm_storage_account.adf_storage.name
  container_access_type = "private"
}

# Blob Container for ADF staging
resource "azurerm_storage_container" "adf_staging_container" {
  name                  = "adf-staging"
  storage_account_name  = azurerm_storage_account.adf_storage.name
  container_access_type = "private"
}

# Azure Data Factory
resource "azurerm_data_factory" "adf" {
  name                = "${var.project_name}-${var.environment}-adf"
  location            = data.azurerm_resource_group.adf_rg.location
  resource_group_name = data.azurerm_resource_group.adf_rg.name

  # Enable managed identity
  identity {
    type = "SystemAssigned"
  }

  # Public network access
  public_network_enabled = var.adf_public_network_enabled

  tags = var.resource_tags
}

# Note: The following resources require elevated permissions:
# - Role Assignment: Requires Microsoft.Authorization/roleAssignments/write permission
# - Linked Service: Depends on role assignment
# These can be configured manually in the Azure Portal or by an administrator

# # Grant ADF access to Storage Account (using RBAC)
# resource "azurerm_role_assignment" "adf_storage_blob_contributor" {
#   scope                = azurerm_storage_account.adf_storage.id
#   role_definition_name = "Storage Blob Data Contributor"
#   principal_id         = azurerm_data_factory.adf.identity[0].principal_id
# }

# # Linked Service - Azure Blob Storage
# resource "azurerm_data_factory_linked_service_azure_blob_storage" "blob_storage_ls" {
#   name            = "AzureBlobStorage"
#   data_factory_id = azurerm_data_factory.adf.id
#
#   # Use managed identity for authentication
#   use_managed_identity = true
#   service_endpoint     = azurerm_storage_account.adf_storage.primary_blob_endpoint
#
#   depends_on = [azurerm_role_assignment.adf_storage_blob_contributor]
# }
