import os
import subprocess
import tempfile
import time
import shutil
from dataclasses import dataclass

# resource module is Unix-only
try:
    import resource
    HAS_RESOURCE = True
except ImportError:
    HAS_RESOURCE = False


@dataclass
class ExecutionResult:
    stdout: str
    stderr: str
    exit_code: int
    time_ms: int
    memory_kb: int


class Sandbox:
    """Subprocess-based code execution sandbox (no Docker required)."""

    def __init__(self):
        self.tmpdir = tempfile.mkdtemp(prefix="minioj_")
        self.source_file = None
        self.binary_file = None

    def compile(self, language: str, source_code: str) -> tuple[bool, str]:
        if language == "python":
            self.source_file = os.path.join(self.tmpdir, "solution.py")
            with open(self.source_file, "w", encoding="utf-8") as f:
                f.write(source_code)
            # Python doesn't need compilation
            self.run_cmd = ["python", self.source_file]
            return True, ""
        elif language == "c":
            self.source_file = os.path.join(self.tmpdir, "solution.c")
            self.binary_file = os.path.join(self.tmpdir, "solution.exe" if os.name == "nt" else "solution")
            compile_cmd = ["gcc", "-O2", "-o", self.binary_file, self.source_file, "-lm"]
        else:
            return False, f"Unsupported language: {language}"

        with open(self.source_file, "w", encoding="utf-8") as f:
            f.write(source_code)

        try:
            result = subprocess.run(
                compile_cmd,
                capture_output=True,
                text=True,
                timeout=30,
            )
            if result.returncode != 0:
                return False, result.stderr or result.stdout
            self.run_cmd = [self.binary_file]
            return True, ""
        except subprocess.TimeoutExpired:
            return False, "Compilation timed out"
        except FileNotFoundError:
            compiler = "gcc" if language == "c" else "g++"
            return False, f"Compiler not found. Make sure {compiler} is installed and in PATH."

    def run_testcase(self, stdin_data: str, time_limit_sec: float, mem_limit_mb: int) -> ExecutionResult:
        start_time = time.time()

        try:
            kwargs = {
                "input": stdin_data,
                "capture_output": True,
                "text": True,
                "timeout": time_limit_sec,
            }

            # Set resource limits on Unix
            if HAS_RESOURCE and os.name != "nt":
                def set_limits():
                    mem_bytes = mem_limit_mb * 1024 * 1024
                    try:
                        resource.setrlimit(resource.RLIMIT_AS, (mem_bytes, mem_bytes))
                    except (ValueError, OSError):
                        pass
                    try:
                        resource.setrlimit(resource.RLIMIT_CPU, (int(time_limit_sec) + 1, int(time_limit_sec) + 1))
                    except (ValueError, OSError):
                        pass
                kwargs["preexec_fn"] = set_limits

            proc = subprocess.run(self.run_cmd, **kwargs)

            elapsed_ms = int((time.time() - start_time) * 1000)

            return ExecutionResult(
                stdout=proc.stdout,
                stderr=proc.stderr,
                exit_code=proc.returncode,
                time_ms=elapsed_ms,
                memory_kb=0,
            )

        except subprocess.TimeoutExpired:
            elapsed_ms = int(time_limit_sec * 1000)
            return ExecutionResult(
                stdout="",
                stderr="Time Limit Exceeded",
                exit_code=124,
                time_ms=elapsed_ms,
                memory_kb=0,
            )

    def cleanup(self):
        try:
            shutil.rmtree(self.tmpdir, ignore_errors=True)
        except Exception:
            pass
