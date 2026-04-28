import asyncio
import os
import tempfile
import hashlib
from typing import Dict, List, Any
from ..core.config import settings
import subprocess
import json

class DockerExecutor:
    """Code execution service using Docker"""
    
    def __init__(self):
        self.max_concurrent = settings.MAX_CONCURRENT_EXECUTIONS
        self.timeout = settings.EXECUTION_TIMEOUT_SECONDS
        self.docker_image = "python:3.13-alpine"
        self.semaphore = asyncio.Semaphore(self.max_concurrent)
        self.cache = {}  # Simple memory cache
        
    async def execute(self, code: str, test_cases: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Execute code with test cases in Docker sandbox"""
        async with self.semaphore:
            # Check cache
            code_hash = hashlib.md5(code.encode()).hexdigest()
            cache_key = f"{code_hash}_{len(test_cases)}_{hash(str(test_cases))}"
            if cache_key in self.cache:
                return self.cache[cache_key]
            
            results = []
            all_passed = True
            
            for i, test_case in enumerate(test_cases):
                result = await self._execute_single(code, test_case, i)
                results.append(result)
                if not result["passed"]:
                    all_passed = False
            
            final_result = {
                "total": len(results),
                "passed": sum(r["passed"] for r in results),
                "all_passed": all_passed,
                "details": results
            }
            
            # Cache for 5 minutes
            self.cache[cache_key] = final_result
            return final_result
    
    async def _execute_single(self, code: str, test_case: Dict[str, Any], index: int) -> Dict[str, Any]:
        """Execute a single test case in Docker"""
        input_data = str(test_case.get("input", ""))
        expected_output = str(test_case.get("output", "")).strip()
        
        with tempfile.TemporaryDirectory() as tmpdir:
            # Write code to file
            script_path = os.path.join(tmpdir, "script.py")
            with open(script_path, "w") as f:
                f.write(code)
            
            # Write input to file
            input_path = os.path.join(tmpdir, "input.txt")
            with open(input_path, "w") as f:
                f.write(input_data)
            
            # Docker command
            docker_cmd = [
                "docker", "run", "--rm", "-i",
                "--network", "none",  # No network
                "--memory", "128m",   # Memory limit
                "--memory-swap", "256m",
                "--cpu-period", "100000",
                "--cpu-quota", "50000",  # 50% of one CPU
                "--pids-limit", "50",
                "--read-only",  # Read-only filesystem
                "-v", f"{tmpdir}:/code:ro",  # Mount code read-only
                "-w", "/code",
                self.docker_image,
                "python", "/code/script.py"
            ]
            
            try:
                proc = await asyncio.create_subprocess_exec(
                    *docker_cmd,
                    stdin=asyncio.subprocess.PIPE,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                )
                
                try:
                    stdout, stderr = await asyncio.wait_for(
                        proc.communicate(input=input_data.encode() if input_data else None),
                        timeout=self.timeout
                    )
                    actual_output = stdout.decode().strip()
                    error_output = stderr.decode().strip()
                    
                    if proc.returncode != 0:
                        return {
                            "index": index,
                            "input": test_case.get("input"),
                            "expected": expected_output,
                            "actual": error_output or actual_output,
                            "passed": False,
                            "error": "Runtime error",
                            "returncode": proc.returncode
                        }
                    
                    # Compare output
                    passed = actual_output == expected_output
                    
                    return {
                        "index": index,
                        "input": test_case.get("input"),
                        "expected": expected_output,
                        "actual": actual_output,
                        "passed": passed,
                        "error": None if passed else "Output mismatch"
                    }
                    
                except asyncio.TimeoutError:
                    proc.kill()
                    await proc.wait()
                    return {
                        "index": index,
                        "input": test_case.get("input"),
                        "expected": expected_output,
                        "actual": None,
                        "passed": False,
                        "error": "Timeout"
                    }
                    
            except Exception as e:
                return {
                    "index": index,
                    "input": test_case.get("input"),
                    "expected": expected_output,
                    "actual": None,
                    "passed": False,
                    "error": f"Execution error: {str(e)}"
                }
