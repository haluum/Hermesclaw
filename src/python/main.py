#!/usr/bin/env python3
"""
HermesClaw - Combined AI Agent System
Python Agent Core - Combines Hermes Intelligence with OpenClaw Capabilities
"""

import asyncio
import json
import os
import sys
import uvicorn
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

class HermesClawAgent:
    """
    Unified AI Agent combining:
    - Hermes: Learning, memory, skills, intelligence
    - OpenClaw: Gateway, plugins, platform adapters
    """
    
    def __init__(self, config_path: str = None):
        self.config = self._load_config(config_path)
        self.memory = AgentMemory()
        self.skills = SkillManager()
        self.gateway = None  # Node.js gateway connection
        self.plugins = PluginManager()
        self.tools = ToolExecutor()
        
    def _load_config(self, config_path: str) -> Dict:
        """Load configuration from file or defaults"""
        default_config = {
            'name': 'HermesClaw',
            'version': '1.0.0',
            'python_agent': {
                'model': 'deepseek-v4-flash-free',
                'memory_enabled': True,
                'skills_enabled': True,
                'learning_enabled': True
            },
            'node_gateway': {
                'port': 18789,
                'host': 'localhost',
                'plugins': ['telegram', 'discord', 'slack']
            },
            'unified_api': {
                'rest_port': 8080,
                'websocket_port': 8081
            }
        }
        
        if config_path and os.path.exists(config_path):
            with open(config_path, 'r') as f:
                user_config = json.load(f)
                default_config.update(user_config)
        
        return default_config
    
    async def start(self):
        """Start the HermesClaw system"""
        print("=" * 60)
        print("HERMESCLAW - Combined AI Agent System")
        print("=" * 60)
        
        # Initialize components
        await self._init_python_agent()
        await self._init_node_gateway()
        await self._init_plugins()
        await self._init_tools()
        
        # Start services
        await self._start_gateway()
        await self._start_api_server()
        
        print("\n✓ HermesClaw started successfully!")
        print(f"  - Python Agent: Ready")
        print(f"  - Node Gateway: Port {self.config['node_gateway']['port']}")
        print(f"  - REST API: Port {self.config['unified_api']['rest_port']}")
        print(f"  - WebSocket: Port {self.config['unified_api']['websocket_port']}")
        
    async def _init_python_agent(self):
        """Initialize Python agent components"""
        print("\n[1/5] Initializing Python Agent...")
        
        # Load memory
        await self.memory.load()
        print("  ✓ Memory loaded")
        
        # Load skills
        await self.skills.load_all()
        print("  ✓ Skills loaded")
        
        # Initialize learning system
        if self.config['python_agent']['learning_enabled']:
            self.learning = LearningSystem(self.memory, self.skills)
            print("  ✓ Learning system ready")
    
    async def _init_node_gateway(self):
        """Initialize Node.js gateway connection"""
        print("\n[2/5] Initializing Node Gateway...")
        
        try:
            # Check if OpenClaw gateway is running
            result = subprocess.run(
                ['openclaw', 'status'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if 'running' in result.stdout.lower():
                self.gateway = OpenClawGateway(
                    self.config['node_gateway']['host'],
                    self.config['node_gateway']['port']
                )
                print("  ✓ Connected to OpenClaw gateway")
            else:
                print("  ⚠ OpenClaw gateway not running (standalone mode)")
                self.gateway = None
        except Exception as e:
            print(f"  ⚠ Gateway connection failed: {e}")
            self.gateway = None
    
    async def _init_plugins(self):
        """Initialize plugin system"""
        print("\n[3/5] Initializing Plugins...")
        
        await self.plugins.load_all()
        print(f"  ✓ {len(self.plugins.plugins)} plugins loaded")
    
    async def _init_tools(self):
        """Initialize tool executor"""
        print("\n[4/5] Initializing Tools...")
        
        await self.tools.load_all()
        print(f"  ✓ {len(self.tools.tools)} tools available")
    
    async def _start_gateway(self):
        """Start the unified gateway"""
        print("\n[5/5] Starting Gateway...")
        
        # Start Node.js gateway if available
        if self.gateway:
            await self.gateway.start()
            print("  ✓ Gateway started")
        else:
            print("  ⚠ Running in standalone mode")
    
    async def _start_api_server(self):
        """Start the unified API server"""
        # FastAPI server starts via uvicorn in main(), not here
        pass
    
    async def process_message(self, message: Dict) -> Dict:
        """Process incoming message from any platform"""
        
        # Extract message details
        platform = message.get('platform', 'unknown')
        user_id = message.get('user_id', 'unknown')
        content = message.get('content', '')
        
        # Log to memory
        await self.memory.log_interaction(platform, user_id, content)
        
        # Check for skills
        skill = self.skills.match(content)
        if skill:
            result = await skill.execute(content, message)
            return {
                'type': 'skill_response',
                'content': result,
                'skill': skill.name
            }
        
        # Check for tools
        tool = self.tools.match(content)
        if tool:
            result = await tool.execute(content, message)
            return {
                'type': 'tool_response',
                'content': result,
                'tool': tool.name
            }
        
        # Use AI model for response
        response = await self._generate_response(content, message)
        
        # Learn from interaction
        if self.config['python_agent']['learning_enabled']:
            await self.learning.learn_from_interaction(content, response)
        
        return {
            'type': 'ai_response',
            'content': response,
            'platform': platform
        }
    
    async def _generate_response(self, content: str, context: Dict) -> str:
        """Generate AI response"""
        
        # Get relevant memories
        memories = await self.memory.search(content)
        
        # Get relevant skills
        skills = self.skills.get_relevant(content)
        
        # Build prompt
        prompt = self._build_prompt(content, memories, skills, context)
        
        # Call AI model (would use actual model API)
        response = f"Processing: {content}"
        
        return response
    
    def _build_prompt(self, content: str, memories: List, skills: List, context: Dict) -> str:
        """Build prompt for AI model"""
        
        prompt = f"""You are HermesClaw, a unified AI agent.

User message: {content}

Platform: {context.get('platform', 'unknown')}
User: {context.get('user_id', 'unknown')}

Relevant memories:
{json.dumps(memories[:3], indent=2) if memories else 'None'}

Relevant skills:
{[s.name for s in skills[:3]] if skills else 'None'}

Respond helpfully and concisely."""
        
        return prompt


class AgentMemory:
    """Memory system from Hermes"""
    
    def __init__(self):
        self.memories = []
        self.index = None
    
    async def load(self):
        """Load memories from storage"""
        memory_file = Path.home() / '.hermesclaw' / 'memory.json'
        if memory_file.exists():
            with open(memory_file, 'r') as f:
                self.memories = json.load(f)
    
    async def save(self):
        """Save memories to storage"""
        memory_file = Path.home() / '.hermesclaw' / 'memory.json'
        memory_file.parent.mkdir(exist_ok=True)
        with open(memory_file, 'w') as f:
            json.dump(self.memories, f, indent=2)
    
    async def log_interaction(self, platform: str, user_id: str, content: str):
        """Log an interaction to memory"""
        memory = {
            'timestamp': datetime.now().isoformat(),
            'platform': platform,
            'user_id': user_id,
            'content': content
        }
        self.memories.append(memory)
        await self.save()
    
    async def search(self, query: str, limit: int = 5) -> List:
        """Search memories for relevant content"""
        # Simple keyword search (would use vector search in production)
        results = []
        for memory in self.memories:
            if query.lower() in memory.get('content', '').lower():
                results.append(memory)
        return results[:limit]


class SkillManager:
    """Skill system from Hermes"""
    
    def __init__(self):
        self.skills = []
        self.skills_dir = Path.home() / '.hermesclaw' / 'skills'
    
    async def load_all(self):
        """Load all skills"""
        if self.skills_dir.exists():
            for skill_file in self.skills_dir.glob('*.json'):
                with open(skill_file, 'r') as f:
                    skill_data = json.load(f)
                    self.skills.append(Skill(skill_data))
    
    def match(self, content: str) -> Optional['Skill']:
        """Find matching skill for content"""
        for skill in self.skills:
            if skill.matches(content):
                return skill
        return None
    
    def get_relevant(self, content: str) -> List['Skill']:
        """Get relevant skills for content"""
        relevant = []
        for skill in self.skills:
            if skill.is_relevant(content):
                relevant.append(skill)
        return relevant


class Skill:
    """Individual skill"""
    
    def __init__(self, data: Dict):
        self.name = data.get('name', 'unknown')
        self.description = data.get('description', '')
        self.triggers = data.get('triggers', [])
        self.action = data.get('action', None)
    
    def matches(self, content: str) -> bool:
        """Check if skill matches content"""
        for trigger in self.triggers:
            if trigger.lower() in content.lower():
                return True
        return False
    
    def is_relevant(self, content: str) -> bool:
        """Check if skill is relevant to content"""
        # More lenient matching
        words = content.lower().split()
        for trigger in self.triggers:
            for word in words:
                if word in trigger.lower():
                    return True
        return False
    
    async def execute(self, content: str, context: Dict) -> str:
        """Execute skill action"""
        if self.action:
            return await self.action(content, context)
        return f"Skill {self.name} executed"


class PluginManager:
    """Plugin system from OpenClaw"""
    
    def __init__(self):
        self.plugins = {}
    
    async def load_all(self):
        """Load all plugins"""
        # Would load from plugins directory
        pass


class ToolExecutor:
    """Tool execution system"""
    
    def __init__(self):
        self.tools = {}
    
    async def load_all(self):
        """Load all tools"""
        # Would load built-in tools
        pass
    
    def match(self, content: str) -> Optional[Any]:
        """Find matching tool"""
        return None


class LearningSystem:
    """Learning system from Hermes"""
    
    def __init__(self, memory: AgentMemory, skills: SkillManager):
        self.memory = memory
        self.skills = skills
    
    async def learn_from_interaction(self, input_content: str, output_content: str):
        """Learn from an interaction"""
        # Analyze interaction for learning opportunities
        # Would create new skills or update existing ones
        pass


class OpenClawGateway:
    """OpenClaw gateway connection"""
    
    def __init__(self, host: str, port: int):
        self.host = host
        self.port = port
        self.connected = False
    
    async def start(self):
        """Start gateway connection"""
        # Would connect to OpenClaw gateway
        self.connected = True
    
    async def send_message(self, platform: str, user_id: str, content: str):
        """Send message through gateway"""
        if self.connected:
            # Would send through OpenClaw
            pass


# --- FastAPI Application ---

class MessageRequest(BaseModel):
    platform: str = "api"
    user_id: str = "unknown"
    content: str
    source: str = "api"

class MessageResponse(BaseModel):
    type: str
    content: str
    platform: str

class SearchRequest(BaseModel):
    query: str

class LearnRequest(BaseModel):
    input: str
    output: str

# Global agent instance (set during startup)
agent: Optional[HermesClawAgent] = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle"""
    global agent
    agent = HermesClawAgent()
    await agent.start()
    yield
    print("\nShutting down HermesClaw...")

app = FastAPI(
    title="HermesClaw API",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "name": "HermesClaw",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    }


@app.get("/skills", response_model=List[Dict])
async def get_skills():
    if not agent:
        raise HTTPException(503, "Agent not initialized")
    return [{"name": s.name, "description": s.description, "triggers": s.triggers} for s in agent.skills.skills]


@app.post("/skills/learn")
async def learn_skill(req: LearnRequest):
    if not agent:
        raise HTTPException(503, "Agent not initialized")
    if agent.config.get('python_agent', {}).get('learning_enabled'):
        await agent.learning.learn_from_interaction(req.input, req.output)
        return {"status": "learned", "input": req.input, "output": req.output}
    return {"status": "learning_disabled"}


@app.post("/process", response_model=MessageResponse)
async def process_message(req: MessageRequest):
    if not agent:
        raise HTTPException(503, "Agent not initialized")
    result = await agent.process_message(req.model_dump())
    return MessageResponse(**result)


@app.get("/memory")
async def get_memories():
    if not agent:
        raise HTTPException(503, "Agent not initialized")
    return agent.memory.memories[-50:]  # last 50


@app.post("/memory/search")
async def search_memory(req: SearchRequest):
    if not agent:
        raise HTTPException(503, "Agent not initialized")
    results = await agent.memory.search(req.query)
    return results


@app.get("/plugins")
async def get_plugins():
    if not agent:
        raise HTTPException(503, "Agent not initialized")
    return list(agent.plugins.plugins.keys())


@app.get("/tools")
async def get_tools():
    if not agent:
        raise HTTPException(503, "Agent not initialized")
    return list(agent.tools.tools.keys())


if __name__ == "__main__":
    port = int(os.environ.get("PYTHON_AGENT_PORT", "8080"))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=False)
