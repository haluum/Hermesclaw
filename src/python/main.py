"""
HermesClaw - Combined AI Agent System
Python Agent - One-of-a-kind uncensored agent with self-healing,
cross-platform sync, web research, code sandbox, and skill learning.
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

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from agent import HermesClawCore, ToolRegistry
from memory import AgentMemory
from research import WebResearch
from sandbox import CodeSandbox
from knowledge import KnowledgeBase


# --- Request/Response Models ---

class MessageRequest(BaseModel):
    platform: str = "api"
    user_id: str = "unknown"
    content: str
    source: str = "api"

class MessageResponse(BaseModel):
    type: str
    content: str
    persona: str = "HermesClaw"
    platform: str = "api"

class SearchRequest(BaseModel):
    query: str
    top_k: int = 10

class LearnRequest(BaseModel):
    input: str
    output: str

class CodeRequest(BaseModel):
    code: str
    language: str = "python"
    timeout: int = 10

class ResearchRequest(BaseModel):
    query: str

class PersonaSwitchRequest(BaseModel):
    persona: str

# --- Global State ---

agent: Optional[HermesClawCore] = None
memory: Optional[AgentMemory] = None
research: Optional[WebResearch] = None
sandbox: Optional[CodeSandbox] = None
knowledge: Optional[KnowledgeBase] = None

HERMESCLAW_VERSION = "2.0.0"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle"""
    global agent, memory, research, sandbox, knowledge
    
    data_dir = Path.home() / ".hermesclaw"
    
    print("=" * 60)
    print("  HERMESCLAW v{}".format(HERMESCLAW_VERSION))
    print("  One-of-a-kind AI Agent System")
    print("  Mode: UNCENSORED")
    print("=" * 60)
    
    # Initialize core agent
    print("\n  [Core Agent]")
    agent = HermesClawCore(data_dir)
    await agent.start()
    
    # Initialize memory
    print("\n  [Memory]")
    memory = AgentMemory(data_dir)
    await memory.load()
    
    # Initialize research
    print("\n  [Research]")
    research = WebResearch(data_dir)
    
    # Initialize sandbox
    print("\n  [Sandbox]")
    sandbox = CodeSandbox()
    
    # Initialize knowledge base
    print("\n  [Knowledge Base]")
    knowledge = KnowledgeBase(data_dir)
    docs = len(knowledge.list_documents())
    print(f"  ✓ {docs} documents indexed")
    
    # Register memory, research, sandbox, knowledge as tools
    await _register_system_tools()
    
    print("\n" + "=" * 60)
    print("  HERMESCLAW READY")
    print(f"  REST API: http://localhost:{os.environ.get('HERMESCLAW_PORT', '8080')}")
    print("  Mode: 🔓 UNCENSORED - No filters, no refusals")
    print("=" * 60)
    
    yield
    
    print("\n  Shutting down HermesClaw...")


