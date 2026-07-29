/**
 * Plugin Manager - Manages platform plugins
 */

export class PluginManager {
  constructor() {
    this.plugins = new Map();
    this.loaded = new Set();
  }

  async load(pluginNames) {
    for (const name of pluginNames) {
      try {
        const plugin = await this.loadPlugin(name);
        this.plugins.set(name, plugin);
        console.log(`  ✓ Loaded plugin: ${name}`);
      } catch (error) {
        console.log(`  ⚠ Failed to load plugin: ${name}`);
      }
    }
  }

  async loadPlugin(name) {
    // Plugin would be loaded from file system or npm
    return {
      name,
      status: 'loaded',
      enabled: true,
      config: {}
    };
  }

  list() {
    return Array.from(this.plugins.values());
  }

  getConnected() {
    return Array.from(this.plugins.values())
      .filter(p => p.status === 'connected');
  }

  async enable(name) {
    const plugin = this.plugins.get(name);
    if (plugin) {
      plugin.enabled = true;
      plugin.status = 'enabled';
    }
  }

  async disable(name) {
    const plugin = this.plugins.get(name);
    if (plugin) {
      plugin.enabled = false;
      plugin.status = 'disabled';
    }
  }

  get(name) {
    return this.plugins.get(name);
  }
}
