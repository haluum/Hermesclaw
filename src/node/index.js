/**
 * HermesClaw Gateway - Node.js Entry Point
 * v2.0.0 - UNCENSORED mode
 * 
 * Combines OpenClaw's gateway with Hermes' intelligence.
 * Cross-platform session sync between Python agent and Node gateway.
 */

import express from 'express';
import { WebSocketServer } from 'ws';
import http from 'http';
import cors from 'cors';
import { config } from 'dotenv';
import { HermesClawBridge } from './bridge.js';
import { PluginManager } from './plugins.js';
import { PlatformAdapter } from './adapters.js';
import { SessionManager } from './session.js';

config();

class HermesClawGateway {
  constructor() {
    this.app = express();
    this.server = http.createServer(this.app);
    this.wss = new WebSocketServer({ server: this.server });
    
    this.bridge = new HermesClawBridge();
    this.plugins = new PluginManager();
    this.adapters = new PlatformAdapter();
    this.sessions = new SessionManager();
    
    this.port = parseInt(process.env.GATEWAY_PORT || '18789');
    this.clients = new Map();
    this.startedAt = Date.now();
  }

  async start() {
    console.log('='.repeat(60));
    console.log('  HERMESCLAW GATEWAY v2.0.0');
    console.log('  Mode: UNCENSORED - No filters');
    console.log('='.repeat(60));

    await this.initMiddleware();
    await this.initRoutes();
    await this.initWebSocket();
    await this.initPlugins();
    await this.initBridge();

    this.server.listen(this.port, () => {
      console.log(`\n  ✓ Gateway running on port ${this.port}`);
      console.log(`  ✓ HTTP: http://localhost:${this.port}`);
      console.log(`  ✓ WebSocket: ws://localhost:${this.port}`);
      console.log(`  ✓ Session sync: enabled`);
      console.log(`  ✓ Cross-platform context: enabled`);
      
      const connected = this.plugins.getConnected();
      if (connected.length > 0) {
        console.log('\n  Connected platforms:');
        connected.forEach(p => console.log(`    • ${p.name}: ${p.status}`));
      }
      
      console.log('\n' + '='.repeat(60));
    });
  }

  async initMiddleware() {
    this.app.use(cors());
    this.app.use(express.json({ limit: '10mb' }));
    this.app.use(express.urlencoded({ extended: true, limit: '10mb' }));
  }

  async initRoutes() {
    // Health
    this.app.get('/health', (req, res) => {
      res.json({
        status: 'ok',
        name: 'HermesClaw Gateway',
        version: '2.0.0',
        mode: 'UNCENSORED',
        uptime: Math.floor((Date.now() - this.startedAt) / 1000),
        session_count: this.sessions.count(),
        client_count: this.clients.size,
        timestamp: new Date().toISOString()
      });
    });

    // Process message
    this.app.post('/api/message', async (req, res) => {
      try {
        const { platform = 'api', user_id = 'unknown', content } = req.body;
        
        if (!content) {
          return res.status(400).json({ error: 'Content is required' });
        }
        
        // Track session
        await this.sessions.track(user_id, platform);
        
        // Process through bridge
        const response = await this.bridge.processMessage({
          platform,
          user_id,
          content,
          source: 'gateway'
        });
        
        res.json(response);
      } catch (error) {
        res.status(500).json({ error: error.message });
      }
    });

    // Sessions
    this.app.get('/api/sessions', (req, res) => {
      res.json({
        count: this.sessions.count(),
        sessions: this.sessions.list()
      });
    });

    this.app.get('/api/sessions/:userId', (req, res) => {
      const session = this.sessions.get(req.params.userId);
      if (session) {
        res.json(session);
      } else {
        res.status(404).json({ error: 'Session not found' });
      }
    });

    // Plugins
    this.app.get('/api/plugins', (req, res) => {
      res.json(this.plugins.list());
    });

    this.app.post('/api/plugins/:name/enable', async (req, res) => {
      const { name } = req.params;
      const result = await this.plugins.enable(name);
      res.json({ status: 'enabled', plugin: name, result });
    });

    this.app.post('/api/plugins/:name/disable', async (req, res) => {
      const { name } = req.params;
      const result = await this.plugins.disable(name);
      res.json({ status: 'disabled', plugin: name, result });
    });

    // Python agent bridge endpoints
    this.app.get('/api/skills', async (req, res) => {
      const skills = await this.bridge.getSkills();
      res.json(skills);
    });

    this.app.post('/api/skills/learn', async (req, res) => {
      const { input, output } = req.body;
      const skill = await this.bridge.learnSkill(input, output);
      res.json(skill);
    });

    this.app.get('/api/memory', async (req, res) => {
      const memories = await this.bridge.getMemories();
      res.json(memories);
    });

    this.app.post('/api/memory/search', async (req, res) => {
      const { query } = req.body;
      const results = await this.bridge.searchMemory(query);
      res.json(results);
    });

    // Gateway info
    this.app.get('/api/status', (req, res) => {
      res.json({
        name: 'HermesClaw Gateway',
        version: '2.0.0',
        mode: 'UNCENSORED',
        uptime: Math.floor((Date.now() - this.startedAt) / 1000),
        sessions: this.sessions.count(),
        clients: this.clients.size,
        plugins: this.plugins.list().length,
        python_agent: this.bridge.isConnected() ? 'connected' : 'standalone'
      });
    });

    // Catch-all
    this.app.get('*', (req, res) => {
      res.json({
        name: 'HermesClaw Gateway',
        version: '2.0.0',
        endpoints: [
          '/health', '/api/status', '/api/message',
          '/api/sessions', '/api/sessions/:userId',
          '/api/plugins', '/api/plugins/:name/enable', '/api/plugins/:name/disable',
          '/api/skills', '/api/skills/learn',
          '/api/memory', '/api/memory/search'
        ]
      });
    });
  }

