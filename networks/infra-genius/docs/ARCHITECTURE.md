# InfraGenius Architecture

## Overview

InfraGenius is a **memory-aware infrastructure automation agent** that combines OpenAgents orchestration with MemU long-term memory and E2B cloud sandboxes.

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         OpenAgents Network                               │
│                        (Centralized Mode)                                │
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────────┐ │
│  │                    OpenAgents Studio                                │ │
│  │                   http://localhost:8700                             │ │
│  │                                                                     │ │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                │ │
│  │  │   Chat UI   │  │  Agent List │  │   Channels  │                │ │
│  │  └─────────────┘  └─────────────┘  └─────────────┘                │ │
│  └────────────────────────────────────────────────────────────────────┘ │
│                              │                                           │
│                              ▼                                           │
│  ┌────────────────────────────────────────────────────────────────────┐ │
│  │                    InfraGenius Agent                                │ │
│  │                  (CollaboratorAgent)                                │ │
│  │                                                                     │ │
│  │  ┌─────────────────────────────────────────────────────────────┐  │ │
│  │  │                    Decision Engine                           │  │ │
│  │  │                                                              │  │ │
│  │  │  1. Receive user request                                     │  │ │
│  │  │  2. Query memory for context (MemU)                          │  │ │
│  │  │  3. Plan deployment steps                                    │  │ │
│  │  │  4. Execute infrastructure tools (E2B)                       │  │ │
│  │  │  5. Store results in memory                                  │  │ │
│  │  │  6. Respond to user                                          │  │ │
│  │  └─────────────────────────────────────────────────────────────┘  │ │
│  │                              │                                      │ │
│  │              ┌───────────────┼───────────────┐                     │ │
│  │              ▼               ▼               ▼                     │ │
│  │  ┌─────────────────┐ ┌─────────────┐ ┌─────────────────┐          │ │
│  │  │  Memory Tools   │ │  LLM Client │ │  Infra Tools    │          │ │
│  │  │    (MemU)       │ │   (Groq)    │ │    (E2B)        │          │ │
│  │  └────────┬────────┘ └──────┬──────┘ └────────┬────────┘          │ │
│  │           │                 │                 │                    │ │
│  └───────────┼─────────────────┼─────────────────┼────────────────────┘ │
│              │                 │                 │                      │
└──────────────┼─────────────────┼─────────────────┼──────────────────────┘
               │                 │                 │
               ▼                 ▼                 ▼
┌─────────────────────┐ ┌─────────────────┐ ┌─────────────────────┐
│       MemU          │ │      Groq       │ │        E2B          │
│   Memory Service    │ │   LLM API       │ │   Cloud Sandboxes   │
│                     │ │                 │ │                     │
│ • Nebius Backend    │ │ • llama-3.3-70b │ │ • Provision VMs     │
│ • Qwen Chat Model   │ │ • Fast inference│ │ • Run commands      │
│ • BGE Embeddings    │ │ • Tool calling  │ │ • Deploy apps       │
│ • SQLite Storage    │ │                 │ │ • Health checks     │
└─────────────────────┘ └─────────────────┘ └─────────────────────┘
```

## Network Configuration

### Transport Layer

| Transport | Port | Purpose |
|-----------|------|---------|
| HTTP | 8700 | Studio UI, REST API |
| gRPC | 8600 | Agent communication |

### gRPC Settings

```yaml
max_message_size: 104857600  # 100MB
compression: gzip
keepalive_time: 60000
keepalive_timeout: 30000
```

## Agent Architecture

### InfraGenius Deployer Agent

**Type:** `CollaboratorAgent`

**Capabilities:**
- Natural language understanding
- Tool calling (11 tools)
- Memory-aware decision making
- Multi-step orchestration

### Tool Categories

#### Infrastructure Tools (E2B)

| Tool | Function | Parameters |
|------|----------|------------|
| `provision_sandbox` | Create cloud VM | `name` |
| `list_sandboxes` | List active VMs | - |
| `run_command` | Execute shell | `sandbox_name`, `command` |
| `deploy_app` | Full deploy pipeline | `sandbox_name`, `repo_url` |
| `verify_url` | HTTP health check | `url` |
| `check_latency` | Measure response time | `url`, `samples` |

#### Memory Tools (MemU)

| Tool | Function | Parameters |
|------|----------|------------|
| `remember` | Store info | `content`, `category` |
| `recall` | Semantic search | `query`, `top_k` |
| `list_memories` | List items | `limit` |
| `remember_deployment` | Store deployment | `repo`, `platform`, `service_name`, `url` |
| `find_deployments` | Search deployments | `query` |

## Memory Architecture

### MemU Integration

```
┌─────────────────────────────────────────────────────────────┐
│                      MemU Service                            │
│                                                              │
│  ┌─────────────────┐  ┌─────────────────┐                   │
│  │   LLM Profile   │  │ Embedding Profile│                   │
│  │    (default)    │  │   (embedding)    │                   │
│  │                 │  │                  │                   │
│  │ Provider: Nebius│  │ Provider: Nebius │                   │
│  │ Model: Qwen3    │  │ Model: BGE       │                   │
│  │ Backend: httpx  │  │ Dim: 3584        │                   │
│  └────────┬────────┘  └────────┬─────────┘                   │
│           │                    │                             │
│           ▼                    ▼                             │
│  ┌─────────────────────────────────────────────────────────┐│
│  │                  Memory Operations                       ││
│  │                                                          ││
│  │  memorize() ──► Extract facts ──► Generate embeddings   ││
│  │                      │                    │              ││
│  │                      ▼                    ▼              ││
│  │              ┌─────────────┐      ┌─────────────┐       ││
│  │              │ Memory Items│      │Vector Index │       ││
│  │              │  (SQLite)   │      │ (In-memory) │       ││
│  │              └─────────────┘      └─────────────┘       ││
│  │                      │                    │              ││
│  │                      ▼                    ▼              ││
│  │  retrieve() ◄── Rank results ◄── Semantic search        ││
│  └─────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
```

### Memory Schema

```json
{
  "id": "abc123",
  "memory_type": "deployment",
  "summary": "Deployed API to e2b sandbox",
  "content": "[DEPLOYMENT]\nRepository: github.com/user/api\nPlatform: e2b\n...",
  "embedding": [0.123, -0.456, ...],
  "created_at": "2026-01-16T12:00:00Z",
  "agent_id": "infra-genius"
}
```

## Workflow Examples

### Memory-Aware Deployment

```
User: "Deploy my API"
         │
         ▼
