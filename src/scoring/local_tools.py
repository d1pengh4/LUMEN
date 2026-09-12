"""Checked local docking commands with preserved prior outputs."""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


def executable(name):
    configured = os.environ.get('LUMEN_DOCK_BIN')
    if configured:
        return str(Path(configured) / name)
    found = shutil.which(name)
    if found:
        return found
    return str(Path('/usr/local/Caskroom/miniforge/base/envs/lumen-dock/bin') / name)


def run_tool(command, timeout=300):
    output = None
    for flag in ('-O', '-o'):
        if flag in command:
            output = Path(command[command.index(flag) + 1])
            output.parent.mkdir(parents=True, exist_ok=True)
            if output.exists():
                archive = Path(tempfile.mkdtemp(prefix='previous_', dir=output.parent))
                output.replace(archive / output.name)
            break
    result = subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=True)
    if output and (not output.is_file() or output.stat().st_size == 0):
        raise RuntimeError(f'Tool exited successfully without a nonempty output: {output}')
    return result
