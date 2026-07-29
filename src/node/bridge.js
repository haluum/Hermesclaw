/**
 * HermesClaw Bridge - Connects Node.js Gateway to Python Agent
 */

import fetch from 'node-fetch';

export class HermesClawBridge {
  constructor() {
    this.pythonAgentUrl = null;
    this.connected = false;
  }

  async connect(url) {
    this.pythonAgentUrl = url;
    
    try {
      const response = await fetch(`${url}/health`);
      if (response.ok) {
        this.connected = true;
        console.log('  ✓ Connected to Python Agent');
      }
    } catch (error) {
      console.log('  ⚠ Python Agent not available (standalone mode)');
      this.connected = false;
    }
  }

  async processMessage(message) {
    if (this.connected) {
      try {
        const response = await fetch(`${this.pythonAgentUrl}/process`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(message)
        });
        return await response.json();
      } catch (error) {
        return this.localProcess(message);
      }
    }
    return this.localProcess(message);
  }

  localProcess(message) {
    // Local processing when Python agent is not available
    const { content, platform, user_id } = message;
    
    return {
      type: 'local_response',
      content: `Received: ${content}`,
      platform,
      user_id,
      timestamp: new Date().toISOString()
    };
  }

  async getSkills() {
    if (this.connected) {
      try {
        const response = await fetch(`${this.pythonAgentUrl}/skills`);
        return await response.json();
      } catch (error) {
        return [];
      }
    }
    return [];
  }

  async learnSkill(input, output) {
    if (this.connected) {
      try {
        const response = await fetch(`${this.pythonAgentUrl}/skills/learn`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ input, output })
        });
        return await response.json();
      } catch (error) {
        return { error: 'Learning not available' };
      }
    }
    return { error: 'Python agent not connected' };
  }

  async getMemories() {
    if (this.connected) {
      try {
        const response = await fetch(`${this.pythonAgentUrl}/memory`);
        return await response.json();
      } catch (error) {
        return [];
      }
    }
    return [];
  }

  async searchMemory(query) {
    if (this.connected) {
      try {
        const response = await fetch(`${this.pythonAgentUrl}/memory/search`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ query })
        });
        return await response.json();
      } catch (error) {
        return [];
      }
    }
    return [];
  }
}
