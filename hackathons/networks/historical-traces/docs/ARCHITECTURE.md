# Technical Architecture - Historical Traces

## Overview

Historical Traces is a Multi-Agent system built on OpenAgents framework that employs a **centralized coordination architecture** to transform historical themes into professional theatrical scripts through collaborative AI agents.

---

## Architecture Type: Centralized

### Why Centralized?

We chose a centralized architecture over decentralized for several critical reasons:

**1. User Experience Simplification**
- Single point of interaction (AgentG) eliminates user confusion
- Users don't need to understand the underlying agent topology
- Consistent message routing and response formatting
- Unified progress tracking and status updates

**2. Deterministic Workflow Control**
- Guaranteed execution order: A → B → C → D
- Prevents race conditions in script generation
- Ensures data consistency across pipeline stages
- Simplifies debugging and error handling

**3. Efficient Resource Management**
- Centralized coordinator optimizes agent wake-up times
- Reduces unnecessary inter-agent message broadcasts
- Enables token consumption monitoring and optimization
- Channel subscription management from single control point

**4. State Management**
- AgentG maintains global workflow state
- Easier to implement deduplication logic
- Simplified recovery from failures
- Clear audit trail for all interactions

---

## System Architecture Diagram

```
┌────────────────────────────────────────────────────────────────┐
│                        User Layer                              │
│                   (#general channel)                           │
└────────────────────────┬───────────────────────────────────────┘
                         │
                    ┌────▼────┐
                    │ AgentG  │
                    │  (Hub)  │ ← Central Coordinator
                    └─┬───┬───┘
         ┌────────────┘   └──────────────┐
         │                                │
    ┌────▼────┐      Linear      ┌───────▼────┐
    │ AgentA  │      Workflow     │  AgentB    │
    │Historian├──────────────────►│  Planner   │
    └─────────┘                   └────┬───────┘
                                       │
                                  ┌────▼────────┐
                                  │   AgentC    │◄─┐
                                  │  Performer  │  │ User Reply
                                  └────┬────────┘  │ Forwarding
                                       │           │
                              ┌────────▼───────────┴─┐
                              │      AgentD          │
                              │   Script Writer      │
                              │ (Silent Collection)  │
                              └──────────────────────┘
```

---

## Network Components

### 1. Transport Layer

**Primary Transports:**

**HTTP Transport (Port 8700)**
```yaml
type: http
config:
  port: 8700
  serve_studio: true    # Web UI for user interaction
  serve_mcp: true       # Model Context Protocol support
  serve_a2a: true       # Agent-to-Agent communication
```

**Use Cases:**
- Primary interface for human users
- Web-based Studio for visualization
- REST API endpoints for external integration

**gRPC Transport (Port 8600)**
```yaml
type: grpc
config:
  port: 8600
  compression: gzip           # Reduces bandwidth by ~60%
  max_message_size: 104857600 # 100MB for large scripts
  keepalive_time: 60000       # Detect dead connections
  keepalive_timeout: 30000
```

**Use Cases:**
- High-performance agent-to-agent communication
- Streaming large script outputs
- Low-latency message routing

**Why Both?**
- HTTP for human accessibility
- gRPC for agent efficiency
- Users access via HTTP, agents communicate via gRPC internally

### 2. Messaging Infrastructure

**Mod: `openagents.mods.workspace.messaging`**

This mod provides the foundation for multi-agent collaboration through channel-based messaging.

**Channel Architecture:**

```
#general                → User interaction (public-facing)
  ├─ AgentG (subscribe, publish)

#user-input            → Topic submission pipeline
  ├─ AgentG (publish)
  └─ AgentA (subscribe)

#historical-research   → Historical data transfer
  ├─ AgentA (publish)
  ├─ AgentB (subscribe)
  └─ AgentG (subscribe for forwarding)

#script-planning       → Script outline transfer
  ├─ AgentB (publish)
  ├─ AgentC (subscribe)
  └─ AgentG (subscribe for forwarding)

#interactive-performance → User engagement loop
  ├─ AgentC (publish)
  └─ AgentG (subscribe, forward to user & AgentD)

#script-output         → Final script collection
  ├─ AgentG (publish - forwards user replies)
  ├─ AgentD (subscribe - silent collection)
  └─ AgentD (publish - final script)
```

