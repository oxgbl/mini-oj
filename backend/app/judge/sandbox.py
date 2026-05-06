import io
import tarfile
import time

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

    def start(self):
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

    def _create_tar(self, filename: str, content: str) -> bytes:
        tar_stream = io.BytesIO()
        with tarfile.open(fileobj=tar_stream, mode="w") as tar:
            data = content.encode("utf-8")
            info = tarfile.TarInfo(name=filename)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
        return tar_stream.getvalue()

    def compile(self, language: str, source_code: str) -> tuple[bool, str]:
        if language == "c":
            filename = "solution.c"
            compile_cmd = "gcc -O2 -o /home/judge/solution /home/judge/solution.c -lm 2>&1"
        else:
            filename = "solution.cpp"
            compile_cmd = "g++ -O2 -std=c++17 -o /home/judge/solution /home/judge/solution.cpp -lm 2>&1"

        tar_data = self._create_tar(filename, source_code)
        self.container.put_archive("/home/judge", tar_data)

        exit_code, output = self.container.exec_run(
            cmd=["bash", "-c", compile_cmd],
            demux=True,
        )

        stdout = (output[0] or b"").decode("utf-8", errors="replace")
        stderr = (output[1] or b"").decode("utf-8", errors="replace")
        compile_output = stdout + stderr

        if exit_code != 0:
            return False, compile_output
        return True, compile_output

    def run_testcase(self, stdin_data: str, time_limit_sec: float, mem_limit_kb: int) -> ExecutionResult:
        time_ms = int(time_limit_sec * 1000)

        start_time = time.time()

        # Use timeout command and ulimit for resource limits
        run_cmd = (
            f"ulimit -v {mem_limit_kb} 2>/dev/null; "
            f"timeout {time_limit_sec} /home/judge/solution"
        )

        exit_code, output = self.container.exec_run(
            cmd=["bash", "-c", run_cmd],
            stdin=True,
            demux=True,
        )

        elapsed_ms = int((time.time() - start_time) * 1000)

        stdout = (output[0] or b"").decode("utf-8", errors="replace")
        stderr = (output[1] or b"").decode("utf-8", errors="replace")

        # Determine status based on exit code
        # exit_code from exec_run: 0=OK, 124=TLE, 137=MLE/OOM, other=RE
        if exit_code == 124:
            return ExecutionResult(stdout=stdout, stderr=stderr, exit_code=124, time_ms=time_ms, memory_kb=0)
        elif exit_code == 137:
            return ExecutionResult(stdout=stdout, stderr=stderr, exit_code=137, time_ms=elapsed_ms, memory_kb=mem_limit_kb)
        else:
            return ExecutionResult(stdout=stdout, stderr=stderr, exit_code=exit_code, time_ms=elapsed_ms, memory_kb=0)

    def cleanup(self):
        if self.container:
            try:
                self.container.kill()
            except Exception:
                pass
            try:
                self.container.remove(force=True)
            except Exception:
                pass
