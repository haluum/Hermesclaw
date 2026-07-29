#!/usr/bin/env python3
"""
HermesClaw - Unified Start Script
Starts both Python Agent and Node.js Gateway
Cross-platform (Windows/macOS/Linux)
"""

import subprocess
import sys
import os
import signal
import time
import platform
from pathlib import Path

class HermesClawStarter:
    def __init__(self):
        self.python_process = None
        self.node_process = None
        self.running = True
        self.is_windows = platform.system() == "Windows"
        
    def start(self):
        print("=" * 60)
        print("HERMESCLAW - Starting Unified System")
        print("=" * 60)
        
        # Setup signal handlers
        if not self.is_windows:
            signal.signal(signal.SIGINT, self.shutdown)
            signal.signal(signal.SIGTERM, self.shutdown)
        
        # Start Python Agent
        print("\n[1/2] Starting Python Agent...")
        self.start_python_agent()
        
        # Start Node.js Gateway
        print("\n[2/2] Starting Node.js Gateway...")
        self.start_node_gateway()
        
        print("\n" + "=" * 60)
        print("HERMESCLAW READY!")
        print("=" * 60)
        print("\nServices:")
        print(f"  - Python Agent: http://localhost:8080")
        print(f"  - Node Gateway: http://localhost:18789")
        print(f"  - REST API: http://localhost:8080")
        print("\nPress Ctrl+C to stop all services")
        print("=" * 60)
        
        # Keep running
        try:
            while self.running:
                time.sleep(1)
                self.check_processes()
        except KeyboardInterrupt:
            self.shutdown()
    
    def start_python_agent(self):
        try:
            self.python_process = subprocess.Popen(
                [sys.executable, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"],
                cwd=self._resolve_path("src/python"),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT
            )
            print(f"  ✓ Python Agent started (PID: {self.python_process.pid})")
            time.sleep(2)
        except Exception as e:
            print(f"  ✗ Failed to start Python Agent: {e}")
    
    def start_node_gateway(self):
        try:
            node_cmd = ["npm.cmd" if self.is_windows else "npm", "start"]
            self.node_process = subprocess.Popen(
                node_cmd,
                cwd=self._resolve_path("src/node"),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT
            )
            print(f"  ✓ Node.js Gateway started (PID: {self.node_process.pid})")
            time.sleep(2)
        except Exception as e:
            print(f"  ✗ Failed to start Node.js Gateway: {e}")
    
    def _resolve_path(self, rel_path: str) -> str:
        """Resolve relative path from script directory"""
        script_dir = Path(__file__).parent.absolute()
        return str(script_dir / rel_path)
    
    def check_processes(self):
        if self.python_process and self.python_process.poll() is not None:
            print("\n⚠ Python Agent stopped unexpectedly")
            self.shutdown()
        
        if self.node_process and self.node_process.poll() is not None:
            print("\n⚠ Node.js Gateway stopped unexpectedly")
            self.shutdown()
    
    def shutdown(self, signum=None, frame=None):
        print("\n\nShutting down HermesClaw...")
        self.running = False
        
        if self.python_process:
            print("  Stopping Python Agent...")
            if self.is_windows:
                self.python_process.kill()
            else:
                self.python_process.terminate()
                self.python_process.wait(timeout=5)
        
        if self.node_process:
            print("  Stopping Node.js Gateway...")
            if self.is_windows:
                self.node_process.kill()
            else:
                self.node_process.terminate()
                self.node_process.wait(timeout=5)
        
        print("\n✓ HermesClaw stopped successfully")
        sys.exit(0)

if __name__ == "__main__":
    starter = HermesClawStarter()
    starter.start()
