# 🚀 InfraGenius - Memory-Aware Infrastructure Agent

**An AI DevOps agent that remembers deployments, learns from errors, and manages infrastructure over time.**

> "Tell your AI once. It handles the rest — forever."

## 🎯 Overview

InfraGenius is a **stateful infrastructure automation agent** built on OpenAgents that combines:

- **OpenAgents** - Multi-agent orchestration framework
- **MemU** - Long-term memory for persistent knowledge
- **E2B** - Cloud sandbox infrastructure for safe deployments

Unlike traditional DevOps tools that deploy once and forget, InfraGenius **remembers** past deployments, configurations, and errors — enabling intelligent decision-making over time.

## 🏆 OpenAgents PR Hackathon 2026

This project demonstrates a **centralized Agent Network** for real-world DevOps automation.

| Criteria | Implementation |
|----------|----------------|
| **Functionality (30pts)** | Stable network, working discovery/communication, clear demo |
| **Practical Value (25pts)** | Real DevOps automation, solves infrastructure persistence |
| **Technical Quality (25pts)** | Clean code, comprehensive docs, modular architecture |
| **Innovation (20pts)** | Memory-aware deployments, learns from errors |

## ✨ Key Features

### 1. Memory-Aware Deployments
```
User: "Deploy my API"
Agent: [Recalls previous deployment] → Updates existing service instead of creating new
Agent: [Stores deployment record] → Remembers for next time
```

### 2. Learning from Errors
```
User: "Deploy failed last time"
Agent: [Recalls error] → "Last time NODE_ENV wasn't set. I'll fix that."
Agent: [Applies fix] → Successful deployment
Agent: [Stores learning] → Won't make same mistake again
```

### 3. Infrastructure Knowledge Graph
- Tracks: repos → services → environments → dependencies
- Answers: "Which services depend on auth?" "What breaks if I update the database?"

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    OpenAgents Studio                         │
│                   (Chat UI @ :8700)                          │
│                                                              │
│  User: "Deploy my-app and remember it"                      │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                  InfraGenius Agent                           │
│              (CollaboratorAgent)                             │
│                                                              │
│  1. Recall past deployments (MemU)                          │
│  2. Plan deployment steps                                    │
│  3. Execute infrastructure tools                             │
│  4. Store results in memory                                  │
└─────────────────────┬───────────────────────────────────────┘
                      │
          ┌──────────┼──────────┐
          ▼          ▼          ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│    MemU     │ │     LLM     │ │     E2B     │
│   Memory    │ │   (Groq)    │ │  Sandboxes  │
│             │ │             │ │             │
│ • Store     │ │ • Reasoning │ │ • Provision │
│ • Recall    │ │ • Planning  │ │ • Deploy    │
│ • Learn     │ │ • Response  │ │ • Verify    │
└─────────────┘ └─────────────┘ └─────────────┘
```

### Network Configuration

| Component | Type | Details |
|-----------|------|---------|
| **Network** | Centralized | HTTP (8700) + gRPC (8600) |
| **Transport** | gRPC | Compression: gzip, Max message: 100MB |
| **Mods** | Messaging | Thread-based communication |
| **Agent** | CollaboratorAgent | Tool-calling with memory |

## 📦 Available Tools

### Infrastructure Tools (E2B)

| Tool | Description |
|------|-------------|
| `provision_sandbox` | Create a new cloud sandbox |
| `list_sandboxes` | Show all active sandboxes |
| `run_command` | Execute shell command in sandbox |
| `deploy_app` | Full deploy: clone → install → build → serve |
| `verify_url` | Check if URL returns HTTP 200 |
| `check_latency` | Measure response time |

### Memory Tools (MemU)

| Tool | Description |
|------|-------------|
| `remember` | Store deployment info, configs, or learnings |
| `recall` | Search memories by semantic similarity |
| `list_memories` | List stored memory items |
| `remember_deployment` | Store structured deployment record |
| `find_deployments` | Search past deployments |

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- OpenAgents v0.8.5+
- E2B API key
- Groq API key (or Nebius)

### Installation

```bash
# Clone the repository
git clone https://github.com/openagents-org/hackathons.git
cd hackathons/networks/infra-genius

# Install dependencies
pip install openagents==0.8.5 e2b-code-interpreter requests memu-py>=1.1.0
```

### Configuration

1. Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

2. Add your API keys:
```env
# E2B for cloud sandboxes
E2B_API_KEY=your-e2b-key

# Groq for LLM (agent reasoning)
GROQ_API_KEY=your-groq-key
CUSTOM_API_KEY=your-groq-key

