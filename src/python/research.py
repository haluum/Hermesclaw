"""
HermesClaw - Autonomous Web Research Pipeline
Search → Fetch → Extract → Synthesize → Store
"""

import asyncio
import json
import re
import hashlib
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path
from urllib.parse import urlparse


class WebResearch:
    """
    Built-in web research capability.
    No external API keys needed - uses direct HTTP requests.
    Falls back gracefully when sources are unavailable.
    """
    
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir / "research"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self._cache_dir = self.data_dir / "cache"
        self._cache_dir.mkdir(exist_ok=True)
        self._session = None
    
    async def _ensure_session(self):
        """Create HTTP session lazily"""
        if self._session is None:
            try:
                import httpx
                self._session = httpx.AsyncClient(
                    timeout=15.0,
                    follow_redirects=True,
                    headers={
                        "User-Agent": "HermesClaw/1.0 (Research Agent)",
                        "Accept": "text/html,application/json,*/*",
                    }
                )
            except ImportError:
                self._session = "unavailable"
        return self._session
    
    def _cache_key(self, url: str) -> str:
        return hashlib.sha256(url.encode()).hexdigest()[:16]
    
    def _get_cached(self, url: str) -> Optional[Dict]:
        """Get cached page content"""
        cache_file = self._cache_dir / f"{self._cache_key(url)}.json"
        if cache_file.exists():
            try:
                with open(cache_file) as f:
                    data = json.load(f)
                    # Cache valid for 1 hour
                    age = datetime.now() - datetime.fromisoformat(data.get("cached_at", "2000-01-01"))
                    if age.total_seconds() < 3600:
                        return data
            except Exception:
                pass
        return None
    
    def _set_cached(self, url: str, data: Dict):
        """Cache page content"""
        try:
            data["cached_at"] = datetime.now().isoformat()
            cache_file = self._cache_dir / f"{self._cache_key(url)}.json"
            with open(cache_file, "w") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass
    
    async def fetch_page(self, url: str) -> Dict:
        """
        Fetch and extract content from a URL.
        Returns title, text content, and metadata.
        """
        # Check cache first
        cached = self._get_cached(url)
        if cached:
            return {**cached, "cached": True}
        
        session = await self._ensure_session()
        if session == "unavailable":
            # Fallback - use web_fetch via API if available
            return {
                "url": url,
                "title": url,
                "content": f"[Cannot fetch {url} - HTTP client not available]",
                "success": False,
                "cached": False,
                "error": "HTTPX not installed"
            }
        
        try:
            resp = await session.get(url)
            resp.raise_for_status()
            
            html = resp.text
            
            # Basic extraction (no BeautifulSoup dependency)
            title = ""
            title_match = re.search(r'<title[^>]*>([^<]+)</title>', html, re.IGNORECASE)
            if title_match:
                title = title_match.group(1).strip()
            
            # Extract text content (strip HTML tags)
            text = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL | re.IGNORECASE)
            text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL | re.IGNORECASE)
            text = re.sub(r'<[^>]+>', ' ', text)
            text = re.sub(r'\s+', ' ', text).strip()
            
            # Truncate to manageable size
            if len(text) > 50000:
                text = text[:50000] + "... [truncated]"
            
            result = {
                "url": url,
                "title": title or url,
                "content": text[:10000],  # Keep first 10K chars
                "length": len(text),
                "success": True,
                "cached": False,
            }
            
            self._set_cached(url, result)
            return result
            
        except Exception as e:
            return {
                "url": url,
                "title": url,
                "content": f"[Fetch failed: {e}]",
                "success": False,
                "error": str(e),
                "cached": False,
            }
    
    async def search_web(self, query: str, max_results: int = 5) -> List[Dict]:
        """
        Search the web using DuckDuckGo (no API key needed).
        Falls back gracefully.
        """
        try:
            # Use DuckDuckGo's lite endpoint (no API key required)
            import urllib.parse
            session = await self._ensure_session()
            if session == "unavailable":
                return self._mock_search(query)
            
            encoded = urllib.parse.quote(query)
            url = f"https://html.duckduckgo.com/html/?q={encoded}"
            
            resp = await session.get(url)
            html = resp.text
            
            # Extract results
            results = []
            # Match result links and snippets
            pattern = r'<a[^>]*class="result__a"[^>]*href="([^"]*)"[^>]*>(.*?)</a>'
            matches = re.findall(pattern, html, re.DOTALL)
            
            snippet_pattern = r'<a[^>]*class="result__snippet"[^>]*>(.*?)</a>'
            snippets = re.findall(snippet_pattern, html, re.DOTALL)
            
            for i, (href, title) in enumerate(matches[:max_results]):
                title_text = re.sub(r'<[^>]+>', '', title).strip()
                snippet_text = ""
                if i < len(snippets):
                    snippet_text = re.sub(r'<[^>]+>', '', snippets[i]).strip()
                
                results.append({
                    "title": title_text,
                    "url": href,
                    "snippet": snippet_text,
                })
            
            return results if results else self._mock_search(query)
            
        except Exception as e:
            return self._mock_search(query)
    
    def _mock_search(self, query: str) -> List[Dict]:
        """Mock search when web is unavailable"""
        return [{
            "title": f"Search for: {query}",
            "url": f"https://duckduckgo.com/?q={query.replace(' ', '+')}",
            "snippet": f"Web search is unavailable in this environment. "
                       f"Install httpx and ensure internet access for live search. "
                       f"Query: {query}",
        }]
    
    async def research_topic(self, query: str) -> Dict:
        """
        Full research pipeline:
        1. Search the web for the topic
        2. Fetch top results
        3. Extract key information
        4. Synthesize summary
        """
        # Step 1: Search
        search_results = await self.search_web(query)
        
        # Step 2: Fetch top results (limit to 3 to be reasonable)
        fetched = []
        for result in search_results[:3]:
            page = await self.fetch_page(result["url"])
            fetched.append(page)
        
        # Step 3: Extract key info
        key_points = []
        sources = []
        for page in fetched:
            if page.get("success"):
                sources.append({"title": page.get("title", ""), "url": page.get("url", "")})
                # Extract first meaningful sentences
                content = page.get("content", "")
                sentences = re.split(r'[.!?]+', content)
                meaningful = [s.strip() for s in sentences if len(s.strip()) > 30][:3]
                key_points.extend(meaningful)
        
        # Step 4: Synthesize
        result = {
            "query": query,
            "summary": f"Researched: {query}. Found {len(search_results)} results. "
                       f"Fetched {len(fetched)} pages.",
            "sources": sources[:5],
            "key_points": key_points[:10],
            "search_results": search_results,
            "timestamp": datetime.now().isoformat(),
        }
        
        # Cache the research
        research_file = self.data_dir / f"research_{self._cache_key(query)}.json"
        with open(research_file, "w") as f:
            json.dump(result, f, indent=2)
        
        return result
    
    def get_research_history(self, limit: int = 10) -> List[Dict]:
        """Get recent research history"""
        files = sorted(self.data_dir.glob("research_*.json"), key=lambda f: f.stat().st_mtime, reverse=True)
        history = []
        for f in files[:limit]:
            try:
                with open(f) as fh:
                    data = json.load(fh)
                    history.append({
                        "query": data.get("query"),
                        "sources": len(data.get("sources", [])),
                        "timestamp": data.get("timestamp"),
                    })
            except Exception:
                pass
        return history