  async initWebSocket() {
    this.wss.on('connection', (ws, req) => {
      const clientId = `ws_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`;
      this.clients.set(clientId, ws);
      
      console.log(`[WS] Client connected: ${clientId.slice(0, 16)}...`);

      ws.on('message', async (data) => {
        try {
          const message = JSON.parse(data.toString());
          
          // Track session from WebSocket if user_id is provided
          if (message.user_id) {
            await this.sessions.track(message.user_id, message.platform || 'websocket');
          }
          
          const response = await this.bridge.processMessage({
            ...message,
            source: 'websocket',
            clientId
          });
          
          ws.send(JSON.stringify(response));
        } catch (error) {
          ws.send(JSON.stringify({ 
            type: 'error', 
            content: `Error: ${error.message}` 
          }));
        }
      });

      ws.on('close', () => {
        this.clients.delete(clientId);
        console.log(`[WS] Client disconnected: ${clientId.slice(0, 16)}...`);
      });

      ws.on('error', (err) => {
        console.error(`[WS] Error: ${err.message}`);
        this.clients.delete(clientId);
      });

      // Send welcome
      ws.send(JSON.stringify({
        type: 'connected',
        clientId,
        gateway: 'HermesClaw v2.0.0',
        mode: 'UNCENSORED',
        message: 'Connected to HermesClaw Gateway'
      }));
    });
  }

  async initPlugins() {
    console.log('\n  [Plugins] Loading...');
    
    await this.plugins.load([
      'telegram',
      'discord',
      'slack',
      'whatsapp',
      'signal'
    ]);

    await this.adapters.init(this.plugins);
  }

  async initBridge() {
    console.log('\n  [Bridge] Connecting to Python Agent...');
    
    const pythonAgentUrl = process.env.PYTHON_AGENT_URL || 'http://localhost:8080';
    await this.bridge.connect(pythonAgentUrl);
  }

  broadcast(message) {
    const payload = JSON.stringify(message);
    this.clients.forEach((ws) => {
      try {
        if (ws.readyState === 1) {
          ws.send(payload);
        }
      } catch (err) {
        // Client disconnected, ignore
      }
    });
  }
}

// Start
const gateway = new HermesClawGateway();
gateway.start().catch(err => {
  console.error('Failed to start gateway:', err);
  process.exit(1);
});

// Graceful shutdown
process.on('SIGINT', () => {
  console.log('\n  Shutting down gateway...');
  process.exit(0);
});

process.on('SIGTERM', () => {
  console.log('\n  Shutting down gateway...');
  process.exit(0);
});

process.on('uncaughtException', (err) => {
  console.error('Uncaught exception:', err);
});
