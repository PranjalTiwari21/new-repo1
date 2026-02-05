variable "project_name" {
  description = "Project name used for resource naming"
  type        = string
  default     = "adf-demo"
}

variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
  default     = "dev"

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "Environment must be dev, staging, or prod."
  }
}

variable "location" {
  description = "Azure region for resources"
  type        = string
  default     = "eastus"
}

variable "resource_tags" {
  description = "Tags to apply to all resources"
  type        = map(string)
  default = {
    ManagedBy   = "Terraform"
    Project     = "ADF-Demo"
    Environment = "Development"
  }
}

variable "storage_account_tier" {
  description = "Storage account performance tier"
  type        = string
  default     = "Standard"
}

variable "storage_account_replication" {
  description = "Storage account replication type"
  type        = string
  default     = "LRS"
}

variable "adf_git_integration_enabled" {
  description = "Enable Git integration for ADF"
  type        = bool
  default     = false
}

variable "adf_public_network_enabled" {
  description = "Enable public network access for ADF"
  type        = bool
  default     = true
}
