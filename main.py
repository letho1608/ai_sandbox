import json
import os
import sys
import subprocess
import time
import shutil
import socket
import urllib.request
import urllib.error

from agent.utils.colors import Colors

# Ubuntu-style prompt helper
def log(msg, type="INFO"):
    prompt = f"{Colors.USER_HOST}gemini@sandbox{Colors.RESET}:{Colors.PATH}~/setup{Colors.RESET}$"
    
    if type == "ERROR":
        print(f"{prompt} {Colors.FAIL}{msg}{Colors.RESET}")
    elif type == "WARN":
        print(f"{prompt} {Colors.WARNING}{msg}{Colors.RESET}")
    elif type == "SUCCESS":
        print(f"{prompt} {Colors.GREEN}{msg}{Colors.RESET}")
    elif type == "INPUT":
        # Inputs handled differently usually, but for consistency:
        print(f"{prompt} {Colors.CYAN}{msg}{Colors.RESET}")
    else: # INFO
        print(f"{prompt} {msg}")

def run_command(command, check=True, cwd=None, capture=False):
    """Run a shell command."""
    try:
        if capture:
            result = subprocess.run(command, check=check, shell=True, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if not check and result.returncode != 0:
                return False
            return result.stdout.strip()
        else:
            result = subprocess.run(command, check=check, shell=True, cwd=cwd)
            if not check and result.returncode != 0:
                return False
            return True
    except subprocess.CalledProcessError as e:
        if check:
            log(f"Command failed: {e}", "ERROR")
        return False

def launch_docker():
    """Attempt to launch Docker Desktop on Windows."""
    log("Attempting to launch Docker Desktop...", "INFO")
    
    # Common paths for Docker Desktop
    possible_paths = [
        r"C:\Program Files\Docker\Docker\Docker Desktop.exe",
        r"C:\Program Files (x86)\Docker\Docker\Docker Desktop.exe",
    ]
    
    docker_exe = None
    for path in possible_paths:
        if os.path.exists(path):
            docker_exe = path
            break
            
    if docker_exe:
        log(f"Found: {docker_exe}", "INFO")
        try:
            subprocess.Popen([docker_exe])
            log("Launcher started. Waiting for Docker Daemon...", "INFO")
            
            # Poll for readiness
            for i in range(60): # Wait up to 120s
                print(f"\r{Colors.BLUE}[WAIT]{Colors.RESET} Waiting... ({i*2}s)", end="", flush=True)
                if run_command("docker info", check=False, capture=True) is not False: 
                     print() # Newline
                     log("Docker is UP!", "SUCCESS")
                     return True
                time.sleep(2)
            log("Docker launched but didn't become ready in time.", "ERROR")
            return False
            
        except Exception as e:
            log(f"Failed to launch: {e}", "ERROR")
            return False
    else:
        log("could not find 'Docker Desktop.exe' in standard locations.", "ERROR")
        log("Please open Docker Desktop manually.", "WARN")
        return False


def check_requirements():
    log("Checking Environment...", "INFO")
    log(f"Python: {sys.version.split()[0]}", "SUCCESS")
    
    if shutil.which("docker") is None:
        log("Docker not found! Please install Docker Desktop.", "ERROR")
        sys.exit(1)
    else:
        if run_command("docker info", check=False, capture=False) is False:
             log("Docker is installed but NOT running.", "WARN")
             if sys.platform == "win32":
                 if not launch_docker():
                     sys.exit(1)
             else:
                 log("Please start your Docker Daemon.", "ERROR")
                 sys.exit(1)
        else:
             log("Docker: Found & Running", "SUCCESS")

def install_deps():
    log("Installing Dependencies...", "INFO")
    req_file = os.path.join("agent", "requirements.txt")
    if os.path.exists(req_file):
        cmd = f'"{sys.executable}" -m pip install -r "{req_file}"'
        if not run_command(cmd):
            log("Failed to install requirements.", "ERROR")
            sys.exit(1)
    else:
        log(f"Requirements file not found at {req_file}", "WARN")

def wait_for_sandbox(url="http://localhost:8080/v1/sandbox", timeout=60):
    log("Waiting for Sandbox API to be ready...", "INFO")
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            with urllib.request.urlopen(url, timeout=2) as response:
                if response.status == 200:
                    print()
                    log("Sandbox is UP and READY!", "SUCCESS")
                    return True
        except (urllib.error.URLError, socket.timeout, ConnectionResetError):
            pass
        except Exception:
            pass
        
        try:
            with socket.create_connection(("localhost", 8080), timeout=1):
                pass
        except:
             pass

        time.sleep(2)
        print(".", end="", flush=True)
    
    log("Sandbox failed to start within timeout.", "ERROR")
    return False

def start_docker():
    log("Starting Sandbox Container...", "INFO")
    cmd = "docker-compose up -d"
    
    success = run_command(cmd, check=False)
    if not success:
        log("docker-compose failed, trying 'docker compose'...", "WARN")
        if not run_command("docker compose up -d", check=False):
             log("Failed to start Docker Sandbox.", "ERROR")
             log("Make sure Docker Desktop is running.", "WARN")
             sys.exit(1)
    
    containers = run_command("docker ps --format '{{.Names}}'", capture=True)
    
    if not containers or "aio-sandbox" not in containers:
        log("Container 'aio-sandbox' not found. Checking logs...", "WARN")
        run_command("docker logs aio-sandbox", check=False)
        sys.exit(1)
    
    if not wait_for_sandbox():
        log("Check docker logs for details: docker logs aio-sandbox", "ERROR")
        sys.exit(1)

def load_env_file():
    """Load environment variables from .env file."""
    env_vars = {}
    if os.path.exists(".env"):
        with open(".env", "r") as f:
            for line in f:
                if "=" in line:
                    key, value = line.strip().split("=", 1)
                    env_vars[key] = value
    return env_vars

def save_to_env(key, value):
    """Save a key-value pair to .env file."""
    env_vars = load_env_file()
    env_vars[key] = value
    with open(".env", "w") as f:
        for k, v in env_vars.items():
            f.write(f"{k}={v}\n")



from agent.memory.memory import Memory

MISSION_DATA_FILE = "data/agent_data.json"

def run_agent():
    log("Initializing Agent...", "INFO")
    
    # Load from .env first
    env_file_vars = load_env_file()
    api_key = os.environ.get("GEMINI_API_KEY") or env_file_vars.get("GEMINI_API_KEY")
    
    if not api_key:
        print(f"{Colors.USER_HOST}gemini@sandbox{Colors.RESET}:{Colors.PATH}~/setup{Colors.RESET}$ ", end="")
        api_key = input("Enter your Gemini API Key: ").strip()
        if not api_key:
            log("API Key is required!", "ERROR")
            sys.exit(1)
        save_to_env("GEMINI_API_KEY", api_key)
        log("API Key saved to .env file.", "SUCCESS")
    else:
        log("API Key loaded from .env/environment.", "SUCCESS")
    
    # Model selection
    default_model = "gemini-2.5-flash"
    current_model = os.environ.get("GEMINI_MODEL") or env_file_vars.get("GEMINI_MODEL") or default_model
    
    env = os.environ.copy()
    env["GEMINI_API_KEY"] = api_key
    env["GEMINI_MODEL"] = current_model
    
    sdk_path = os.path.abspath(os.path.join("sdk", "python"))
    current_pythonpath = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = f"{sdk_path};{current_pythonpath}" if sys.platform == "win32" else f"{sdk_path}:{current_pythonpath}"

    print(f"\n{Colors.HEADER}--- MISSION CONTROL ---{Colors.RESET}")
    
    # Use Memory class for history
    memory = Memory()
    memory.load(MISSION_DATA_FILE)
    history = memory.user_goals

    default_goal = "Check python version and create hello.txt"
    
    print(f"{Colors.BLUE}Available Missions:{Colors.RESET}")
    print(f"  {Colors.GREEN}0.{Colors.RESET} [NEW MISSION]")
    
    for idx, h_goal in enumerate(history):
        print(f"  {Colors.GREEN}{idx+1}.{Colors.RESET} {h_goal}")
        
    print(f"\n{Colors.USER_HOST}gemini@sandbox{Colors.RESET}:{Colors.PATH}~/mission{Colors.RESET}$ Select (0-{len(history)}) or type custom goal: ", end="")
    user_input = input().strip()
    
    goal = ""
    
    if user_input.isdigit():
        idx = int(user_input)
        if idx == 0:
            print(f"{Colors.USER_HOST}gemini@sandbox{Colors.RESET}:{Colors.PATH}~/mission/new{Colors.RESET}$ Enter objective: ", end="")
            goal = input().strip()
        elif 1 <= idx <= len(history):
            goal = history[idx-1]
        else:
            log("Invalid selection, using default.", "WARN")
            goal = default_goal
    else:
        goal = user_input

    if not goal:
        goal = default_goal

    # Update history
    if goal in memory.user_goals:
        memory.user_goals.remove(goal)
    memory.user_goals.insert(0, goal)
    memory.user_goals = memory.user_goals[:10]
    memory.save(MISSION_DATA_FILE)

    log(f"Launching Agent with goal: {goal}", "INFO")
    agent_script = os.path.join("agent", "run.py")
    
    cmd = [sys.executable, agent_script, "--goal", goal, "--container-name", "aio-sandbox"]
    
    try:
        subprocess.run(cmd, env=env, check=True)
    except subprocess.CalledProcessError:
        log("Agent exited with error.", "ERROR")
    except KeyboardInterrupt:
        print()
        log("Agent stopped by user.", "WARN")

if __name__ == "__main__":
    if sys.version_info < (3, 9):
        print("❌ Python 3.9+ is required.")
        sys.exit(1)
        
    check_requirements()
    install_deps()
    start_docker()
    run_agent()
