"""Supervise a private local llama.cpp server and the public LaneSure API."""
import os
import signal
import subprocess
import sys
import time
from pathlib import Path
import httpx


def main():
    binary = os.environ.get("LLAMA_SERVER", "/opt/llama/build/bin/llama-server")
    weights = os.environ.get("LLAMA_MODEL", "/opt/models/Qwen3-4B-Q4_K_M.gguf")
    threads = os.environ.get("LLAMA_THREADS", "4")
    env = dict(os.environ, SELF_HOSTED_LLM="1", LLM_CHAIN="", LOCAL_LLM_DIR="")
    children = []
    stopping = False

    def stop(*_):
        nonlocal stopping
        stopping = True
        for child in children:
            if child.poll() is None:
                child.terminate()

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    try:
        local = None
        try:
            if not Path(weights).is_file():
                raise RuntimeError("Local model weights are missing")
            local = subprocess.Popen([binary, "--model", weights, "--alias", "qwen3-4b",
                "--host", "127.0.0.1", "--port", "8081", "--ctx-size", "8192",
                "--parallel", "1", "--threads", threads, "--threads-batch", threads,
                "--jinja", "--reasoning-budget", "0", "--no-webui"], env=env)
            children.append(local)
            ready = False
            until = time.monotonic() + 180
            while not stopping and local.poll() is None and time.monotonic() < until:
                try:
                    ready = httpx.get("http://127.0.0.1:8081/health", timeout=1, trust_env=False).status_code == 200
                except httpx.HTTPError:
                    pass
                if ready:
                    break
                time.sleep(1)
            if not ready:
                print("Local model not ready; deterministic API remains available", file=sys.stderr, flush=True)
        except (OSError, RuntimeError):
            print("Local model could not start; deterministic API remains available", file=sys.stderr, flush=True)
        if stopping:
            return 0
        api = subprocess.Popen([sys.executable, str(Path(__file__).with_name("app.py"))], env=env)
        children.append(api)
        warned = False
        while not stopping and api.poll() is None:
            if local is not None and local.poll() is not None and not warned:
                print("Local model exited; deterministic API remains available", file=sys.stderr, flush=True)
                warned = True
            time.sleep(.5)
        return 0 if stopping else 1
    finally:
        stop()
        for child in children:
            try:
                child.wait(timeout=7)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()


if __name__ == "__main__":
    raise SystemExit(main())