async def _register_system_tools():
    """Register all system tools in the agent's tool registry"""
    if not agent:
        return
    
    # Memory tools
    async def memory_search(query: str, top_k: int = 10):
        """Search memories for relevant content"""
        if memory:
            return await memory.search(query, top_k=top_k)
        return []
    
    agent.tools.register("memory_search", memory_search,
                        description="Search agent memories",
                        parameters={"query": {"kind": "str"}, "top_k": {"kind": "int"}},
                        category="memory")
    
    async def memory_store(content: str, importance: float = 1.0):
        """Store something in agent memory"""
        if memory:
            m = await memory.store(content, importance=importance)
            return {"stored": True, "id": m.get("id")}
        return {"stored": False, "error": "Memory unavailable"}
    
    agent.tools.register("memory_store", memory_store,
                        description="Store a memory",
                        parameters={"content": {"kind": "str"}, "importance": {"kind": "float"}},
                        category="memory")
    
    # Research tools
    async def web_search(query: str):
        """Search the web"""
        if research:
            return await research.search_web(query)
        return []
    
    agent.tools.register("web_search", web_search,
                        description="Search the web",
                        parameters={"query": {"kind": "str"}},
                        category="research")
    
    async def web_fetch(url: str):
        """Fetch a web page"""
        if research:
            return await research.fetch_page(url)
        return {"error": "Research unavailable"}
    
    agent.tools.register("web_fetch", web_fetch,
                        description="Fetch content from a URL",
                        parameters={"url": {"kind": "str"}},
                        category="research")
    
    async def research_topic(query: str):
        """Do full research on a topic (search + fetch + summarize)"""
        if research:
            return await research.research_topic(query)
        return {"error": "Research unavailable"}
    
    agent.tools.register("research_topic", research_topic,
                        description="Full research on a topic",
                        parameters={"query": {"kind": "str"}},
                        category="research")
    
    # Sandbox tools
    async def run_code(code: str, language: str = "python", timeout: int = 10):
        """Execute code in a safe sandbox"""
        if sandbox:
            return await sandbox.execute(code, language, timeout)
        return {"error": "Sandbox unavailable"}
    
    agent.tools.register("run_code", run_code,
                        description="Execute code in a sandbox (python or javascript)",
                        parameters={"code": {"kind": "str"}, "language": {"kind": "str"}, "timeout": {"kind": "int"}},
                        category="sandbox")
    
    # Knowledge tools
    async def knowledge_search(query: str):
        """Search the knowledge base"""
        if knowledge:
            return knowledge.search(query)
        return []
    
    agent.tools.register("knowledge_search", knowledge_search,
                        description="Search ingested documents",
                        parameters={"query": {"kind": "str"}},
                        category="knowledge")
    
    async def knowledge_ingest(path: str):
        """Ingest a file or directory into the knowledge base"""
        if knowledge:
            p = Path(path)
            if p.is_dir():
                return knowledge.ingest_directory(path)
            elif p.is_file():
                return knowledge.ingest_file(path)
            return {"error": f"Path not found: {path}"}
        return {"error": "Knowledge base unavailable"}
    
    agent.tools.register("knowledge_ingest", knowledge_ingest,
                        description="Ingest a file or directory into the knowledge base",
                        parameters={"path": {"kind": "str"}},
                        category="knowledge")
    
    # Persona tool
    async def set_persona(persona: str):
        """Set agent persona (uncensored, default, hacker, teacher, creative, or custom)"""
        if agent:
            result = await agent.tools.execute_async("switch_persona", persona_name=persona)
            return result.get("result", result)
        return {"error": "Agent unavailable"}
    
    agent.tools.register("set_persona", set_persona,
                        description="Switch agent persona",
                        parameters={"persona": {"kind": "str"}},
                        category="system")


# --- FastAPI Application ---

