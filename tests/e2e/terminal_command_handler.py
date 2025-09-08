"""
Terminal Command Handler with Timeout and Retry Logic

Provides robust command execution with proper timeout handling,
retry mechanisms, and cleanup for E2E testing environment.
"""

import subprocess
import time
import logging
from typing import Dict, Any, Optional, Tuple
from pathlib import Path
import psutil


class TerminalCommandHandler:
    """Handle terminal commands with timeout and retry logic."""
    
    def __init__(self, default_timeout: int = 30, max_retries: int = 3):
        """Initialize command handler with configuration."""
        self.default_timeout = default_timeout
        self.max_retries = max_retries
        self.logger = logging.getLogger(__name__)
        
    def execute_command_with_retry(
        self, 
        command: str, 
        cwd: Optional[Path] = None,
        timeout: Optional[int] = None,
        retries: Optional[int] = None
    ) -> Dict[str, Any]:
        """Execute command with retry logic and timeout handling."""
        timeout = timeout or self.default_timeout
        retries = retries or self.max_retries
        
        for attempt in range(retries):
            try:
                self.logger.info(f"Executing command (attempt {attempt + 1}/{retries}): {command}")
                result = self._execute_single_command(command, cwd, timeout)
                
                if result["success"]:
                    return result
                    
                # If command failed, wait before retry
                if attempt < retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff
                    self.logger.warning(f"Command failed, retrying in {wait_time}s...")
                    time.sleep(wait_time)
                    
            except Exception as e:
                self.logger.error(f"Command execution error (attempt {attempt + 1}): {e}")
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)
                    
        return {
            "success": False,
            "returncode": -1,
            "stdout": "",
            "stderr": f"Command failed after {retries} attempts",
            "execution_time": 0,
            "timeout_occurred": False
        }
    
    def _execute_single_command(
        self, 
        command: str, 
        cwd: Optional[Path] = None,
        timeout: int = 30
    ) -> Dict[str, Any]:
        """Execute a single command with timeout handling."""
        start_time = time.time()
        timeout_occurred = False
        
        try:
            # Use progressive timeout strategy
            progressive_timeouts = [5, 15, timeout]
            
            for i, current_timeout in enumerate(progressive_timeouts):
                try:
                    # Start process with proper configuration
                    process = subprocess.Popen(
                        command,
                        shell=True,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        cwd=cwd,
                        text=True,
                        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if hasattr(subprocess, 'CREATE_NEW_PROCESS_GROUP') else 0
                    )
                    
                    # Wait for completion with timeout
                    stdout, stderr = process.communicate(timeout=current_timeout)
                    
                    execution_time = time.time() - start_time
                    
                    return {
                        "success": process.returncode == 0,
                        "returncode": process.returncode,
                        "stdout": stdout,
                        "stderr": stderr,
                        "execution_time": execution_time,
                        "timeout_occurred": False
                    }
                    
                except subprocess.TimeoutExpired:
                    if i < len(progressive_timeouts) - 1:
                        # Continue to next timeout level
                        continue
                    else:
                        # Final timeout - terminate process
                        timeout_occurred = True
                        self._terminate_process_tree(process)
                        break
                        
        except Exception as e:
            self.logger.error(f"Unexpected error in command execution: {e}")
            
        execution_time = time.time() - start_time
        return {
            "success": False,
            "returncode": -1,
            "stdout": "",
            "stderr": "Command timed out or failed",
            "execution_time": execution_time,
            "timeout_occurred": timeout_occurred
        }
    
    def _terminate_process_tree(self, process: subprocess.Popen):
        """Terminate process and all child processes."""
        try:
            # Get process tree
            parent = psutil.Process(process.pid)
            children = parent.children(recursive=True)
            
            # Terminate children first
            for child in children:
                try:
                    child.terminate()
                except psutil.NoSuchProcess:
                    pass
            
            # Terminate parent
            parent.terminate()
            
            # Wait for processes to terminate
            gone, alive = psutil.wait_procs(children + [parent], timeout=3)
            
            # Force kill if still alive
            for proc in alive:
                try:
                    proc.kill()
                except psutil.NoSuchProcess:
                    pass
                    
        except Exception as e:
            self.logger.error(f"Error terminating process tree: {e}")
            # Fallback to basic termination
            try:
                process.terminate()
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                process.kill()
    
    def test_server_health(
        self, 
        url: str = "http://127.0.0.1:8000/health", 
        timeout: int = 5,
        retries: int = 3
    ) -> Dict[str, Any]:
        """Test server health with retry logic."""
        import requests
        
        for attempt in range(retries):
            try:
                response = requests.get(url, timeout=timeout)
                if response.status_code == 200:
                    return {
                        "success": True,
                        "status_code": response.status_code,
                        "response": response.json() if response.content else {},
                        "attempt": attempt + 1
                    }
            except requests.exceptions.RequestException as e:
                self.logger.warning(f"Health check failed (attempt {attempt + 1}): {e}")
                if attempt < retries - 1:
                    time.sleep(1)
        
        return {
            "success": False,
            "status_code": 0,
            "response": {},
            "attempt": retries
        }
    
    def start_server_with_timeout(
        self, 
        command: str, 
        health_url: str = "http://127.0.0.1:8000/health",
        startup_timeout: int = 45
    ) -> Tuple[subprocess.Popen, bool]:
        """Start server with health check and timeout."""
        try:
            # Start server process
            process = subprocess.Popen(
                command,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=Path.cwd(),
                text=True,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if hasattr(subprocess, 'CREATE_NEW_PROCESS_GROUP') else 0
            )
            
            # Wait for server to be ready
            start_time = time.time()
            last_progress_time = start_time
            
            while time.time() - start_time < startup_timeout:
                elapsed = time.time() - start_time
                
                # Check if process is still running
                if process.poll() is not None:
                    stdout, stderr = process.communicate()
                    self.logger.error(f"Server process exited: {stdout}\n{stderr}")
                    return process, False
                
                # Show progress every 5 seconds
                if elapsed - (last_progress_time - start_time) >= 5:
                    self.logger.info(f"Server initialization in progress... {elapsed:.1f}s/{startup_timeout}s")
                    last_progress_time = time.time()
                
                # Test health endpoint with progressive timeouts
                if elapsed < 10:
                    # Quick checks for early startup
                    health_result = self.test_server_health(health_url, timeout=1, retries=1)
                else:
                    # More thorough checks after initial setup
                    health_result = self.test_server_health(health_url, timeout=3, retries=1)
                
                if health_result["success"]:
                    self.logger.info(f"Server started successfully after {elapsed:.1f}s")
                    return process, True
                
                # Adaptive sleep - shorter early on, longer as we wait
                sleep_time = 0.5 if elapsed < 10 else 1
                time.sleep(sleep_time)
            
            # Timeout reached
            self.logger.error(f"Server failed to start within {startup_timeout}s")
            self._terminate_process_tree(process)
            return process, False
            
        except Exception as e:
            self.logger.error(f"Failed to start server: {e}")
            return None, False
    
    def cleanup_processes(self, name_pattern: str = "python"):
        """Clean up processes matching pattern."""
        try:
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                if name_pattern.lower() in proc.info['name'].lower():
                    cmdline = ' '.join(proc.info['cmdline']) if proc.info['cmdline'] else ''
                    if 'uvicorn' in cmdline or 'fastapi' in cmdline:
                        try:
                            proc.terminate()
                            proc.wait(timeout=3)
                            self.logger.info(f"Terminated process {proc.info['pid']}: {cmdline[:100]}")
                        except (psutil.NoSuchProcess, psutil.TimeoutExpired):
                            try:
                                proc.kill()
                            except psutil.NoSuchProcess:
                                pass
        except Exception as e:
            self.logger.error(f"Error cleaning up processes: {e}")


# Global instance for convenience
terminal_handler = TerminalCommandHandler()
