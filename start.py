#!/usr/bin/env python3
"""
HermesClaw - Unified Start Script
Starts both Python Agent and Node.js Gateway
"""

import subprocess
import sys
import os
import signal
import time
from pathlib import Path

class HermesClawStarter:
    def __init__(self):
        self.python_process = None
        self.node_process = None
        self.running = True
        
    def start(self):
        print("=" * 60)
        print("HERMESCLAW - Starting Unified System")
        print("=" * 60)
        
        # Setup signal handlers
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
        print(f"  - REST API: http://localhost:8080/api")
        print(f"  - WebSocket: ws://localhost:18789")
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
                [sys.executable, "src/python/main.py"],
                cwd=os.getcwd(),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            print("  ✓ Python Agent started (PID: {})".format(self.python_process.pid))
            time.sleep(2)  # Give it time to start
        except Exception as e:
            print(f"  ✗ Failed to start Python Agent: {e}")
    
    def start_node_gateway(self):
        try:
            self.node_process = subprocess.Popen(
                ["npm", "start"],
                cwd=os.path.join(os.getcwd(), "src/node"),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            print("  ✓ Node.js Gateway started (PID: {})".format(self.node_process.pid))
            time.sleep(2)  # Give it time to start
        except Exception as e:
            print(f"  ✗ Failed to start Node.js Gateway: {e}")
    
    def check_processes(self):
        # Check if processes are still running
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
            self.python_process.terminate()
            self.python_process.wait(timeout=5)
        
        if self.node_process:
            print("  Stopping Node.js Gateway...")
            self.node_process.terminate()
            self.node_process.wait(timeout=5)
        
        print("\n✓ HermesClaw stopped successfully")
        sys.exit(0)

if __name__ == "__main__":
    starter = HermesClawStarter()
    starter.start()
