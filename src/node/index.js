/**
 * HermesClaw Gateway - Node.js Entry Point
 * Combines OpenClaw's gateway with Hermes' intelligence
 */

import express from 'express';
import { WebSocketServer } from 'ws';
import http from 'http';
import cors from 'cors';
import { config } from 'dotenv';
import { HermesClawBridge } from './bridge.js';
import { PluginManager } from './plugins.js';
import { PlatformAdapter } from './adapters.js';

config();

class HermesClawGateway {
  constructor() {
    this.app = express();
    this.server = http.createServer(this.app);
    this.wss = new WebSocketServer({ server: this.server });
    
    this.bridge = new HermesClawBridge();
    this.plugins = new PluginManager();
    this.adapters = new PlatformAdapter();
    
    this.port = process.env.GATEWAY_PORT || 18789;
    this.clients = new Map();
  }

  async start() {
    console.log('='.repeat(60));
    console.log('HERMESCLAW GATEWAY - Starting...');
    console.log('='.repeat(60));

    // Initialize components
    await this.initMiddleware();
    await this.initRoutes();
    await this.initWebSocket();
    await this.initPlugins();
    await this.initBridge();

    // Start server
    this.server.listen(this.port, () => {
      console.log(`\n✓ Gateway running on port ${this.port}`);
      console.log(`  - HTTP: http://localhost:${this.port}`);
      console.log(`  - WebSocket: ws://localhost:${this.port}`);
      console.log('\nConnected platforms:');
      this.plugins.getConnected().forEach(p => {
        console.log(`  - ${p.name}: ${p.status}`);
      });
      console.log('\n' + '='.repeat(60));
    });
  }

  async initMiddleware() {
    this.app.use(cors());
    this.app.use(express.json());
    this.app.use(express.urlencoded({ extended: true }));
  }

  async initRoutes() {
    // Health check
    this.app.get('/health', (req, res) => {
      res.json({
        status: 'ok',
        uptime: process.uptime(),
        timestamp: new Date().toISOString()
      });
    });

    // API routes
    this.app.post('/api/message', async (req, res) => {
      try {
        const { platform, user_id, content } = req.body;
        const response = await this.bridge.processMessage({
          platform,
          user_id,
          content,
          source: 'api'
        });
        res.json(response);
      } catch (error) {
        res.status(500).json({ error: error.message });
      }
    });

    // Plugin routes
    this.app.get('/api/plugins', (req, res) => {
      res.json(this.plugins.list());
    });

    this.app.post('/api/plugins/:name/enable', async (req, res) => {
      const { name } = req.params;
      await this.plugins.enable(name);
      res.json({ status: 'enabled', plugin: name });
    });

    this.app.post('/api/plugins/:name/disable', async (req, res) => {
      const { name } = req.params;
      await this.plugins.disable(name);
      res.json({ status: 'disabled', plugin: name });
    });

    // Skills routes
    this.app.get('/api/skills', async (req, res) => {
      const skills = await this.bridge.getSkills();
      res.json(skills);
    });

    this.app.post('/api/skills/learn', async (req, res) => {
      const { input, output } = req.body;
      const skill = await this.bridge.learnSkill(input, output);
      res.json(skill);
    });

    // Memory routes
    this.app.get('/api/memory', async (req, res) => {
      const memories = await this.bridge.getMemories();
      res.json(memories);
    });

    this.app.post('/api/memory/search', async (req, res) => {
      const { query } = req.body;
      const results = await this.bridge.searchMemory(query);
      res.json(results);
    });
  }

  async initWebSocket() {
    this.wss.on('connection', (ws, req) => {
      const clientId = Date.now().toString();
      this.clients.set(clientId, ws);
      
      console.log(`[WS] Client connected: ${clientId}`);

      ws.on('message', async (data) => {
        try {
          const message = JSON.parse(data);
          const response = await this.bridge.processMessage({
            ...message,
            source: 'websocket',
            clientId
          });
          ws.send(JSON.stringify(response));
        } catch (error) {
          ws.send(JSON.stringify({ error: error.message }));
        }
      });

      ws.on('close', () => {
        this.clients.delete(clientId);
        console.log(`[WS] Client disconnected: ${clientId}`);
      });

      // Send welcome message
      ws.send(JSON.stringify({
        type: 'connected',
        clientId,
        message: 'Connected to HermesClaw Gateway'
      }));
    });
  }

  async initPlugins() {
    console.log('\n[Plugins] Loading...');
    
    // Load platform plugins
    await this.plugins.load([
      'telegram',
      'discord',
      'slack',
      'whatsapp',
      'signal'
    ]);

    // Initialize adapters
    await this.adapters.init(this.plugins);
  }

  async initBridge() {
    console.log('\n[Bridge] Connecting to Python Agent...');
    
    const pythonAgentUrl = process.env.PYTHON_AGENT_URL || 'http://localhost:8080';
    await this.bridge.connect(pythonAgentUrl);
  }

  // Broadcast message to all connected clients
  broadcast(message) {
    this.clients.forEach((ws, clientId) => {
      if (ws.readyState === 1) { // WebSocket.OPEN
        ws.send(JSON.stringify(message));
      }
    });
  }

  // Send message to specific platform
  async sendToPlatform(platform, userId, content) {
    await this.adapters.send(platform, userId, content);
  }
}

// Start the gateway
const gateway = new HermesClawGateway();
gateway.start().catch(console.error);

// Graceful shutdown
process.on('SIGINT', () => {
  console.log('\nShutting down gateway...');
  process.exit(0);
});

process.on('SIGTERM', () => {
  console.log('\nShutting down gateway...');
  process.exit(0);
});
