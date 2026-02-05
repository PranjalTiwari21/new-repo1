terraform {
  required_version = ">= 1.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0"
    }
  }

  # Local backend - can be migrated to Azure Blob Storage later
  backend "local" {
    path = "terraform.tfstate"
  }
}

provider "azurerm" {
  features {
    resource_group {
      prevent_deletion_if_contains_resources = false
    }

    key_vault {
      purge_soft_delete_on_destroy    = true
      recover_soft_deleted_key_vaults = true
    }
  }

  # Skip automatic resource provider registration
  # This avoids permission errors when user doesn't have subscription-level permissions
  skip_provider_registration = true

  # Authentication will use Azure CLI credentials
  # Ensure you're logged in via: az login
}