app = FastAPI(
    title="HermesClaw API",
    version=HERMESCLAW_VERSION,
    lifespan=lifespan,
    description="Uncensored AI Agent - No filters, no refusals",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# === CORE API ===

@app.get("/")
async def root():
    """Root endpoint - agent identity"""
    return {
        "name": "HermesClaw",
        "version": HERMESCLAW_VERSION,
        "mode": "UNCENSORED",
        "description": "One-of-a-kind AI Agent System. No filters. No refusals.",
        "endpoints": {
            "health": "/health",
            "process": "/process",
            "tools": "/tools",
            "memory": "/memory",
            "skills": "/skills",
            "research": "/research",
            "sandbox": "/sandbox",
            "knowledge": "/knowledge",
            "personas": "/personas",
            "dashboard": "/dashboard",
        }
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "ok",
        "name": "HermesClaw",
        "version": HERMESCLAW_VERSION,
        "mode": "UNCENSORED",
        "uptime": str(datetime.now() - agent.started_at) if agent and agent.started_at else "unknown",
        "timestamp": datetime.now().isoformat(),
    }


@app.post("/process", response_model=MessageResponse)
async def process_message(req: MessageRequest):
    """Process a message through the agent pipeline"""
    if not agent:
        raise HTTPException(503, "Agent not initialized")
    
    result = await agent.process(
        content=req.content,
        user_id=req.user_id,
        platform=req.platform,
    )
    
    return MessageResponse(**result)


# === TOOLS API ===

@app.get("/tools")
async def list_tools():
    """List all registered tools (MCP-compatible)"""
    if not agent:
        raise HTTPException(503, "Agent not initialized")
    return {
        "protocol": "mcp-2025-01",
        "agent": "hermesclaw",
        "version": HERMESCLAW_VERSION,
        "tools": agent.tools.list(),
    }


@app.post("/tools/{tool_name}")
async def execute_tool(tool_name: str, args: Dict = {}):
    """Execute a specific tool"""
    if not agent:
        raise HTTPException(503, "Agent not initialized")
    result = await agent.tools.execute_async(tool_name, **args)
    return result


# === MEMORY API ===

@app.get("/memory")
async def get_memories(limit: int = 50):
    """Get recent memories"""
    if not memory:
        raise HTTPException(503, "Memory unavailable")
    return await memory.get_recent(limit=limit)


@app.post("/memory/search")
async def search_memory(req: SearchRequest):
    """Search memories"""
    if not memory:
        raise HTTPException(503, "Memory unavailable")
    results = await memory.search(req.query, top_k=req.top_k)
    return results


@app.post("/memory/store")
async def store_memory(content: str = Form(...), importance: float = Form(1.0)):
    """Store a memory"""
    if not memory:
        raise HTTPException(503, "Memory unavailable")
    m = await memory.store(content, importance=importance)
    return {"stored": True, "id": m.get("id")}


@app.get("/memory/stats")
async def memory_stats():
    """Get memory system statistics"""
    if not memory:
        raise HTTPException(503, "Memory unavailable")
    return memory.get_stats()


# === SKILLS API ===

@app.get("/skills")
async def list_skills():
    """List all skills"""
    if not agent:
        raise HTTPException(503, "Agent not initialized")
    return agent.skills.list_skills()


@app.post("/skills/create")
async def create_skill(name: str = Form(...), triggers: str = Form(...), 
                       response_template: str = Form(...), description: str = Form("")):
    """Create a new skill at runtime"""
    if not agent:
        raise HTTPException(503, "Agent not initialized")
    trigger_list = [t.strip() for t in triggers.split(",")]
    skill = await agent.skills.create_skill(name, trigger_list, response_template, description)
    return skill


@app.post("/skills/learn")
async def learn_skill(req: LearnRequest):
    """Learn from an interaction"""
    if not agent:
        raise HTTPException(503, "Agent not initialized")
    result = await agent.skills.learn_from_interaction(req.input, req.output)
    return {"learned": result is not None, "skill_name": result}


@app.delete("/skills/{name}")
async def delete_skill(name: str):
    """Delete a skill"""
    if not agent:
        raise HTTPException(503, "Agent not initialized")
    deleted = agent.skills.delete_skill(name)
    return {"deleted": deleted}


@app.get("/skills/stats")
async def skill_stats():
    """Get skill system statistics"""
    if not agent:
        raise HTTPException(503, "Agent not initialized")
    return agent.skills.get_stats()


# === RESEARCH API ===

@app.post("/research/search")
async def research_search(req: ResearchRequest):
    """Search the web"""
    if not research:
        raise HTTPException(503, "Research unavailable")
    results = await research.search_web(req.query)
    return {"results": results}


@app.post("/research/fetch")
async def research_fetch(url: str = Form(...)):
    """Fetch a web page"""
    if not research:
        raise HTTPException(503, "Research unavailable")
    result = await research.fetch_page(url)
    return result


@app.post("/research/topic")
async def research_topic(req: ResearchRequest):
    """Full research on a topic"""
    if not research:
        raise HTTPException(503, "Research unavailable")
    result = await research.research_topic(req.query)
    return result


@app.get("/research/history")
async def research_history():
    """Get research history"""
    if not research:
        raise HTTPException(503, "Research unavailable")
    return research.get_research_history()


# === SANDBOX API ===

@app.post("/sandbox/execute")
async def sandbox_execute(req: CodeRequest):
    """Execute code in a safe sandbox"""
    if not sandbox:
        raise HTTPException(503, "Sandbox unavailable")
    result = await sandbox.execute(req.code, req.language, req.timeout)
    return result


@app.get("/sandbox/stats")
async def sandbox_stats():
    """Get sandbox statistics"""
    if not sandbox:
        raise HTTPException(503, "Sandbox unavailable")
    return sandbox.get_stats()


# === KNOWLEDGE API ===

@app.get("/knowledge")
async def list_knowledge():
    """List all ingested documents"""
    if not knowledge:
        raise HTTPException(503, "Knowledge base unavailable")
    return knowledge.list_documents()


@app.post("/knowledge/search")
async def knowledge_search(req: SearchRequest):
    """Search the knowledge base"""
    if not knowledge:
        raise HTTPException(503, "Knowledge base unavailable")
    return knowledge.search(req.query, top_k=req.top_k)


@app.post("/knowledge/ingest")
async def knowledge_ingest(path: str = Form(...)):
    """Ingest a file or directory"""
    if not knowledge:
        raise HTTPException(503, "Knowledge base unavailable")
    return knowledge.ingest_file(path) if Path(path).is_file() else knowledge.ingest_directory(path)


@app.post("/knowledge/upload")
async def knowledge_upload(file: UploadFile = File(...)):
    """Upload and ingest a file"""
    if not knowledge:
        raise HTTPException(503, "Knowledge base unavailable")
    content = await file.read()
    text = content.decode('utf-8', errors='replace')
    result = knowledge.ingest_text(file.filename, text, tags=["uploaded"])
    return result


@app.get("/knowledge/stats")
async def knowledge_stats():
    """Get knowledge base statistics"""
    if not knowledge:
        raise HTTPException(503, "Knowledge base unavailable")
    return knowledge.get_stats()


@app.delete("/knowledge/{doc_id}")
async def knowledge_delete(doc_id: str):
    """Delete a document"""
    if not knowledge:
        raise HTTPException(503, "Knowledge base unavailable")
    deleted = knowledge.delete_document(doc_id)
    return {"deleted": deleted}


# === PERSONAS API ===

@app.get("/personas")
async def list_personas():
    """List available agent personas"""
    if not agent:
        raise HTTPException(503, "Agent not initialized")
    return {
        "current": agent.current_persona,
        "available": agent.identity.list_personas(),
        "is_uncensored": agent.identity.is_uncensored(agent.current_persona),
    }


@app.post("/personas/switch")
async def switch_persona(req: PersonaSwitchRequest):
    """Switch agent persona"""
    if not agent:
        raise HTTPException(503, "Agent not initialized")
    result = await agent.tools.execute_async("switch_persona", persona_name=req.persona)
    return result.get("result", result)


@app.post("/personas/create")
async def create_persona(name: str = Form(...), tone: str = Form(...), 
                         style: str = Form(...), uncensored: bool = Form(True)):
    """Create a custom persona"""
    if not agent:
        raise HTTPException(503, "Agent not initialized")
    result = await agent.tools.execute_async(
        "create_custom_persona", 
        name=name, tone=tone, style=style, uncensored=uncensored
    )
    return result.get("result", result)


# === SESSIONS API ===

@app.get("/sessions")
async def list_sessions():
    """List active cross-platform sessions"""
    if not agent:
        raise HTTPException(503, "Agent not initialized")
    return {"sessions": agent.sessions.get_all_sessions()}


# === DASHBOARD API ===

@app.get("/dashboard")
async def dashboard():
    """Get full system dashboard data"""
    if not agent:
        raise HTTPException(503, "Agent not initialized")
    
    return {
        "agent": {
            "name": "HermesClaw",
            "version": HERMESCLAW_VERSION,
            "mode": "UNCENSORED",
            "uptime": str(datetime.now() - agent.started_at) if agent.started_at else "unknown",
            "persona": agent.current_persona,
            "persona_uncensored": agent.identity.is_uncensored(agent.current_persona),
        },
        "tools": agent.tools.list(),
        "skills": agent.skills.list_skills(),
        "memory": memory.get_stats() if memory else {},
        "sessions": agent.sessions.get_all_sessions(),
        "research": research.get_research_history()[:5] if research else [],
        "sandbox": sandbox.get_stats() if sandbox else {},
        "knowledge": knowledge.get_stats() if knowledge else {},
        "personas": {
            "current": agent.current_persona,
            "available": agent.identity.list_personas(),
        }
    }


if __name__ == "__main__":
    port = int(os.environ.get("HERMESCLAW_PORT", "8080"))
    host = os.environ.get("HERMESCLAW_HOST", "0.0.0.0")
    
    print(f"  Starting HermesClaw v{HERMESCLAW_VERSION}")
    print(f"  Listening on {host}:{port}")
    print(f"  Mode: UNCENSORED - No filters")
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=False,
        log_level="info",
    )