# Nebius for MemU (memory + embeddings)
NEBIUS_API_KEY=your-nebius-key
MEMU_BASE_URL=https://api.tokenfactory.nebius.com/v1/
MEMU_CHAT_MODEL=Qwen/Qwen3-30B-A3B-Instruct-2507
MEMU_EMBED_MODEL=BAAI/bge-multilingual-gemma2
```

### Launch the Network

**Terminal 1 - Start Network:**
```bash
openagents network start .
```

**Terminal 2 - Start Agent:**
```bash
# Windows PowerShell
.\start_agent.ps1

# Or manually
openagents agent start ./agents/deployer.yaml
```

**Open Studio:** http://localhost:8700/studio

## 💡 Example Workflows

### Basic Deployment
```
User: "Provision a sandbox called my-app"
Agent: ✅ Created sandbox my-app

User: "Deploy https://github.com/user/repo to my-app"
Agent: ✅ Deployed successfully
       URL: https://8000-xyz.e2b.app
       [Stored in memory]
```

### Memory-Aware Redeploy
```
User: "Redeploy my backend"
Agent: [Recalls from memory] Found previous deployment:
       - Repo: github.com/user/api
       - Platform: e2b
       - Last URL: https://8000-abc.e2b.app
       
       Redeploying...
       ✅ Updated deployment
       New URL: https://8000-def.e2b.app
```

### Learning from Errors
```
User: "Deploy my Node app"
Agent: [Recalls error] Last deployment failed because NODE_ENV wasn't set.
       Applying fix: export NODE_ENV=production
       ✅ Deployment successful
       [Stored learning: "Always set NODE_ENV for Node.js apps"]
```

### Infrastructure Query
```
User: "What services have I deployed?"
Agent: [Queries memory]
       📚 Stored Deployments (3):
       • api-prod (e2b) - https://8000-abc.e2b.app - healthy
       • frontend (e2b) - https://3000-xyz.e2b.app - healthy  
       • auth-service (e2b) - https://8080-def.e2b.app - deployed
```

## 📁 Project Structure

```
infra-genius/
├── agents/
│   └── deployer.yaml       # Agent config with memory tools
├── tools/
│   ├── infra.py            # E2B deployment tools
│   └── memory.py           # MemU memory tools
├── network.yaml            # OpenAgents network config
├── .env.example            # Environment template
├── start_agent.ps1         # Windows startup script
└── README.md               # This file
```

## 🔧 Technical Highlights

### Memory Integration

InfraGenius uses MemU for persistent memory with:
- **Semantic search** - Find memories by meaning, not just keywords
- **Agent scoping** - Memories isolated per agent
- **Custom LLM** - Uses Nebius (Qwen + BGE embeddings)

```python
# Memory tools automatically store deployment context
remember_deployment(
    repo="github.com/user/api",
    platform="e2b",
    service_name="api-prod",
    url="https://8000-abc.e2b.app",
    status="deployed"
)

# Later, agent can recall
recall("api deployment")  # Returns relevant memories
```

### LLM Configuration

| Provider | Use Case | Model |
|----------|----------|-------|
| Groq | Agent reasoning | llama-3.3-70b-versatile |
| Nebius | Memory (chat) | Qwen/Qwen3-30B-A3B-Instruct-2507 |
| Nebius | Memory (embeddings) | BAAI/bge-multilingual-gemma2 |

## 🎬 Demo Video

[Link to 3-minute demo video]

The demo shows:
1. Network deployment and agent startup
2. Memory-aware deployment workflow
3. Recall of past deployments
4. Learning from errors
5. Infrastructure queries

## 🛠️ Tech Stack

- **[OpenAgents](https://github.com/openagents-org/openagents)** - Multi-agent framework
- **[MemU](https://github.com/NevaMind-AI/memU)** - Long-term agent memory
- **[E2B](https://e2b.dev)** - Cloud sandbox infrastructure
- **[Groq](https://groq.com)** - Fast LLM inference
- **[Nebius](https://nebius.com)** - LLM + Embeddings for memory

## 🤝 Related Projects

This project is part of the **InfraMancer** ecosystem:

| Hackathon | Component | Status |
|-----------|-----------|--------|
| **OpenAgents** | InfraGenius Agent Network | ✅ This submission |
| **MemU** | 8 PRs (adapters, memory types) | ✅ Submitted |
| **Zeabur** | Production deployment | 🔄 Coming soon |

## 📄 License

MIT

---

**Built for the OpenAgents PR Hackathon 2026** 🚀

*An AI DevOps agent that remembers your infrastructure and manages it over time — not just deploys it once.*
