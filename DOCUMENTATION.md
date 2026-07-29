# HermesClaw Documentation

## Overview

HermesClaw is a unified AI agent system that combines:
- **Hermes Agent** - Python-based intelligence, learning, memory, and skills
- **OpenClaw** - Node.js-based gateway, plugins, and platform adapters

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    HERMESCLAW SYSTEM                         │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────────┐    ┌──────────────────┐              │
│  │   PYTHON AGENT   │    │   NODE GATEWAY   │              │
│  │   (Hermes Core)  │◄──►│   (OpenClaw)     │              │
│  │                  │    │                  │              │
│  │  - Intelligence  │    │  - WebSocket     │              │
│  │  - Memory        │    │  - REST API      │              │
│  │  - Skills        │    │  - Plugins       │              │
│  │  - Learning      │    │  - Adapters      │              │
│  └──────────────────┘    └──────────────────┘              │
│           │                       │                         │
│           ▼                       ▼                         │
│  ┌──────────────────┐    ┌──────────────────┐              │
│  │   AI PROVIDERS   │    │    PLATFORMS     │              │
│  │                  │    │                  │              │
│  │  - OpenAI        │    │  - Telegram      │              │
│  │  - Anthropic     │    │  - Discord       │              │
│  │  - Local Models  │    │  - Slack         │              │
│  └──────────────────┘    │  - WhatsApp      │              │
│                          │  - Signal        │              │
│                          └──────────────────┘              │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## Components

### 1. Python Agent (Hermes Core)

The intelligent core that handles:
- **Memory System** - Stores and retrieves interactions
- **Skill Manager** - Loads and executes skills
- **Learning System** - Creates new skills from experience
- **Tool Executor** - Runs various tools
- **AI Integration** - Connects to AI providers

**Key Files:**
- `src/python/main.py` - Main agent entry point
- `src/python/agent/` - Agent modules
- `src/python/skills/` - Skill definitions

### 2. Node.js Gateway (OpenClaw)

The communication layer that handles:
- **WebSocket Server** - Real-time connections
- **REST API** - HTTP endpoints
- **Plugin System** - Platform integrations
- **Platform Adapters** - Telegram, Discord, etc.

**Key Files:**
- `src/node/index.js` - Gateway entry point
- `src/node/bridge.js` - Python agent connection
- `src/node/plugins.js` - Plugin management
- `src/node/adapters.js` - Platform adapters

## Quick Start

### 1. Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/hermes-claw.git
cd hermes-claw

# Run setup
chmod +x setup.sh
./setup.sh
```

### 2. Configuration

Edit `.env` file with your API keys:

```env
# AI Providers
OPENAI_API_KEY=your_openai_key
ANTHROPIC_API_KEY=your_anthropic_key

# Platform Tokens
TELEGRAM_BOT_TOKEN=your_telegram_token
DISCORD_BOT_TOKEN=your_discord_token
```

### 3. Start the System

```bash
# Start both Python Agent and Node Gateway
python start.py

# Or start them separately:
# Terminal 1: Python Agent
python src/python/main.py

# Terminal 2: Node Gateway
cd src/node && npm start
```

## API Reference

### REST API (Port 8080)

#### Health Check
```
GET /health
```

#### Send Message
```
POST /api/message
{
  "platform": "telegram",
  "user_id": "12345",
  "content": "Hello!"
}
```

#### List Plugins
```
GET /api/plugins
```

#### Get Skills
```
GET /api/skills
```

#### Learn Skill
```
POST /api/skills/learn
{
  "input": "when someone says X",
  "output": "do Y"
}
```

#### Search Memory
```
POST /api/memory/search
{
  "query": "what did we discuss about X"
}
```

### WebSocket (Port 18789)

Connect to `ws://localhost:18789` and send JSON messages:

```json
{
  "type": "message",
  "platform": "telegram",
  "user_id": "12345",
  "content": "Hello!"
}
```

## Features

### 1. Unified Intelligence

HermesClaw combines the best of both systems:
- **Hermes' Learning** - Automatically creates skills from interactions
- **OpenClaw's Reach** - Connects to multiple platforms simultaneously
- **Shared Memory** - Context persists across platforms

### 2. Multi-Platform Support

Currently supported:
- ✅ Telegram
- ✅ Discord
- ✅ Slack
- ✅ WhatsApp (via bridge)
- ✅ Signal (via bridge)

Coming soon:
- 🔄 Microsoft Teams
- 🔄 Matrix
- 🔄 IRC

### 3. Skill System

Skills are created automatically or manually:

```python
# Automatic skill creation
await agent.learn_skill(
    input="when user asks for weather",
    output="fetch weather API and return forecast"
)

# Manual skill creation
skill = Skill({
    "name": "weather",
    "triggers": ["weather", "forecast", "temperature"],
    "action": fetch_weather
})
```

### 4. Memory System

Memories are stored and searched:

```python
# Store memory
await memory.store({
    "content": "User prefers dark mode",
    "importance": "high"
})

# Search memories
results = await memory.search("user preferences")
```

## Development

### Project Structure

```
hermes-claw/
├── src/
│   ├── python/           # Python Agent (Hermes)
│   │   ├── main.py
│   │   ├── agent/
│   │   ├── skills/
│   │   └── plugins/
│   └── node/             # Node.js Gateway (OpenClaw)
│       ├── index.js
│       ├── bridge.js
│       ├── plugins.js
│       └── adapters.js
├── config/               # Configuration files
├── docs/                 # Documentation
├── scripts/              # Utility scripts
├── requirements.txt      # Python dependencies
├── package.json          # Node.js dependencies
├── setup.sh             # Setup script
└── start.py             # Unified start script
```

### Adding a New Platform

1. Create adapter in `src/node/adapters.js`:

```javascript
class NewPlatformAdapter {
  constructor() {
    this.config = {};
  }

  async send(userId, content) {
    // Implement sending
  }

  async onMessage(callback) {
    // Implement receiving
  }
}
```

2. Register in `PlatformAdapter.createAdapter()`

3. Add plugin configuration

### Creating a Skill

1. Create skill file in `src/python/skills/`:

```python
class MySkill:
    def __init__(self):
        self.name = "my_skill"
        self.triggers = ["trigger word"]
    
    def matches(self, content):
        return any(t in content.lower() for t in self.triggers)
    
    async def execute(self, content, context):
        # Implement skill logic
        return "Result"
```

2. Register in `SkillManager`

## Troubleshooting

### Common Issues

1. **Port already in use**
   ```bash
   # Find process using port
   lsof -i :18789
   
   # Kill process
   kill -9 <PID>
   ```

2. **Python dependencies not installed**
   ```bash
   pip install -r requirements.txt
   ```

3. **Node.js dependencies not installed**
   ```bash
   cd src/node && npm install
   ```

4. **Connection refused**
   - Ensure Python Agent is running on port 8080
   - Ensure Node Gateway is running on port 18789

### Debug Mode

Set debug environment variable:

```bash
export DEBUG=hermesclaw:*
python start.py
```

## License

MIT License

## Contributing

Contributions welcome! Please read CONTRIBUTING.md first.
