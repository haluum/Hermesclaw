"""
HermesClaw - Memory System
TF-IDF semantic memory with importance scoring and decay
"""

import json
import math
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from pathlib import Path
from collections import Counter, defaultdict


class TFIDFIndex:
    """
    Simple TF-IDF index for semantic memory search.
    No external dependencies - pure Python math.
    """
    
    def __init__(self):
        self._documents: List[Dict] = []
        self._doc_freq: Counter = Counter()
        self._total_docs = 0
        self._idf_cache: Dict[str, float] = {}
        self._dirty = True
    
    def add_document(self, doc: Dict):
        """Add a document to the index"""
        doc_id = doc.get("id", len(self._documents))
        doc["_index_id"] = doc_id
        self._documents.append(doc)
        self._total_docs += 1
        
        # Update term frequencies
        text = self._normalize(doc.get("content", ""))
        terms = set(text.split())
        for term in terms:
            self._doc_freq[term] += 1
        
        self._dirty = True
    
    def _normalize(self, text: str) -> str:
        """Normalize text for indexing"""
        text = text.lower()
        text = re.sub(r'[^\w\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def _compute_idf(self):
        """Compute inverse document frequency for all terms"""
        if not self._dirty:
            return
        n = self._total_docs
        for term, df in self._doc_freq.items():
            self._idf_cache[term] = math.log((n + 1) / (df + 1)) + 1
        self._dirty = False
    
    def _tf(self, term: str, doc_text: str) -> float:
        """Term frequency with sublinear scaling"""
        count = doc_text.split().count(term)
        if count == 0:
            return 0
        return 1 + math.log(count)
    
    def _score_document(self, query_terms: List[str], doc: Dict) -> float:
        """Compute TF-IDF score for a document given query terms"""
        self._compute_idf()
        doc_text = self._normalize(doc.get("content", ""))
        score = 0.0
        
        for term in query_terms:
            tf = self._tf(term, doc_text)
            idf = self._idf_cache.get(term, 1.0)
            score += tf * idf
        
        # Apply importance boost
        importance = doc.get("importance", 1.0)
        score *= importance
        
        # Apply recency boost (logarithmic)
        if "timestamp" in doc:
            try:
                age_hours = (datetime.now() - datetime.fromisoformat(doc["timestamp"])).total_seconds() / 3600
                recency_boost = max(0.5, 2.0 / (1 + age_hours / 24))
                score *= recency_boost
            except Exception:
                pass
        
        return score
    
    def search(self, query: str, top_k: int = 10) -> List[Dict]:
        """Search documents by TF-IDF relevance"""
        if not self._documents or not query:
            return []
        
        query_terms = self._normalize(query).split()
        if not query_terms:
            return []
        
        scored = [(self._score_document(query_terms, doc), doc) for doc in self._documents]
        scored.sort(key=lambda x: -x[0])
        
        return [{
            **doc,
            "score": round(score, 4),
        } for score, doc in scored[:top_k] if score > 0]
    
    def get_stats(self) -> Dict:
        """Get index statistics"""
        return {
            "total_documents": self._total_docs,
            "unique_terms": len(self._doc_freq),
            "ready": self._total_docs > 0,
        }


class AgentMemory:
    """
    HermesClaw's memory system with:
    - TF-IDF semantic search
    - Importance scoring
    - Recency decay
    - Cross-platform memory isolation
    """
    
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self._memories: List[Dict] = []
        self._index = TFIDFIndex()
        self._max_memories = 10000
    
    async def load(self):
        """Load memories from disk and rebuild index"""
        mem_file = self.data_dir / "memories.json"
        if mem_file.exists():
            try:
                with open(mem_file) as f:
                    self._memories = json.load(f)
                # Rebuild index
                for m in self._memories:
                    self._index.add_document(m)
                print(f"  ✓ {len(self._memories)} memories loaded")
            except Exception as e:
                print(f"  ⚠ Memory load failed: {e}")
                self._memories = []
    
    async def save(self):
        """Save memories to disk"""
        mem_file = self.data_dir / "memories.json"
        try:
            # Trim oldest if over limit
            if len(self._memories) > self._max_memories:
                self._memories = self._memories[-self._max_memories:]
            with open(mem_file, "w") as f:
                json.dump(self._memories, f, indent=2)
        except Exception as e:
            print(f"  ⚠ Memory save failed: {e}")
    
    async def store(self, content: str, metadata: Dict = None, 
                    importance: float = 1.0) -> Dict:
        """
        Store a memory with metadata and importance score.
        Higher importance = more likely to be retrieved.
        """
        memory = {
            "id": len(self._memories),
            "content": content,
            "importance": importance,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {},
        }
        
        self._memories.append(memory)
        self._index.add_document(memory)
        
        # Auto-save every 10 memories
        if len(self._memories) % 10 == 0:
            await self.save()
        
        return memory
    
    async def log_interaction(self, platform: str, user_id: str, 
                              content: str, response: str = None):
        """Log a platform interaction to memory"""
        memory = await self.store(
            content=f"[{platform}] {user_id}: {content}",
            metadata={
                "type": "interaction",
                "platform": platform,
                "user_id": user_id,
                "response": response,
            },
            importance=1.5  # Interactions are more important
        )
        return memory
    
    async def search(self, query: str, top_k: int = 10, 
                     platform: str = None) -> List[Dict]:
        """
        Search memories with optional platform filter.
        Uses TF-IDF for semantic search (doesn't need exact match).
        """
        results = self._index.search(query, top_k=top_k * 2)
        
        # Apply platform filter
        if platform:
            results = [r for r in results if r.get("metadata", {}).get("platform") == platform]
        
        return results[:top_k]
    
    async def search_by_tag(self, tag: str, value: str, limit: int = 20) -> List[Dict]:
        """Search memories by metadata tag"""
        results = []
        for m in reversed(self._memories):  # Most recent first
            meta = m.get("metadata", {})
            if meta.get(tag) == value:
                results.append(m)
                if len(results) >= limit:
                    break
        return results
    
    async def get_recent(self, limit: int = 20) -> List[Dict]:
        """Get most recent memories"""
        return list(reversed(self._memories[-limit:]))
    
    async def summarize(self, query: str = None, platform: str = None) -> str:
        """Generate a summary of relevant memories"""
        if query:
            results = await self.search(query, top_k=5, platform=platform)
        else:
            results = await self.get_recent(limit=5)
        
        if not results:
            return "No memories found."
        
        lines = []
        for m in results:
            ts = m.get("timestamp", "")[:19]
            content = m.get("content", "")[:100]
            score = m.get("score", "")
            score_str = f" [score:{score}]" if score else ""
            lines.append(f"  • {ts} | {content}{score_str}")
        
        return "\n".join(lines)
    
    def get_stats(self) -> Dict:
        """Get memory system statistics"""
        return {
            "total_memories": len(self._memories),
            "index_ready": len(self._memories) > 0,
            "index_terms": self._index.get_stats().get("unique_terms", 0),
            "storage_path": str(self.data_dir / "memories.json"),
        }
