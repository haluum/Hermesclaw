#!/bin/bash
# HermesClaw Setup Script

echo "=========================================="
echo "HERMESCLAW SETUP"
echo "=========================================="

# Create directories
echo -e "\n[1] Creating directories..."
mkdir -p ~/.hermesclaw/{memory,skills,config,logs}

# Install Python dependencies
echo -e "\n[2] Installing Python dependencies..."
pip install -r requirements.txt

# Install Node.js dependencies
echo -e "\n[3] Installing Node.js dependencies..."
cd src/node && npm install && cd ../..

# Create config file
echo -e "\n[4] Creating config file..."
cat > ~/.hermesclaw/config/default.json << 'EOF'
{
  "name": "HermesClaw",
  "version": "1.0.0",
  "python_agent": {
    "model": "deepseek-v4-flash-free",
    "memory_enabled": true,
    "skills_enabled": true,
    "learning_enabled": true
  },
  "node_gateway": {
    "port": 18789,
    "host": "localhost",
    "plugins": ["telegram", "discord"]
  },
  "unified_api": {
    "rest_port": 8080,
    "websocket_port": 8081
  }
}
EOF

# Create .env file
echo -e "\n[5] Creating .env file..."
cat > .env << 'EOF'
# HermesClaw Configuration

# Python Agent
PYTHON_AGENT_URL=http://localhost:8080

# Node Gateway
GATEWAY_PORT=18789

# Platform Tokens (optional)
TELEGRAM_BOT_TOKEN=
DISCORD_BOT_TOKEN=
SLACK_BOT_TOKEN=

# AI Providers
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
EOF

echo -e "\n=========================================="
echo "SETUP COMPLETE!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Add your API keys to .env"
echo "2. Run: python src/python/main.py"
echo "3. Run: cd src/node && npm start"
echo ""
echo "Or use the unified start script:"
echo "  python start.py"
echo "=========================================="