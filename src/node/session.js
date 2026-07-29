/**
 * HermesClaw Session Manager
 * Cross-platform session tracking for the Node gateway
 */

import crypto from 'crypto';
import fs from 'fs';
import path from 'path';
import os from 'os';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const SESSION_DIR = path.join(os.homedir(), '.hermesclaw', 'gateway-sessions');

export class SessionManager {
  constructor() {
    this._sessions = new Map();
    this._ensureDir();
    this._load();
  }

  _ensureDir() {
    try {
      fs.mkdirSync(SESSION_DIR, { recursive: true });
    } catch (err) {
      // Dir might exist
    }
  }

  _sessionKey(userId) {
    // Normalize user ID across platforms
    const normalized = userId
      .replace(/^telegram:/, '')
      .replace(/^discord:/, '')
      .replace(/^slack:/, '');
    return crypto.createHash('sha256').update(normalized).digest('hex').slice(0, 16);
  }

  async track(userId, platform) {
    const key = this._sessionKey(userId);
    
    if (!this._sessions.has(key)) {
      this._sessions.set(key, {
        userId,
        platform,
        firstSeen: Date.now(),
        lastSeen: Date.now(),
        messageCount: 0,
        platforms: new Set([platform]),
        platformsArr: [platform]
      });
    }
    
    const session = this._sessions.get(key);
    session.lastSeen = Date.now();
    session.messageCount++;
    
    if (!session.platforms.has(platform)) {
      session.platforms.add(platform);
      session.platformsArr = [...session.platforms];
    }
    
    // Persist every 10 messages
    if (session.messageCount % 10 === 0) {
      this._save(key);
    }
  }

  get(userId) {
    const key = this._sessionKey(userId);
    const session = this._sessions.get(key);
    if (!session) return null;
    
    return {
      userId: session.userId,
      firstSeen: new Date(session.firstSeen).toISOString(),
      lastSeen: new Date(session.lastSeen).toISOString(),
      messageCount: session.messageCount,
      platforms: session.platformsArr,
      active: (Date.now() - session.lastSeen) < 3600000 // active in last hour
    };
  }

  list() {
    const sessions = [];
    this._sessions.forEach((session) => {
      sessions.push({
        userId: session.userId,
        messageCount: session.messageCount,
        platforms: session.platformsArr,
        lastSeen: new Date(session.lastSeen).toISOString(),
        active: (Date.now() - session.lastSeen) < 3600000
      });
    });
    
    // Sort by most recent
    sessions.sort((a, b) => new Date(b.lastSeen) - new Date(a.lastSeen));
    return sessions;
  }

  count() {
    return this._sessions.size;
  }

  _save(key) {
    try {
      const session = this._sessions.get(key);
      if (!session) return;
      
      const filePath = path.join(SESSION_DIR, `${key}.json`);
      const data = {
        userId: session.userId,
        firstSeen: session.firstSeen,
        lastSeen: session.lastSeen,
        messageCount: session.messageCount,
        platforms: session.platformsArr
      };
      fs.writeFileSync(filePath, JSON.stringify(data, null, 2));
    } catch (err) {
      // Silent fail on write errors
    }
  }

  _load() {
    try {
      const files = fs.readdirSync(SESSION_DIR);
      for (const file of files) {
        if (!file.endsWith('.json')) continue;
        try {
          const filePath = path.join(SESSION_DIR, file);
          const data = JSON.parse(fs.readFileSync(filePath, 'utf-8'));
          const key = file.replace('.json', '');
          
          this._sessions.set(key, {
            userId: data.userId,
            platform: data.platforms?.[0] || 'unknown',
            firstSeen: data.firstSeen,
            lastSeen: data.lastSeen,
            messageCount: data.messageCount,
            platforms: new Set(data.platforms || []),
            platformsArr: data.platforms || []
          });
        } catch (err) {
          // Skip corrupted files
        }
      }
    } catch (err) {
      // Directory might not exist yet
    }
  }
}
