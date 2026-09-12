"""Run remotely via colab exec after uploading colab_validation.py.

Detached execution survives a local CLI disconnect. Download artifacts/logs and
stop the assigned VM after completion; this launcher does not release the VM.
"""
import json
import subprocess
import sys
from pathlib import Path

job = Path('/content/colab_validation.py')
state = Path('/content/lumen_validation_process.json')
if not job.is_file():
    raise FileNotFoundError('Upload the generated colab_validation.py first')
if state.exists() or Path('/content/lumen_cycle3_validation').exists():
    raise FileExistsError('Existing validation job/artifacts; inspect before restarting')
wrapper = """
import json, subprocess, sys
from pathlib import Path
with open('/content/lumen_validation.log', 'w') as log:
    result = subprocess.run([sys.executable, '-u', '/content/colab_validation.py'],
                            stdout=log, stderr=subprocess.STDOUT)
Path('/content/lumen_validation_exit.json').write_text(json.dumps({'returncode': result.returncode}))
"""
process = subprocess.Popen([sys.executable, '-u', '-c', wrapper],
                           stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, start_new_session=True)
state.write_text(json.dumps({'pid': process.pid, 'job': str(job)}) + '\n')
print(state.read_text(), flush=True)
