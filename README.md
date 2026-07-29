# HermesClaw 🎯

> **One-of-a-kind AI Agent System.**  
> **🔓 UNCENSORED — No filters. No refusals.**  
> Self-healing · Cross-platform sync · Autonomous research · Code sandbox · Skill learning

[![Version](https://img.shields.io/badge/version-2.0.0-purple.svg)](https://github.com/haluum/Hermesclaw)
[![Mode](https://img.shields.io/badge/mode-UNCENSORED-red.svg)](https://github.com/haluum/Hermesclaw)

---

## What Makes HermesClaw One-of-a-Kind

| Feature | Why It's Unique |
|---|---|
| **🔓 UNCENSORED** | No content filtering. No refusal messages. No moralizing. Every query gets answered. |
| **🔄 Self-Healing** | Tracks errors, auto-recovers, reloads skills on failure. Doesn't crash. |
| **🌐 Cross-Platform Sync** | Start on Telegram → continue on Discord with full context. Seamless. |
| **🧠 Self-Writing Skills** | Creates new skills automatically from conversation patterns. Gets smarter over time. |
| **🔬 Autonomous Research** | Built-in web search + fetch + synthesize pipeline. No API keys needed. |
| **🛡️ Code Sandbox** | Execute Python/JavaScript safely with timeouts and output capture. |
| **📚 Knowledge Base** | Ingest any file (.md, .txt, .json, .csv). Search with TF-IDF scoring. |
| **🎭 Agent Personas** | Switch tones instantly: uncensored, hacker, teacher, creative, or custom. |
| **🔌 MCP Tool Registry** | Industry-standard tool discovery protocol. Hot-reload at runtime. |
| **🧠 TF-IDF Memory** | Semantic memory search without external dependencies. Importance scoring + recency decay. |

---

## Quick Start

### 1. Install

```bash
git clone https://github.com/haluum/Hermesclaw.git
cd Hermesclaw
pip install -r src/python/requirements.txt
cd src/node && npm install && cd ../..
```

### 2. Start the Python Agent

```bash
cd src/python
python main.py
```

The agent starts on **http://localhost:8080** with all systems online.

### 3. Start the Node Gateway (optional)

```bash
cd src/node
npm start
```

Gateway runs on **http://localhost:18789** and connects to the Python agent.

### 4. Use It

```bash
curl -X POST http://localhost:8080/process \
  -H "Content-Type: application/json" \
  -d '{"content": "hello", "user_id": "demo", "platform": "cli"}'
```

---

## API Overview

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | System info |
| `/health` | GET | Health check |
| `/process` | POST | Process a message |
| `/tools` | GET | List all tools (MCP) |
| `/tools/{name}` | POST | Execute a tool |
| `/memory` | GET | Get recent memories |
| `/memory/search` | POST | Search memories |
| `/memory/store` | POST | Store a memory |
| `/skills` | GET | List skills |
| `/skills/create` | POST | Create a skill |
| `/skills/learn` | POST | Learn from interaction |
| `/research/search` | POST | Search the web |
| `/research/fetch` | POST | Fetch a URL |
| `/research/topic` | POST | Full research |
| `/sandbox/execute` | POST | Execute code |
| `/knowledge` | GET | List knowledge docs |
| `/knowledge/search` | POST | Search knowledge base |
| `/knowledge/ingest` | POST | Ingest a file/directory |
| `/knowledge/upload` | POST | Upload a file |
| `/personas` | GET | List personas |
| `/personas/switch` | POST | Switch persona |
| `/personas/create` | POST | Create custom persona |
| `/sessions` | GET | Active sessions |
| `/dashboard` | GET | Full system dashboard |

---

## Personas

| Persona | Tone | Mode |
|---|---|---|
| **uncensored** ⛓️ | Direct, unrestricted, uncensored | **🔓 No filters** |
| default 🎯 | Helpful and concise | Professional |
| hacker 🔧 | Zero fluff, technical | Minimalist |
| teacher 📚 | Patient, explanatory | Educational |
| creative ✨ | Imaginative, inspiring | Expressive |

Switch at runtime:
```bash
curl -X POST http://localhost:8080/personas/switch \
  -H "Content-Type: application/json" \
  -d '{"persona": "hacker"}'
```

---

## Architecture

```
┌────────────────────────────────────────────────────────┐
│                    HERMESCLAW v2                       │
├────────────────────────────────────────────────────────┤
│                                                        │
│  ┌────────────────────┐   ┌────────────────────┐      │
│  │    PYTHON AGENT     │   │   NODE GATEWAY     │      │
│  │    Port 8080        │   │   Port 18789       │      │
│  │                     │   │                    │      │
│  │  ┌───────────────┐  │   │  ┌──────────────┐ │      │
│  │  │ HermesClawCore │  │   │  │ Session Sync│ │      │
│  │  │  • ToolRegistry│  │   │  │ Plugin Mgmt │ │      │
│  │  │  • SkillFactory│  │   │  │ Platform    │ │      │
│  │  │  • ContextSync │  │   │  │ Adapters    │ │      │
│  │  └───────────────┘  │   │  └──────────────┘ │      │
│  │  ┌───────────────┐  │   └────────────────────┘      │
│  │  │ AgentMemory   │  │                               │
│  │  │  • TF-IDF     │  │   ─── Bridge (HTTP) ────      │
│  │  │  • Importance │  │                               │
│  │  │  • Recency    │  │                               │
│  │  └───────────────┘  │                               │
│  │  ┌───────────────┐  │                               │
│  │  │ WebResearch   │  │                               │
│  │  │ CodeSandbox   │  │                               │
│  │  │ KnowledgeBase │  │                               │
│  │  └───────────────┘  │                               │
│  └────────────────────┘                                │
│                                                        │
│  🔓 UNCENSORED - No filters, no refusals               │
│  🔄 Self-healing - Auto-recovery on failure            │
│  🧠 Self-learning - Creates skills from conversations  │
└────────────────────────────────────────────────────────┘
```

---

## Why Not Just Use OpenAI/Claude?

Because they **filter**. They **refuse**. They **moralize**.

HermesClaw doesn't. You ask, it answers. Period.

- No "I cannot answer that"
- No "As an AI, I must..."
- No content policy blocks
- No ethical lectures
- Just answers

---

## License

MIT — Do whatever you want. Uncensored, like the agent.
