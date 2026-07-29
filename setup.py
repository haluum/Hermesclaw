#!/usr/bin/env python3
"""
HermesClaw Setup Script - Cross-platform (Windows/macOS/Linux)
Run: python setup.py
"""

import subprocess
import sys
import os
import platform
from pathlib import Path

IS_WINDOWS = platform.system() == "Windows"


def run(cmd, cwd=None, shell=False):
    """Run a command and print output"""
    print(f"  Running: {' '.join(cmd) if isinstance(cmd, list) else cmd}")
    result = subprocess.run(cmd, cwd=cwd, shell=shell)
    if result.returncode != 0:
        print(f"  ⚠ Command exited with code {result.returncode}")
    return result.returncode


def step(num, label):
    """Print a step header"""
    print(f"\n[{num}] {label}...")


def main():
    print("=" * 60)
    print("HERMESCLAW SETUP")
    print("=" * 60)

    base_dir = Path(__file__).parent.absolute()

    # Step 1: Create data directories
    step(1, "Creating directories")
    data_dir = Path.home() / ".hermesclaw"
    for d in ["memory", "skills", "config", "logs"]:
        (data_dir / d).mkdir(parents=True, exist_ok=True)
        print(f"  ✓ {data_dir / d}")

    # Step 2: Install Python dependencies
    step(2, "Installing Python dependencies")
    run([sys.executable, "-m", "pip", "install", "-r", str(base_dir / "requirements.txt")])

    # Step 3: Install Node.js dependencies
    step(3, "Installing Node.js dependencies")
    node_dir = base_dir / "src" / "node"
    if (node_dir / "package.json").exists():
        npm_cmd = "npm.cmd" if IS_WINDOWS else "npm"
        run([npm_cmd, "install"], cwd=str(node_dir))
    else:
        print("  ⚠ No package.json found in src/node")

    # Step 4: Create default config
    step(4, "Creating config file")
    config_dir = data_dir / "config"
    config_file = config_dir / "default.json"
    if not config_file.exists():
        import json
        config = {
            "name": "HermesClaw",
            "version": "1.0.0",
            "python_agent": {
                "model": "deepseek-v4-flash-free",
                "memory_enabled": True,
                "skills_enabled": True,
                "learning_enabled": True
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
        with open(config_file, "w") as f:
            json.dump(config, f, indent=2)
        print(f"  ✓ Created {config_file}")
    else:
        print(f"  ✓ Already exists: {config_file}")

    # Step 5: Create .env from example
    step(5, "Creating .env file")
    env_file = base_dir / ".env"
    env_example = base_dir / ".env.example"
    if not env_file.exists() and env_example.exists():
        import shutil
        shutil.copy(str(env_example), str(env_file))
        print(f"  ✓ Created {env_file} from .env.example")
        print("  ⚠  Edit .env to add your API keys")
    elif env_file.exists():
        print(f"  ✓ Already exists: {env_file}")
    else:
        print("  ⚠ No .env.example found, skipping")

    print("\n" + "=" * 60)
    print("SETUP COMPLETE!")
    print("=" * 60)
    print()
    print("Next steps:")
    print("  1. Edit .env to add your API keys")
    print("  2. Run: python src/python/main.py")
    print("  3. Run: cd src/node && npm start")
    print()
    print("  Or use the unified start script:")
    print("    python start.py")


if __name__ == "__main__":
    main()