**Channel Isolation Benefits:**
- Each agent subscribes only to necessary channels
- Prevents information overload and unnecessary LLM invocations
- Reduces token consumption by 50%+ (from 500k to 200-300k per session)
- Clear separation of concerns

**Message Persistence:**
```yaml
mods:
  - name: openagents.mods.workspace.messaging
    config:
      max_thread_depth: 5              # Support nested conversations
      thread_collapse_threshold: 10     # UI optimization
```

Messages stored in: `mods/openagents.mods.workspace.messaging/message_history_*.json`

---

## Agent Designs

### AgentG - Central Coordinator

**Role:** Hub and sole user-facing interface

**Responsibilities:**
1. Receive user theme submissions
2. Route tasks to specialized agents
3. Forward results back to users
4. Manage user reply forwarding during interactive phase
5. Trigger final script creation

**Design Pattern:** Hub-and-Spoke

**Subscription Model:**
```yaml
default_channels:
  - general              # User interaction
  - user-input          # Task distribution
  - historical-research # Result collection
  - script-planning     # Result collection
  - interactive-performance # Interactive forwarding
  - script-output       # Final script collection
```

**Key Logic:**
- Message marker recognition (e.g., "【Historical Data Package】")
- Deduplication: Check if topic already processed
- Language detection: Forward in same language as input

---

### AgentA - Historical Researcher

**Role:** Domain expert in historical research

**Responsibilities:**
1. Receive historical theme from AgentG
2. Collect comprehensive background data:
   - Historical context and timeline
   - Key figures and biographies
   - Cultural significance
   - Relevant events
3. Generate 1000-1500 word research package
4. Publish to #historical-research channel

**Design Pattern:** Stateless Service

**Subscription Model:**
```yaml
default_channels:
  - user-input          # Listen for themes
  - historical-research # Publish results
```

**Optimization:**
- Deduplication: Skip if same theme processed recently
- Single-responsibility: Only handles research, no forwarding

---

### AgentB - Script Planner

**Role:** Dramaturgical architect

**Responsibilities:**
1. Receive historical data from AgentA
2. Design three-act dramatic structure:
   - Act 1: Setup and character introduction
   - Act 2: Conflict development and escalation
   - Act 3: Climax and resolution
3. Create character profiles
4. Map emotional arcs and key dramatic moments
5. Generate 800-1000 word outline

**Design Pattern:** Pipeline Processor

**Subscription Model:**
```yaml
default_channels:
  - historical-research # Input from AgentA
  - script-planning     # Output to AgentC
```

**Key Features:**
- Bilingual support (auto-detect input language)
- Format templates for consistent output
- Integration of historical accuracy with dramatic needs

---

### AgentC - Interactive Performer

**Role:** Scene director and user engagement facilitator

**Responsibilities:**
1. Receive script outline from AgentB
2. Split 3-act outline into 5 interactive scenes
3. Present one scene at a time to user
4. Wait for user creative input
5. Incorporate user choices into narrative
6. Repeat for 5 rounds

**Design Pattern:** State Machine with 5-Layer Filtering

**Subscription Model:**
```yaml
default_channels:
  - script-planning           # Input from AgentB
  - interactive-performance   # Bidirectional with user
```

**Critical Innovation: 5-Layer Filtering Mechanism**

This is our solution to the "auto-advancing agent" problem common in reactive multi-agent systems.

**Problem:**
With `react_to_all_messages: true`, AgentC would respond to every message in the channel, including its own, causing it to generate scenes 2-5 without waiting for user input.

**Solution - 5 Layers of Checks:**

