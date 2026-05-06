"""Docker sandbox for code execution. Will be fully implemented in Phase 2."""

import docker
from dataclasses import dataclass


@dataclass
class ExecutionResult:
    stdout: str
    stderr: str
    exit_code: int
    time_ms: int
    memory_kb: int


class Sandbox:
    def __init__(self, image_name: str = "mini-oj-judge:latest"):
        self.image = image_name
        self.container = None
        self.client = docker.from_env()

    async def start(self):
        self.container = self.client.containers.create(
            self.image,
            mem_limit="256m",
            memswap_limit="256m",
            cpu_period=100000,
            cpu_quota=100000,
            network_disabled=True,
            read_only=True,
            tmpfs={"/home/judge": "size=50m"},
            pids_limit=64,
            security_opt=["no-new-privileges"],
            cap_drop=["ALL"],
        )
        self.container.start()

    async def execute(self, language: str, source_code: str,
                      stdin_data: str, time_limit_sec: float,
                      mem_limit_kb: int) -> ExecutionResult:
        pass  # Phase 2

    async def cleanup(self):
        if self.container:
            try:
                self.container.kill()
            except Exception:
                pass
            try:
                self.container.remove(force=True)
            except Exception:
                pass
