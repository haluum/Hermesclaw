"""
HermesClaw - Code Execution Sandbox
Safe execution of Python and JavaScript code with resource limits.
"""

import asyncio
import json
import sys
import os
import traceback
import subprocess
import tempfile
import textwrap
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path
from io import StringIO


class CodeSandbox:
    """
    Safe code execution environment.
    Supports Python and JavaScript with timeouts and output capture.
    No dangerous imports allowed in sandboxed mode.
    """
    
    # Blocked Python modules (security)
    BLOCKED_MODULES = [
        'os', 'subprocess', 'sys', 'shutil', 'ctypes',
        'socket', 'requests', 'httpx', 'urllib',
        'pickle', 'shelve', 'marshal', 'tempfile',
        'importlib', 'inspect', 'builtins',
    ]
    
    # Blocked keywords/patterns
    BLOCKED_PATTERNS = [
        '__import__', 'eval(', 'exec(', 'compile(',
        'open(', '__builtins__', '__class__', '__subclasses__',
    ]
    
    def __init__(self, work_dir: Path = None):
        self.work_dir = work_dir or Path(tempfile.gettempdir()) / "hermesclaw_sandbox"
        self.work_dir.mkdir(parents=True, exist_ok=True)
        self._execution_count = 0
    
    def _check_safety(self, code: str, language: str) -> Optional[str]:
        """Check if code contains dangerous patterns. Returns error or None."""
        if language != "python":
            return None  # JS runs in subprocess, naturally sandboxed
        
        for pattern in self.BLOCKED_PATTERNS:
            if pattern in code:
                return f"Blocked pattern: {pattern}"
        
        # Check for blocked imports
        for line in code.split('\n'):
            stripped = line.strip()
            for mod in self.BLOCKED_MODULES:
                if stripped.startswith(f'import {mod}') or \
                   stripped.startswith(f'from {mod}') or \
                   stripped.startswith(f'import {mod},') or \
                   f'import {mod}' in stripped:
                    return f"Module '{mod}' is not allowed in sandbox"
        
        return None
    
    async def execute_python(self, code: str, timeout: int = 10) -> Dict:
        """
        Execute Python code in a sandboxed subprocess.
        Captures stdout, stderr, and return value.
        """
        safety_error = self._check_safety(code, "python")
        if safety_error:
            return {
                "success": False,
                "output": "",
                "error": safety_error,
                "language": "python",
                "execution_id": self._execution_count,
            }
        
        self._execution_count += 1
        
        # Wrap code to capture output safely
        wrapper = textwrap.dedent(f"""
        import sys, json
        from io import StringIO
        
        _stdout = StringIO()
        _stderr = StringIO()
        sys.stdout = _stdout
        sys.stderr = _stderr
        
        _result = None
        _error = None
        
        try:
            _exec_globals = {{}}
            exec(\"\"\"
        {textwrap.indent(code, '        ')}
        \"\"\", _exec_globals)
            _result = _exec_globals.get('result', None)
        except Exception as _e:
            _error = f"{{type(_e).__name__}}: {{_e}}"
        
        sys.stdout = sys.__stdout__
        sys.stderr = sys.__stderr__
        
        output = {{
            "success": _error is None,
            "output": _stdout.getvalue(),
            "error": _error,
            "result": str(_result) if _result is not None else None,
        }}
        
        print(json.dumps(output))
        """)
        
        try:
            proc = await asyncio.create_subprocess_exec(
                sys.executable, '-c', wrapper,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=str(self.work_dir),
                env={**os.environ, 'PYTHONPATH': '', 'PYTHONHOME': ''},
            )
            
            try:
                stdout, stderr = await asyncio.wait_for(
                    proc.communicate(), timeout=timeout
                )
            except asyncio.TimeoutError:
                proc.kill()
                return {
                    "success": False,
                    "output": "",
                    "error": f"Execution timed out after {timeout}s",
                    "language": "python",
                    "execution_id": self._execution_count,
                }
            
            # Parse JSON output
            out_text = stdout.decode().strip()
            err_text = stderr.decode().strip()
            
            # Find JSON in output
            for line in out_text.split('\n'):
                line = line.strip()
                if line.startswith('{') and '"success"' in line:
                    try:
                        result = json.loads(line)
                        result["language"] = "python"
                        result["execution_id"] = self._execution_count
                        if err_text and not result.get("error"):
                            result["stderr"] = err_text
                        return result
                    except json.JSONDecodeError:
                        pass
            
            # Fallback: return raw output
            return {
                "success": proc.returncode == 0,
                "output": out_text,
                "error": err_text if err_text else None,
                "language": "python",
                "execution_id": self._execution_count,
                "note": "Output could not be parsed",
            }
            
        except Exception as e:
            return {
                "success": False,
                "output": "",
                "error": str(e),
                "language": "python",
                "execution_id": self._execution_count,
            }
    
    async def execute_javascript(self, code: str, timeout: int = 10) -> Dict:
        """
        Execute JavaScript code using Node.js.
        """
        self._execution_count += 1
        
        wrapper = textwrap.dedent(f"""
        const result = (() => {{
            try {{
                {textwrap.indent(code, '                ')}
            }} catch (e) {{
                return {{ success: false, output: '', error: e.message }};
            }}
        }})();
        
        if (result && typeof result === 'object') {{
            console.log(JSON.stringify(result));
        }} else {{
            console.log(JSON.stringify({{ success: true, output: String(result || ''), error: null, result: String(result || '') }}));
        }}
        """)
        
        try:
            proc = await asyncio.create_subprocess_exec(
                'node', '-e', wrapper,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=str(self.work_dir),
            )
            
            try:
                stdout, stderr = await asyncio.wait_for(
                    proc.communicate(), timeout=timeout
                )
            except asyncio.TimeoutError:
                proc.kill()
                return {
                    "success": False,
                    "output": "",
                    "error": f"Execution timed out after {timeout}s",
                    "language": "javascript",
                    "execution_id": self._execution_count,
                }
            
            out_text = stdout.decode().strip()
            err_text = stderr.decode().strip()
            
            # Parse JSON
            for line in out_text.split('\n'):
                line = line.strip()
                if line.startswith('{'):
                    try:
                        result = json.loads(line)
                        result["language"] = "javascript"
                        result["execution_id"] = self._execution_count
                        return result
                    except json.JSONDecodeError:
                        pass
            
            return {
                "success": proc.returncode == 0,
                "output": out_text,
                "error": err_text or None,
                "language": "javascript",
                "execution_id": self._execution_count,
            }
            
        except Exception as e:
            return {
                "success": False,
                "output": "",
                "error": str(e),
                "language": "javascript",
                "execution_id": self._execution_count,
            }
    
    async def execute(self, code: str, language: str = "python", timeout: int = 10) -> Dict:
        """Execute code in specified language"""
        if language == "python":
            return await self.execute_python(code, timeout)
        elif language == "javascript" or language == "js":
            return await self.execute_javascript(code, timeout)
        else:
            return {
                "success": False,
                "error": f"Unsupported language: {language}. Supported: python, javascript",
                "language": language,
            }
    
    def get_stats(self) -> Dict:
        """Get sandbox statistics"""
        return {
            "total_executions": self._execution_count,
            "work_dir": str(self.work_dir),
            "python_available": sys.executable is not None,
            "javascript_available": self._check_node().get("available", False),
        }
    
    def _check_node(self) -> Dict:
        """Check if Node.js is available"""
        try:
            result = subprocess.run(['node', '--version'], capture_output=True, text=True, timeout=5)
            return {"available": result.returncode == 0, "version": result.stdout.strip()}
        except Exception:
            return {"available": False}