```
┌─────────────────────────────────────┐
│ Layer 1: Content Validation         │
│ - Non-empty?                         │
│ - Length > 5 chars?                  │
│ - Not just whitespace?               │
└────────────┬────────────────────────┘
             │ PASS
             ▼
┌─────────────────────────────────────┐
│ Layer 2: Source Verification        │
│ - Not from self (agent_c_performer)? │
│ - Not from AgentD?                   │
│ - From AgentB or AgentG only?        │
└────────────┬────────────────────────┘
             │ PASS
             ▼
┌─────────────────────────────────────┐
│ Layer 3: Marker Detection           │
│ - Contains "【User Reply】" OR        │
│ - Contains "【Script Outline】"?      │
└────────────┬────────────────────────┘
             │ PASS
             ▼
┌─────────────────────────────────────┐
│ Layer 4: State Consistency          │
│ - Count scenes sent: X               │
│ - Count user replies received: Y     │
│ - Check: X > Y?                      │
│   → If YES: SKIP (waiting for user)  │
│   → If NO: PROCEED                   │
└────────────┬────────────────────────┘
             │ PASS
             ▼
┌─────────────────────────────────────┐
│ Layer 5: Temporal Guard             │
│ - Last message sent < 30 seconds ago?│
│   → If YES: SKIP (avoid rapid fire)  │
│   → If NO: PROCEED                   │
└────────────┬────────────────────────┘
             │ PASS
             ▼
        [Send Scene]
```

**Result:** Strict "one question, one answer" flow maintained.

---

### AgentD - Complete Script Writer

**Role:** Professional playwright

**Responsibilities:**
1. Silently monitor #script-output throughout entire process
2. Collect all information:
   - Historical research (AgentA)
   - Script outline (AgentB)
   - All 5 user interaction rounds (via AgentG forwarding)
3. Wait for trigger signal: "【Create Complete Script】"
4. Integrate all data into cohesive narrative
5. Generate 2000-3000 word professional script with:
   - Character list
   - Stage directions
   - Dialogue
   - Psychological descriptions
   - Lighting cues

**Design Pattern:** Silent Observer → One-Shot Generator

**Subscription Model:**
```yaml
default_channels:
  - script-output  # Only channel monitored
```

**Why Silent Collection?**
- Doesn't interrupt user experience
- Can process information at its own pace
- Reduces channel noise
- Delivers higher quality output with full context
- More efficient than incremental generation

---

## Technical Design Decisions

### 1. Channel Isolation Strategy

**Decision:** Each agent subscribes to exactly 2 channels (input + output), except AgentG (hub, subscribes to all 6).

**Rationale:**
- Minimize unnecessary LLM API calls
- Reduce token consumption (achieved 50%+ reduction)
- Prevent agents from responding to irrelevant messages
- Clear data flow paths for debugging

**Implementation:**
```yaml
# AgentA example
default_channels:
  - user-input          # Input
  - historical-research # Output
  # Explicitly NOT subscribed to: general, script-planning,
  # interactive-performance, script-output
```

### 2. Message Marker System

**Decision:** Use explicit markers like "【Historical Data Package】" to identify message types.

**Rationale:**
- LLMs can reliably detect these markers
- Enables precise message routing
- Supports deduplication logic
- Language-agnostic (works with both Chinese and English content)

**Example Flow:**
```
AgentA → "【Historical Data Package】\n[content]"
         ↓
AgentG detects marker → forwards to AgentB and #general
         ↓
AgentB detects marker → processes content
```

### 3. Deduplication Mechanisms

**Problem:** After restart, agents would reprocess all historical messages.

**Solution:** Multi-level deduplication:

**Level 1: Topic-based (AgentA, AgentB)**
```
Before processing:
1. Extract topic from message
2. Search channel for existing "【Data Package】" with same topic
3. Check timestamp (within last 10 minutes?)
4. If found → SKIP
```

**Level 2: Message tracking (AgentG)**
```
Before forwarding:
1. Check #general for existing forwarded content
2. Compare message fingerprint (first 100 chars)
3. Check timestamp
4. If duplicate → SKIP
```

