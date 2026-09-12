"""Remote read-only status for the detached validation job."""
import json
import re
from pathlib import Path

for name in ('lumen_validation_process.json', 'lumen_validation_exit.json'):
    path = Path('/content') / name
    print(name, path.read_text() if path.exists() else 'not_created')
log = Path('/content/lumen_validation.log')
if log.exists():
    print(log.read_text(errors='replace')[-700:])
outcome = Path('/content/lumen_cycle3_validation/outcome.json')
for stage in ('smoke', 'controls', 'candidates'):
    directory = outcome.parent / stage
    if directory.exists():
        print('STAGE', stage, {path.name: path.stat().st_size for path in directory.iterdir() if path.is_file()})
        engine_log = directory / 'gnina.log'
        if engine_log.exists():
            engine_text = engine_log.read_text(errors='replace')
            completed = len(set(re.findall(r'^m(\d+) \| pose', engine_text, re.M)))
            print('PROGRESS', stage, 'molecule_result_headers', completed)
            print('ENGINE_TAIL', engine_text[-400:])
if outcome.exists():
    print('OUTCOME', outcome.read_text())
print('DOWNLOAD_READY', Path('/content/lumen_cycle3_validation.tar.gz').exists())
