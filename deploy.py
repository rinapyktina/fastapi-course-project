"""Локальное развёртывание средствами Docker Compose."""

import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
for command in (
    [sys.executable, "setup_env.py"],
    ["docker", "compose", "up", "--build", "-d", "--wait"],
    ["docker", "compose", "ps"],
):
    subprocess.run(command, cwd=root, check=True)
