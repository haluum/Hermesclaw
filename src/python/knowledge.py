"""
HermesClaw - Knowledge Base
Document ingestion, indexing, and semantic search.
No external dependencies - uses TF-IDF for search.
"""

import json
import re
import hashlib
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path
from collections import Counter
import math


class KnowledgeBase:
    """
    Document knowledge base with file ingestion and search.
    Supports: .md, .txt, .json, .csv, .log files
    """
    
    SUPPORTED_EXTENSIONS = {'.md', '.txt', '.json', '.csv', '.log', '.yaml', '.yml', '.toml', '.ini', '.cfg'}
    
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir / "knowledge"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self._index_dir = self.data_dir / "index"
        self._index_dir.mkdir(exist_ok=True)
        self._documents: List[Dict] = []
        self._rebuild_index()
    
    def _rebuild_index(self):
        """Load all indexed documents"""
        index_file = self._index_dir / "documents.json"
        if index_file.exists():
            try:
                with open(index_file) as f:
                    self._documents = json.load(f)
            except Exception:
                self._documents = []
    
    def _save_index(self):
        """Save document index"""
        try:
            index_file = self._index_dir / "documents.json"
            with open(index_file, "w") as f:
                json.dump(self._documents, f, indent=2)
        except Exception:
            pass
    
    def ingest_file(self, file_path: str) -> Dict:
        """Ingest a single file into the knowledge base"""
        path = Path(file_path)
        if not path.exists():
            return {"success": False, "error": f"File not found: {file_path}"}
        
        ext = path.suffix.lower()
        if ext not in self.SUPPORTED_EXTENSIONS:
            return {"success": False, "error": f"Unsupported file type: {ext}"}
        
        # Generate document ID from file hash
        file_hash = hashlib.sha256(path.read_bytes()).hexdigest()[:16]
        
        # Check if already ingested
        existing = [d for d in self._documents if d.get("id") == file_hash]
        if existing:
            return {"success": True, "note": "Already ingested", "id": file_hash, "document": existing[0]}
        
        try:
            content = path.read_text(encoding='utf-8', errors='replace')
        except Exception:
            try:
                content = path.read_text(encoding='latin-1')
            except Exception as e:
                return {"success": False, "error": f"Cannot read file: {e}"}
        
        doc = {
            "id": file_hash,
            "filename": path.name,
            "path": str(path.absolute()),
            "extension": ext,
            "size": len(content),
            "lines": content.count('\n') + 1,
            "content": content[:50000],  # Truncate very large files
            "ingested_at": datetime.now().isoformat(),
            "tags": self._extract_tags(content),
            "word_count": len(content.split()),
        }
        
        self._documents.append(doc)
        self._save_index()
        
        return {"success": True, "id": file_hash, "document": doc}
    
    def ingest_directory(self, directory: str, recursive: bool = True) -> Dict:
        """Ingest all supported files from a directory"""
        base = Path(directory)
        if not base.exists() or not base.is_dir():
            return {"success": False, "error": f"Directory not found: {directory}"}
        
        results = {"success": True, "ingested": [], "failed": [], "total": 0}
        
        pattern = "**/*" if recursive else "*"
        for f in sorted(base.glob(pattern)):
            if f.is_file() and f.suffix.lower() in self.SUPPORTED_EXTENSIONS:
                result = self.ingest_file(str(f))
                results["total"] += 1
                if result["success"]:
                    results["ingested"].append(f.name)
                else:
                    results["failed"].append({"file": f.name, "error": result.get("error")})
        
        return results
    
    def ingest_text(self, name: str, content: str, tags: List[str] = None) -> Dict:
        """Ingest raw text as a knowledge document"""
        doc_id = hashlib.sha256(content.encode()).hexdigest()[:16]
        
        doc = {
            "id": doc_id,
            "filename": name,
            "path": f"memory://{name}",
            "extension": ".txt",
            "size": len(content),
            "lines": content.count('\n') + 1,
            "content": content[:50000],
            "ingested_at": datetime.now().isoformat(),
            "tags": tags or [],
            "word_count": len(content.split()),
            "source": "inline",
        }
        
        self._documents.append(doc)
        self._save_index()
        
        return {"success": True, "id": doc_id, "document": doc}
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """Search documents by keyword relevance"""
        if not self._documents or not query:
            return []
        
        query_terms = query.lower().split()
        scored = []
        
        for doc in self._documents:
            content_lower = doc.get("content", "").lower()
            score = 0
            
            for term in query_terms:
                count = content_lower.count(term)
                if count > 0:
                    # TF-IDF-like scoring
                    tf = 1 + math.log(count)
                    idf = math.log((len(self._documents) + 1) / 1) if count > 0 else 0
                    score += tf * idf
                
                # Check tags
                for tag in doc.get("tags", []):
                    if term in tag.lower():
                        score += 2
            
            if score > 0:
                # Recency boost
                try:
                    age_days = (datetime.now() - datetime.fromisoformat(doc["ingested_at"])).days
                    recency = max(0.5, 1.0 / (1 + age_days / 30))
                    score *= recency
                except Exception:
                    pass
                
                scored.append((score, doc))
        
        scored.sort(key=lambda x: -x[0])
        
        return [{
            "id": doc["id"],
            "filename": doc.get("filename"),
            "score": round(s, 4),
            "size": doc.get("size"),
            "tags": doc.get("tags", []),
            "snippet": doc.get("content", "")[:300] + "...",
            "ingested_at": doc.get("ingested_at"),
        } for s, doc in scored[:top_k]]
    
    def _extract_tags(self, content: str) -> List[str]:
        """Extract potential tags from content"""
        # Look for markdown headers, #tags, and common patterns
        tags = set()
        
        # Markdown headers as tags
        headers = re.findall(r'^#+\s+(.+)$', content, re.MULTILINE)
        for h in headers:
            tags.add(h.strip().lower()[:30])
        
        # Hash tags
        hashtags = re.findall(r'#(\w+)', content)
        for t in hashtags:
            tags.add(t.lower()[:30])
        
        # Keywords (capitalized words that appear frequently)
        words = re.findall(r'\b[A-Z][a-z]{3,}\b', content)
        word_counts = Counter(words)
        for word, count in word_counts.most_common(10):
            if count >= 3:
                tags.add(word.lower())
        
        return list(tags)[:20]  # Max 20 tags
    
    def list_documents(self) -> List[Dict]:
        """List all ingested documents"""
        return [{
            "id": d["id"],
            "filename": d.get("filename"),
            "size": d.get("size"),
            "lines": d.get("lines"),
            "tags": d.get("tags", []),
            "ingested_at": d.get("ingested_at"),
        } for d in self._documents]
    
    def get_document(self, doc_id: str) -> Optional[Dict]:
        """Get a document by ID"""
        for d in self._documents:
            if d["id"] == doc_id:
                return d
        return None
    
    def delete_document(self, doc_id: str) -> bool:
        """Delete a document from the knowledge base"""
        for i, d in enumerate(self._documents):
            if d["id"] == doc_id:
                self._documents.pop(i)
                self._save_index()
                return True
        return False
    
    def get_stats(self) -> Dict:
        """Get knowledge base statistics"""
        return {
            "total_documents": len(self._documents),
            "total_size": sum(d.get("size", 0) for d in self._documents),
            "file_types": list(set(d.get("extension", "") for d in self._documents)),
            "supported_types": list(self.SUPPORTED_EXTENSIONS),
        }