┌─────────────────────────────────────┐
│ 1. Query Memory                      │
│    recall("API deployment")          │
│         │                            │
│         ▼                            │
│    Found: Previous deployment at     │
│    sandbox-1, repo: github.com/api   │
└─────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│ 2. Decision: Update vs Create        │
│    - Same repo? → Update existing    │
│    - New repo? → Create new sandbox  │
└─────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│ 3. Execute Deployment                │
│    deploy_app(sandbox-1, repo_url)   │
└─────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│ 4. Store Result                      │
│    remember_deployment(...)          │
└─────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│ 5. Respond to User                   │
│    "Updated deployment at URL..."    │
└─────────────────────────────────────┘
```

### Learning from Errors

```
Deployment fails: "NODE_ENV not set"
         │
         ▼
┌─────────────────────────────────────┐
│ 1. Store Error                       │
│    remember(                         │
│      content="NODE_ENV must be set", │
│      category="error"                │
│    )                                 │
└─────────────────────────────────────┘
         │
         ▼
Next deployment attempt:
         │
         ▼
┌─────────────────────────────────────┐
│ 2. Recall Errors                     │
│    recall("node deployment errors")  │
│         │                            │
│         ▼                            │
│    Found: "NODE_ENV must be set"     │
└─────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│ 3. Apply Fix                         │
│    run_command("export NODE_ENV=...") │
│    deploy_app(...)                   │
└─────────────────────────────────────┘
```

## Technical Highlights

### 1. Stateful Agent Memory

Unlike traditional stateless agents, InfraGenius maintains persistent memory across sessions:
- Deployments survive agent restarts
- Errors and fixes are remembered
- Knowledge accumulates over time

### 2. Semantic Search

Memory retrieval uses embedding-based semantic search:
- Query: "how to deploy node apps"
- Finds: "NODE_ENV must be set for production"
- Even without exact keyword match

### 3. Multi-Provider LLM

Flexible LLM configuration:
- Agent reasoning: Groq (fast, free tier)
- Memory operations: Nebius (chat + embeddings)
- Easily swap providers via environment variables

### 4. Cloud-Native Infrastructure

E2B provides ephemeral cloud sandboxes:
- Instant provisioning (~5 seconds)
- Isolated environments
- Public URLs for deployed apps
- Auto-cleanup after timeout

## Security Considerations

- API keys stored in `.env` (not committed)
- Sandboxes are isolated and ephemeral
- Memory scoped per agent ID
- No sensitive data in memory summaries

## Performance

| Operation | Typical Time |
|-----------|--------------|
| Sandbox provision | ~5s |
| Memory store | ~2s |
| Memory recall | ~1s |
| Full deployment | ~30-60s |

## Future Enhancements

1. **Multi-Agent Coordination** - Add specialized agents (tester, monitor)
2. **Production Deployment** - Zeabur integration for persistent hosting
3. **Knowledge Graph** - Track service dependencies
4. **Auto-Rollback** - Detect failures and revert automatically
