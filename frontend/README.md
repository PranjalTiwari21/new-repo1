# Azure MCP Intelligence Platform - Frontend

## 🎯 Overview
Modern web interface for Azure infrastructure intelligence powered by Azure OpenAI GPT-4o-mini and MCP server.

## ✨ Features
- 💬 **AI Chat Interface** - Natural language queries about Azure infrastructure
- 📊 **Dashboard** - Real-time pipeline status and metrics
- 🎨 **Glassmorphism Design** - Modern, premium UI with Azure branding
- ⚡ **Fast & Lightweight** - Vanilla JavaScript, no frameworks

## 🚀 Quick Start

### 1. Start the Backend Server
```bash
cd /home/lenovo/my-demo-project
source venv/bin/activate
python backend/server.py
```

Backend will run on **http://localhost:8001**

### 2. Start the Frontend
Open a new terminal:
```bash
cd /home/lenovo/my-demo-project/frontend
python -m http.server 8000
```

Frontend will run on **http://localhost:8000**

### 3. Open in Browser
Navigate to **http://localhost:8000**

## 📁 Project Structure
```
frontend/
├── index.html              # Main app page
├── css/
│   ├── design-system.css   # Core styles & design tokens
│   ├── chat.css            # Chat interface styles
│   └── dashboard.css       # Dashboard styles
└── js/
    ├── api.js              # Backend API client
    ├── chat.js             # Chat functionality
    └── app.js              # Main application logic

backend/
└── server.py               # FastAPI backend server
```

## 🎨 Design Features
- **Glassmorphism Effects** - Blur and transparency
- **Azure Blue Palette** - Professional branding
- **Smooth Animations** - 250ms transitions
- **Responsive Design** - Works on all screen sizes

## 🔧 API Endpoints

### POST /api/chat
Send a message to Azure OpenAI
```json
{
  "message": "List all pipelines",
  "conversation_id": "optional-uuid"
}
```

### GET /api/pipelines
Get all Azure Data Factory pipelines

### GET /api/health
Check backend server health

## 💡 Usage Examples

### Ask Questions
- "List all pipelines"
- "Show failed pipeline runs"
- "What are the dependencies for pipeline1?"

### Quick Actions
Click any quick action chip to run pre-defined queries

### View Dashboard
Click the **📊 Dashboard** tab to see real-time infrastructure overview

## 🔗 Integration
- **Azure OpenAI**: GPT-4o-mini for intelligence
- **MCP Server**: 14 tools for Azure infrastructure
- **FastAPI**: High-performance backend
- **Azure Data Factory**: Real-time pipeline data

## ✅ What's Included
- ✅ Chat interface with Azure OpenAI
- ✅ Dashboard with pipeline visualization
- ✅ Tool execution visibility
- ✅ Real-time data from Azure
- ✅ Modern glassmorphism UI
- ✅ Responsive design

**Built with ❤️ for Azure infrastructure intelligence**
