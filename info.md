# Azure MCP Intelligence Platform - Complete Documentation

## Table of Contents
1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [Components](#components)
4. [Workflow](#workflow)
5. [Code Flow](#code-flow)
6. [Setup & Deployment](#setup--deployment)

---

## Project Overview

**Azure MCP Intelligence Platform** is a full-stack web application that provides an AI-powered chat interface for managing and monitoring Azure infrastructure. It uses the **Model Context Protocol (MCP)** to enable Azure OpenAI GPT-4o-mini to interact with Azure Data Factory, Key Vault, and Terraform configurations in real-time.

### Key Features
- 💬 **AI Chat Interface** - Ask natural language questions about Azure infrastructure
- 📊 **Dashboard** - Visual overview of pipeline statuses and last run times
- 🔧 **MCP Tools** - Real-time access to Azure resources via custom tools
- 🔐 **Secure** - Uses Azure DefaultAzureCredential for authentication
- 🏗️ **Infrastructure as Code** - Terraform configuration included

---

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         Frontend                             │
│                  (Vite + Vanilla JS)                        │
│                   localhost:3000                            │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP REST API
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                      Backend API                             │
│                   (FastAPI Server)                          │
│                    localhost:8001                           │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  • Receives frontend requests                         │  │
│  │  • Calls Azure OpenAI for chat completion            │  │
│  │  • Manages MCP session via stdio                     │  │
│  │  • Returns enriched responses                        │  │
│  └──────────────────────────────────────────────────────┘  │
└──────────────────────┬─────────┬────────────────────────────┘
                       │         │
        ┌──────────────┘         └──────────────┐
        ▼                                        ▼
┌────────────────────┐                 ┌─────────────────────┐
│   Azure OpenAI     │                 │    MCP Server       │
│   GPT-4o-mini      │                 │  (stdio protocol)   │
│                    │                 │                     │
│  • Chat completion │                 │  Tool Modules:      │
│  • Tool calling    │                 │  • ADF Module       │
│                    │                 │  • KeyVault Module  │
└────────────────────┘                 │  • Terraform Module │
                                       │  • Logs Module      │
                                       └──────────┬──────────┘
                                                  │
                        ┌────────────────────────┼────────────────────────┐
                        ▼                        ▼                        ▼
                 ┌──────────────┐       ┌───────────────┐      ┌─────────────────┐
                 │    Azure     │       │     Azure     │      │   Terraform     │
                 │ Data Factory │       │   Key Vault   │      │  State Files    │
                 └──────────────┘       └───────────────┘      └─────────────────┘
```

### Component Layers

1. **Presentation Layer** - Frontend UI (Vite + Vanilla JS)
2. **API Layer** - FastAPI backend server
3. **Intelligence Layer** - Azure OpenAI GPT-4o-mini
4. **Integration Layer** - MCP Server with custom tools
5. **Infrastructure Layer** - Azure resources (ADF, Key Vault, Terraform)

---

## Components

### 1. Frontend (`/frontend`)

**Technology**: Vite, Vanilla JavaScript, CSS

**Structure**:
```
frontend/
├── index.html          # Main HTML entry point
├── js/
│   ├── api.js         # API client for backend communication
│   ├── chat.js        # Chat UI and message handling
│   └── app.js         # App initialization, navigation, dashboard
├── css/
│   ├── design-system.css  # Design tokens and variables
│   ├── chat.css           # Chat interface styles
│   └── dashboard.css      # Dashboard styles
└── src/              # React components (alternative implementation)
```

**Key Files**:

**[api.js](file:///home/lenovo/my-demo-project/frontend/js/api.js)** - Backend API Client
```javascript
const API_BASE_URL = 'http://localhost:8001/api';

const api = {
    sendMessage(message, conversationId),  // POST /api/chat
    getPipelines(),                        // GET /api/pipelines
    healthCheck()                          // GET /api/health
};
```

**[chat.js](file:///home/lenovo/my-demo-project/frontend/js/chat.js)** - Chat Manager
- Handles user input
- Displays messages (user, assistant, errors)
- Shows typing indicators
- Formats markdown responses

**[app.js](file:///home/lenovo/my-demo-project/frontend/js/app.js)** - Application Manager
- View navigation (Chat ↔ Dashboard)
- Dashboard rendering with pipeline data
- Backend health monitoring

---

### 2. Backend API (`/backend`)

**Technology**: FastAPI, Python 3.12

**File**: [server.py](file:///home/lenovo/my-demo-project/backend/server.py)

**Configuration**:
```python
AZURE_OPENAI_KEY = "..."
AZURE_OPENAI_API_VERSION = "2025-01-01-preview"
DEPLOYMENT_NAME = "gpt-4o-mini"
```

**Endpoints**:

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| POST | `/api/chat` | Send chat message |
| GET | `/api/pipelines` | Get all pipelines with run data |

**Key Classes**:

**MCPSessionManager**
- Manages MCP server lifecycle
- Creates stdio sessions for tool execution
- Handles session cleanup

**Request/Response Models** (Pydantic):
- `ChatRequest` - User message + conversation ID
- `ChatResponse` - AI response + tool calls + token usage
- `ToolCall` - Tool name + result data

---

### 3. MCP Server (`/server`)

**Technology**: FastMCP (Model Context Protocol)

**Structure**:
```
server/
├── main.py              # MCP server entry point
├── common.py            # Shared config and credentials
├── adf_module.py        # Azure Data Factory tools
├── keyvault_module.py   # Azure Key Vault tools
├── terraform_module.py  # Terraform tools
├── logs_module.py       # Log intelligence tools
└── reasoner.py          # AI reasoning utilities
```

**[common.py](file:///home/lenovo/my-demo-project/server/common.py)** - Shared Configuration
```python
SUBSCRIPTION_ID = "b39e360d-3b40-4285-bc7d-11ef4344990d"
RESOURCE_GROUP = "rg_techdemo_2026"
FACTORY_NAME = "adf-demo-dev-adf"
KEY_VAULT_NAME = "kv-demo-user123"

credential = DefaultAzureCredential()
```

**[adf_module.py](file:///home/lenovo/my-demo-project/server/adf_module.py)** - Data Factory Tools

| Tool | Description |
|------|-------------|
| `get_pipeline_runs(pipeline_name, days)` | Fetch last 5 runs with status/errors |
| `list_all_pipelines()` | List all pipelines in ADF |
| `get_pipeline_dependencies(pipeline_name)` | Find upstream dependencies |
| `compare_pipeline_configs(pipeline_a, pipeline_b)` | Compare pipeline structures |

**[keyvault_module.py](file:///home/lenovo/my-demo-project/server/keyvault_module.py)** - Key Vault Tools

| Tool | Description |
|------|-------------|
| `list_all_secrets()` | List all secrets in Key Vault |
| `get_secret_metadata(secret_name)` | Get secret expiry and update dates |

**[terraform_module.py](file:///home/lenovo/my-demo-project/server/terraform_module.py)** - Terraform Tools

| Tool | Description |
|------|-------------|
| `get_terraform_state()` | Read terraform.tfstate |
| `check_drift(resource_type)` | Detect drift in infrastructure |

---

### 4. Terraform Infrastructure (`/terraform`)

**Files**:
- `main.tf` - Resource definitions (Data Factory, Key Vault, Storage)
- `providers.tf` - Azure provider configuration
- `outputs.tf` - Output values
- `.terraform/` - Provider binaries and state

**Resources Created**:
- Azure Data Factory
- Storage Account
- Key Vault (optional)

---

## Workflow

### User Query Workflow

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant B as Backend
    participant AI as Azure OpenAI
    participant M as MCP Server
    participant A as Azure

    U->>F: Types "List all pipelines"
    F->>B: POST /api/chat {message: "..."}
    
    B->>M: Initialize MCP session (stdio)
    M-->>B: Session + available tools
    
    B->>AI: Chat completion request<br/>(with MCP tools)
    AI-->>B: Response: Call tool "list_all_pipelines"
    
    B->>M: call_tool("list_all_pipelines", {})
    M->>A: Query Azure Data Factory
    A-->>M: Pipeline list
    M-->>B: JSON result
    
    B->>AI: Send tool result
    AI-->>B: Final natural language response
    
    B-->>F: {response, tool_calls, tokens_used}
    F->>U: Display formatted response
```

### Dashboard Data Fetch Workflow

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant B as Backend
    participant M as MCP Server
    participant A as Azure ADF

    U->>F: Opens Dashboard
    F->>B: GET /api/pipelines
    
    B->>M: call_tool("list_all_pipelines")
    M->>A: Get pipeline names
    A-->>M: [pipeline1, pipeline2, ...]
    M-->>B: Pipeline names
    
    loop For each pipeline
        B->>M: call_tool("get_pipeline_runs", {name, days:30})
        M->>A: Query run history
        A-->>M: Run data
        M-->>B: {status, run_start, ...}
    end
    
    B-->>F: {pipelines: [{name, status, last_run}, ...]}
    F->>U: Render pipeline cards
```

---

## Code Flow

### 1. Application Startup

**Frontend**:
```
1. Load index.html
2. Load CSS stylesheets
3. Load JS modules (api.js, chat.js, app.js)
4. Initialize App class
   ├── Set up view navigation
   ├── Check backend health
   └── Load dashboard data
5. Initialize ChatManager
   ├── Set up event listeners
   └── Display welcome message
```

**Backend**:
```
1. Import dependencies (FastAPI, OpenAI, MCP)
2. Configure Azure OpenAI client
3. Create FastAPI app with CORS
4. Define request/response models
5. Create MCPSessionManager
6. Register route handlers
7. Start Uvicorn server on port 8001
```

**MCP Server**:
```
1. Import FastMCP and Azure SDKs
2. Load common configuration
3. Create MCP instance
4. Register tools from each module:
   ├── ADF tools (4 tools)
   ├── Key Vault tools (2 tools)
   ├── Terraform tools (2 tools)
   └── Logs tools
5. Listen on stdio for tool calls
```

---

### 2. Chat Message Flow

**Step-by-Step Execution**:

```
User Input: "Show me failed pipeline runs"
    ↓
Frontend (chat.js):
    1. User types message and presses send
    2. ChatManager.handleSend() called
    3. Display user message bubble
    4. Show typing indicator
    5. Call api.sendMessage()
    ↓
Frontend (api.js):
    6. POST request to http://localhost:8001/api/chat
    7. Body: {message: "Show me failed pipeline runs", conversation_id: "..."}
    ↓
Backend (server.py):
    8. chat() endpoint receives request
    9. call_with_session() creates MCP session
   10. Convert MCP tools to OpenAI format
   11. Build messages array with system prompt
   12. Call Azure OpenAI chat.completions.create()
    ↓
Azure OpenAI:
   13. GPT-4o-mini processes request
   14. Decides to use tool "get_pipeline_runs"
   15. Returns tool_call with function name and args
    ↓
Backend (server.py):
   16. Detects tool_calls in response
   17. For each tool_call:
       ├── Extract function name and arguments
       ├── Call session.call_tool(name, args)
       └── Collect result
    ↓
MCP Server (adf_module.py):
   18. get_pipeline_runs() executes
   19. Create DataFactoryManagementClient
   20. Query pipeline_runs with filters
   21. Process run history
   22. Return JSON with run data
    ↓
Backend (server.py):
   23. Add tool results to messages
   24. Make second OpenAI call for synthesis
   25. Get final natural language response
   26. Build ChatResponse with:
       ├── response: "Here are the failed..."
       ├── tool_calls: [{tool: "get_pipeline_runs", ...}]
       └── tokens_used: 1234
    ↓
Frontend (chat.js):
   27. Receive response
   28. Remove typing indicator
   29. addAssistantMessage() with formatted text
   30. Display tool indicator badge
   31. Enable input field
```

---

### 3. Pipeline Dashboard Flow

```
User Action: Clicks "Dashboard" tab
    ↓
Frontend (app.js):
    1. switchView('dashboard') called
    2. Update active nav button
    3. Show dashboard section
    4. Call loadDashboard()
    5. api.getPipelines()
    ↓
Backend (server.py):
    6. get_pipelines() endpoint
    7. Create MCP session
    8. Call list_all_pipelines tool → Get pipeline names
    9. For EACH pipeline:
       ├── Call get_pipeline_runs(pipeline, days=30)
       ├── Extract latest run info
       └── Build pipeline object {name, status, last_run}
   10. Return {pipelines: [...]}
    ↓
Frontend (app.js):
   11. renderPipelines(data)
   12. For each pipeline:
       ├── Create pipeline card HTML
       ├── Set status badge class (success/failed/unknown)
       ├── Format last_run as local date/time
       └── Insert into DOM
   13. Display pipeline grid
```

---

## Setup & Deployment

### Prerequisites
- Python 3.12+
- Node.js 18+
- Azure subscription
- Azure CLI (authenticated)

### Installation

**1. Clone Repository**
```bash
cd /home/lenovo/my-demo-project
```

**2. Backend Setup**
```bash
python3 -m venv venv
source venv/bin/activate
pip install fastapi uvicorn openai mcp azure-identity azure-mgmt-datafactory azure-keyvault-secrets
```

**3. Frontend Setup**
```bash
cd frontend
npm install
```

**4. Configuration**

Update `/server/common.py` with your Azure details:
```python
SUBSCRIPTION_ID = "your-subscription-id"
RESOURCE_GROUP = "your-resource-group"
FACTORY_NAME = "your-adf-name"
KEY_VAULT_NAME = "your-keyvault-name"
```

Update `/backend/server.py` with Azure OpenAI credentials:
```python
AZURE_OPENAI_KEY = "your-api-key"
AZURE_OPENAI_API_VERSION = "2025-01-01-preview"
DEPLOYMENT_NAME = "gpt-4o-mini"
```

### Running the Application

**Terminal 1 - Backend**:
```bash
cd /home/lenovo/my-demo-project
source venv/bin/activate
python backend/server.py
```
→ Runs on http://localhost:8001

**Terminal 2 - Frontend**:
```bash
cd /home/lenovo/my-demo-project/frontend
npm run dev
```
→ Runs on http://localhost:3000

**Access**:
- Frontend: http://localhost:3000
- API Docs: http://localhost:8001/docs

---

## Authentication Flow

```
Application Start
    ↓
Load DefaultAzureCredential
    ↓
Try authentication methods in order:
    1. Environment variables (AZURE_TENANT_ID, AZURE_CLIENT_ID, AZURE_CLIENT_SECRET)
    2. Managed Identity (if running in Azure)
    3. Azure CLI credentials (az login)
    4. Visual Studio Code credentials
    5. Azure PowerShell credentials
    ↓
Use credential for Azure SDK clients:
    ├── DataFactoryManagementClient
    ├── SecretClient
    └── Other Azure services
```

---

## Error Handling

### Backend
- MCP session failures → Return 500 with error details
- Azure API errors → Catch and return JSON error response
- Tool execution errors → Log and continue with graceful degradation

### Frontend
- Backend offline → Show warning notification
- API errors → Display error message in chat
- No pipelines found → Show "No pipelines found" message

---

## Key Design Decisions

1. **MCP over stdio** - Enables secure, local communication without network exposure
2. **FastAPI backend** - Provides async support, auto docs, and type safety
3. **Vanilla JS frontend** - Lightweight, no build complexity, fast development
4. **Azure OpenAI** - Enterprise-grade AI with tool calling support
5. **DefaultAzureCredential** - Flexible auth that works locally and in Azure

---

## Future Enhancements

- [ ] Add authentication/authorization
- [ ] Implement conversation history persistence
- [ ] Add more MCP tools (monitoring, cost analysis)
- [ ] Real-time updates via WebSockets
- [ ] Export chat history
- [ ] Pipeline trigger functionality from UI
- [ ] Advanced filtering and search in dashboard

---

**Last Updated**: 2026-02-04
**Version**: 1.0.0
