/**
 * HermesClaw Bridge - Connects Node.js Gateway to Python Agent
 * v2.0.0
 */

import fetch from 'node-fetch';

export class HermesClawBridge {
  constructor() {
    this.pythonAgentUrl = null;
    this._connected = false;
    this._lastCheck = 0;
    this._retryCount = 0;
  }

  async connect(url) {
    this.pythonAgentUrl = url;
    this._connected = false;
    
    // Try multiple times
    for (let i = 0; i < 3; i++) {
      try {
        const response = await fetch(`${url}/health`, {
          timeout: 5000
        });
        if (response.ok) {
          const data = await response.json();
          this._connected = true;
          this._lastCheck = Date.now();
          console.log(`  ✓ Connected to Python Agent (v${data.version || 'unknown'})`);
          return;
        }
      } catch (error) {
        if (i < 2) {
          await new Promise(r => setTimeout(r, 1000));
        }
      }
    }
    
    console.log('  ⚠ Python Agent not available (standalone mode)');
    console.log('  ⚠ Run: cd src/python && python main.py');
    this._connected = false;
  }

  isConnected() {
    // Cache connection check for 30 seconds
    if (this._connected && (Date.now() - this._lastCheck) < 30000) {
      return true;
    }
    return this._connected;
  }

  async processMessage(message) {
    if (this._connected && this.pythonAgentUrl) {
      try {
        const response = await fetch(`${this.pythonAgentUrl}/process`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(message),
          timeout: 30000
        });
        
        if (response.ok) {
          this._lastCheck = Date.now();
          return await response.json();
        }
        
        // If agent returns error, fall through to local processing
        const errorData = await response.text();
        console.error(`[Bridge] Agent error (${response.status}): ${errorData}`);
      } catch (error) {
        this._connected = false;
        console.error(`[Bridge] Connection error: ${error.message}`);
      }
    }
    
    return this.localProcess(message);
  }

  localProcess(message) {
    const { content, platform = 'api', user_id = 'unknown' } = message;
    
    return {
      type: 'local_response',
      content: `[Gateway] Received: ${content}`,
      platform,
      user_id,
      gateway_mode: 'UNCENSORED',
      timestamp: new Date().toISOString(),
      note: 'Standalone mode - start Python agent for full capabilities'
    };
  }

  async getSkills() {
    if (this._connected && this.pythonAgentUrl) {
      try {
        const response = await fetch(`${this.pythonAgentUrl}/skills`, { timeout: 10000 });
        if (response.ok) return await response.json();
      } catch (error) {
        // Fall through
      }
    }
    return [];
  }

  async learnSkill(input, output) {
    if (this._connected && this.pythonAgentUrl) {
      try {
        const response = await fetch(`${this.pythonAgentUrl}/skills/learn`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ input, output }),
          timeout: 10000
        });
        if (response.ok) return await response.json();
      } catch (error) {
        return { error: 'Learning not available' };
      }
    }
    return { error: 'Python agent not connected' };
  }

  async getMemories() {
    if (this._connected && this.pythonAgentUrl) {
      try {
        const response = await fetch(`${this.pythonAgentUrl}/memory`, { timeout: 10000 });
        if (response.ok) return await response.json();
      } catch (error) {
        return [];
      }
    }
    return [];
  }

  async searchMemory(query) {
    if (this._connected && this.pythonAgentUrl) {
      try {
        const response = await fetch(`${this.pythonAgentUrl}/memory/search`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ query }),
          timeout: 10000
        });
        if (response.ok) return await response.json();
      } catch (error) {
        return [];
      }
    }
    return [];
  }
}
