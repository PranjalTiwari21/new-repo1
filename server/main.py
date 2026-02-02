#!/usr/bin/env python3
"""
MCP Server Router - Azure Intelligence Platform
Aggregates all domain modules and exposes them via a single MCP endpoint.

Modules:
- ADF Quality & Lineage (adf_module)
- Secret Governance (keyvault_module)
- Terraform & Drift (terraform_module)
- Log Intelligence (logs_module)
"""
import sys
from mcp.server.fastmcp import FastMCP

# Import all modules
from .adf_module import register_adf_tools
from .keyvault_module import register_kv_tools
from .terraform_module import register_terraform_tools
from .logs_module import register_log_tools
from .common import log

# Initialize MCP server
mcp = FastMCP("Azure Intelligence Platform")

# Register tools from each module
log("🔧 Registering ADF tools...")
register_adf_tools(mcp)

log("🔐 Registering Key Vault tools...")
register_kv_tools(mcp)

log("🏗️ Registering Terraform tools...")
register_terraform_tools(mcp)

log("📝 Registering Log Intelligence tools...")
register_log_tools(mcp)

if __name__ == "__main__":
    log("🚀 MCP Server Router starting...")
    log("📡 Listening on stdio...")
    mcp.run(transport="stdio")
