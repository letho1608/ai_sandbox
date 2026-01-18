import sys
import os
import time
from typing import Dict, Any, List

# Add the SDK path to sys.path to ensure we can import it
# Assuming we are running from the root of the repo
sdk_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../sdk/python"))
if sdk_path not in sys.path:
    sys.path.append(sdk_path)

try:
    from agent_sandbox import Sandbox
except ImportError:
    print(f"WARNING: Could not import agent_sandbox from {sdk_path}. Mocking for now.")
    Sandbox = None

class SandboxClient:
    def __init__(self, base_url: str = "http://localhost:8080"):
        self.base_url = base_url
        if Sandbox:
            self.client = Sandbox(base_url=base_url)
            self.connected = True
        else:
            self.client = None
            self.connected = False

    def is_alive(self) -> bool:
        if not self.connected:
            return False
        try:
            # Simple check, maybe get version or list files
            self.client.sandbox.get_context()
            return True
        except Exception:
            return False

    def exec_command(self, command: str, timeout: int = 30) -> Dict[str, Any]:
        """
        Executes a shell command in the sandbox.
        """
        if not self.connected:
            return {"exit_code": -1, "stdout": "", "stderr": "Sandbox not connected"}

        print(f"[Sandbox] Executing: {command}")
        try:
            # The SDK might have different return structure, usually it returns a response object
            # Based on README: result.data.output
            result = self.client.shell.exec_command(command=command)
            # Normalize output
            output = result.data.output if hasattr(result, 'data') else str(result)
            exit_code = result.data.exit_code if hasattr(result.data, 'exit_code') else 0 # Assumption
            
            return {
                "exit_code": exit_code,
                "stdout": output,
                "stderr": "" # SDK might mix them
            }
        except Exception as e:
            return {
                "exit_code": 1,
                "stdout": "",
                "stderr": str(e)
            }

    def read_file(self, path: str) -> str:
        if not self.connected:
            return ""
        try:
            result = self.client.file.read_file(file=path)
            return result.data.content
        except Exception as e:
            return f"Error reading file: {e}"

    def write_file(self, path: str, content: str) -> bool:
        if not self.connected:
            return False
        try:
            self.client.file.write_file(file=path, content=content)
            return True
        except Exception as e:
            print(f"Error writing file: {e}")
            return False
    
    def reset(self):
        """
        Attempt to reset the sandbox state.
        For Docker, this implies we ideally restart the container, but here we might just clean up.
        """
        print("[Sandbox] Resetting state (Simulated)...")
        # In a real scenario, we might call an API endpoint to restart the sandbox
        # self.client.sandbox.restart() 
        pass
