# HermesClaw - Combined AI Agent System

A fusion of Hermes Agent's Python intelligence and OpenClaw's Node.js gateway.

## Features

- **Python Agent Core** - Hermes' learning, memory, and skills system
- **Node.js Gateway** - OpenClaw's multi-platform messaging
- **Unified API** - Single interface for all operations
- **Plugin System** - Extensible architecture
- **Skill Learning** - Automatic skill creation from experience

## Architecture

```
┌─────────────────────────────────────────────┐
│              HermesClaw                     │
├─────────────────────────────────────────────┤
│  ┌─────────────┐    ┌─────────────┐        │
│  │   Python    │    │   Node.js   │        │
│  │   Agent     │◄──►│   Gateway   │        │
│  │   Core      │    │             │        │
│  └─────────────┘    └─────────────┘        │
│         │                   │               │
│         ▼                   ▼               │
│  ┌─────────────┐    ┌─────────────┐        │
│  │  Learning   │    │  Platform   │        │
│  │  System     │    │  Adapters   │        │
│  └─────────────┘    └─────────────┘        │
└─────────────────────────────────────────────┘
```

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt
npm install

# Start the system
python src/python/main.py
```

## Components

### Python Agent (Hermes)
- Agent runtime and initialization
- Memory and learning system
- Skill creation and management
- Tool execution

### Node.js Gateway (OpenClaw)
- Multi-platform messaging (Telegram, Discord, etc.)
- WebSocket server
- Plugin system
- Session management

### Unified API
- REST API for external access
- WebSocket for real-time communication
- CLI for command-line interface

## License

MIT
