import docker
import time
from typing import Optional
from agent.utils.logger import setup_logger

logger = setup_logger("DockerController")

class DockerController:
    def __init__(self, container_name_or_id: str):
        self.container_name = container_name_or_id
        try:
            self.client = docker.from_env()
            self.container = self.client.containers.get(self.container_name)
            logger.info(f"Connected to container: {self.container.name} ({self.container.short_id})")
        except docker.errors.NotFound:
            logger.error(f"Container '{self.container_name}' not found.")
            self.container = None
        except Exception as e:
            # Common on Windows if Docker Desktop is not running
            logger.warning("Failed to connect to Docker Daemon.")
            logger.warning(f"Error details: {e}")
            logger.info("Tip: Ensure Docker Desktop is running.")
            self.container = None

    def is_running(self) -> bool:
        if not self.container:
            return False
        try:
            self.container.reload()
            return self.container.status == 'running'
        except:
            return False

    def restart_container(self):
        """
        Restarts the sandbox container to wipe state (assuming non-persistent storage)
        or just to clear running processes.
        """
        if not self.container:
            logger.error("Cannot restart: No container handle.")
            return

        logger.info(f"Restarting container {self.container_name}...")
        try:
            self.container.restart(timeout=10)
            # Wait for it to be ready - simple pause for MVP
            # ideally check healthcheck or wait for port
            logger.info("Waiting for services to stabilize...")
            time.sleep(5) 
            logger.info("Container restarted successfully.")
        except Exception as e:
            logger.error(f"Failed to restart: {e}")

    def stop(self):
        if self.container:
            self.container.stop()

    def start(self):
        if self.container:
            self.container.start()

    def create_snapshot(self, tag: str) -> bool:
        """
        Creates a snapshot (docker commit) of the current container state.
        """
        if not self.container:
            return False
            
        try:
            repository, tag_name = tag.split(':') if ':' in tag else (tag, 'latest')
            logger.info(f"Snapshotting container to image: {repository}:{tag_name}")
            self.container.commit(repository=repository, tag=tag_name)
            return True
        except Exception as e:
            logger.error(f"Snapshot failed: {e}")
            return False