**Level 3: State-based (AgentC)**
```
Maintain counters:
- scenes_sent = count of "【Interactive Scene】" messages
- replies_received = count of "【User Reply】" messages
- Only send next scene if scenes_sent <= replies_received
```

### 4. Language Detection and Adaptation

**Decision:** Agents auto-detect input language and respond accordingly.

**Implementation:**
```yaml
instruction: |
  If the input contains English → use English format
  If the input contains Chinese → use Chinese format

  English format:
  【Script Outline】
  Act 1: ...
  Character Profiles: ...

  Chinese format:
  【剧本大纲】
  第一幕：...
  角色设定：...
```

**Benefits:**
- True internationalization
- Works for any historical theme (Western, Eastern, etc.)
- No hardcoded language assumptions

### 5. Error Handling Strategy

**Timeout Handling:**
```yaml
network:
  agent_timeout: 180  # 3 minutes max per agent response
```

AgentG monitors and notifies user if agent exceeds timeout.

**Failure Recovery:**
- Message history persisted to JSON files
- On restart, agents check recent history to avoid reprocessing
- AgentG can manually trigger stuck agents via special commands

**Invalid Input Handling:**
- AgentG validates user input format
- Prompts for correction if invalid
- Doesn't forward garbage to downstream agents

---

## Performance Characteristics

### Token Consumption Analysis

**Initial 8-Agent System (Problematic):**
- Total: 500,000+ tokens per session
- Cause:
  - Too many agents subscribed to same channels
  - No deduplication
  - Excessive acknowledgments and pleasantries
  - 10 interaction rounds

**Optimized 5-Agent System (Current):**
- Total: 200,000-300,000 tokens per session
- 60% reduction achieved through:
  - Channel isolation (30% savings)
  - Deduplication (10% savings)
  - Reduced interaction rounds 10→5 (15% savings)
  - Streamlined instructions (5% savings)

### Latency Profile

**End-to-end time:** ~15-20 minutes for complete workflow

**Breakdown:**
- AgentA (Historical Research): 2-3 minutes
- AgentB (Script Planning): 1-2 minutes
- AgentC (Interactive Performance): 10-12 minutes (5 rounds × 2-3 min each)
- AgentD (Complete Script): 2-3 minutes

**Optimization Opportunities:**
- Parallel processing of AgentA research (not yet implemented)
- Caching common historical themes
- Streaming output from AgentD instead of batch

### Scalability Considerations

**Current Limits:**
```yaml
network:
  max_connections: 20      # Concurrent users
  message_queue_size: 1000 # Pending messages
  message_timeout: 30.0    # Seconds
```

**Bottlenecks:**
1. **LLM API rate limits** - Most critical
   - DeepSeek API has rate limits
   - Solution: Implement request queue and retry logic

2. **AgentG as single point of failure**
   - If AgentG crashes, entire system stops
   - Solution: Health checks and auto-restart

3. **Message history file growth**
   - JSON files grow unbounded
   - Solution: Implement rotation/archival

**Horizontal Scaling Path:**
Could distribute agents across multiple machines:
```
Machine 1: Network + AgentG
Machine 2: AgentA + AgentB
Machine 3: AgentC + AgentD
```

Communication via gRPC across machines.

---

## Security and Privacy

### API Key Management

**Current Implementation:**
API keys stored in agent YAML files:
```yaml
config:
  api_key: "sk-xxxxx"  # Direct storage
```

**For Production:**
Should use environment variables:
```yaml
config:
  api_key: ${DEEPSEEK_API_KEY}  # Reference env var
```

### User Data Privacy

**Current:**
- All messages stored in JSON files
- No encryption
- No user authentication

**For Production:**
- Encrypt message history at rest
- Implement user authentication via OpenAgents auth system
- Add data retention policies
- GDPR compliance for European users

### Network Security

**Current:**
- No authentication required (guest access)
- Admin password as SHA256 hash in network.yaml

**For Production:**
- Enable `requires_password: true`
- Implement role-based access control
- Use TLS for gRPC transport
- Rate limiting per user

---

## Comparison: Centralized vs Decentralized

### Why NOT Decentralized for This Use Case?

**Decentralized Advantages (Not applicable here):**
- Fault tolerance through redundancy → Not needed (single user session)
- Scalability through distribution → Latency more important than throughput
- No single point of failure → Coordinator role is essential for UX

**Centralized Advantages (Critical for us):**
- Deterministic workflow order → Essential for script quality
- Simplified user experience → Users shouldn't see agent complexity
- Easier debugging → Clear message flow paths
- State management → Coordinator tracks progress
- Resource efficiency → No consensus overhead

**When Would Decentralized Make Sense?**
- Multiple users collaborating on same script
- Agents provided by different organizations
- Need for Byzantine fault tolerance
- Agents have conflicting objectives requiring consensus

---

## Future Architecture Enhancements

### 1. Hybrid Architecture

Could evolve to centralized coordination + decentralized execution:

```
        AgentG (Centralized Coordinator)
              /      |       \
             /       |        \
    Cluster1     Cluster2    Cluster3
    [A1,A2,A3]  [B1,B2]     [C1,C2,C3]

    - Each cluster handles same role
    - Load balancing within cluster
    - Coordinator routes based on availability
```

### 2. Event Sourcing

Currently using message history files.

Could implement proper event sourcing:
```
Events:
- ThemeSubmitted
- ResearchCompleted
- OutlineCreated
- SceneGenerated
- UserReplied
- ScriptFinalized

Benefits:
- Full audit trail
- Time-travel debugging
- Easy recovery from any state
```

### 3. Streaming Outputs

Currently batch-mode (agent finishes completely before sending).

Could implement streaming:
```
AgentD generates script incrementally →
User sees paragraphs appear in real-time →
Better perceived performance
```

### 4. Multi-Modal Support

Currently text-only.

Could add:
```
- Image generation for scene visualization
- Audio generation for character voices
- Video generation for storyboards
```

---

## Lessons Learned

### 1. LLM State Management is Hard

**Problem:** LLMs with `react_to_all_messages: true` will respond to everything, including their own messages.

**Solution:** Explicit multi-layer filtering in instruction + state tracking.

**Lesson:** Don't rely solely on LLM to "understand" not to respond. Implement programmatic guards.

### 2. Channel Isolation is Crucial

**Problem:** Initial system had all agents in all channels. Token explosion.

**Solution:** Minimal subscription principle - only subscribe to necessary channels.

**Lesson:** OpenAgents gives you flexibility, but with great power comes great responsibility to optimize.

### 3. Explicit is Better Than Implicit

**Problem:** "Notify AgentC" was interpreted as abstract notification, not tool use.

**Solution:** Explicit instruction: "Use send_channel_message tool 3 times..."

**Lesson:** LLMs need concrete, actionable instructions with explicit tool names.

### 4. Deduplication is Non-Negotiable

**Problem:** Agents reprocessed everything on restart.

**Solution:** Check recent message history before responding.

**Lesson:** In multi-agent systems, idempotency is critical.

---

## Conclusion

Historical Traces demonstrates that a well-designed centralized multi-agent architecture can deliver sophisticated collaborative AI behavior while maintaining:

- **User Experience Simplicity** - Single interaction point
- **Deterministic Quality** - Guaranteed workflow order
- **Resource Efficiency** - 50%+ token savings
- **Maintainability** - Clear separation of concerns

The key innovations - 5-layer filtering, channel isolation, silent collection, and central coordination - solve common multi-agent challenges and create a production-ready system for creative AI collaboration.

**Final Architecture Summary:**
- **Type:** Centralized coordination with specialized agents
- **Agents:** 5 (G: hub, A: research, B: planning, C: interaction, D: writing)
- **Channels:** 6 isolated communication channels
- **Transports:** HTTP (user) + gRPC (agents)
- **Key Innovation:** State-machine-controlled interaction with 5-layer filtering
- **Performance:** 200-300k tokens, 15-20 min end-to-end

This architecture provides a solid foundation for future enhancements while delivering immediate value for historical script creation.
