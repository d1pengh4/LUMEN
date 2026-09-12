"""Supervise an already launched LUMEN Colab job, retrieve artifacts, release VM.

Run locally with lumen Python. Does not allocate sessions or start GPU computations.
Polling failures retain the session and write an explicit error for recovery.
"""
import argparse
import json
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POLL = """
import json, re
from pathlib import Path
p=Path('/content/lumen_validation_exit.json')
state={'finished':p.exists()}
if p.exists(): state.update(json.loads(p.read_text()))
state['archive']=Path('/content/lumen_cycle3_validation.tar.gz').is_file()
for stage in ['smoke','controls','candidates']:
    log=Path('/content/lumen_cycle3_validation')/stage/'gnina.log'
    if log.exists(): state[stage]=len(set(re.findall(r'^m(\\d+) \\| pose',log.read_text(errors='replace'),re.M)))
print('LUMEN_WATCH_STATE='+json.dumps(state),flush=True)
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--session', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    base = ['bash', str(ROOT / 'src/generation/colabx.sh')]
    failures = 0
    started = time.monotonic()
    while time.monotonic() - started < 10800:
        try:
            result = subprocess.run(base + ['exec', '-s', args.session, '--timeout', '45'],
                                    input=POLL, capture_output=True, text=True, timeout=60)
        except subprocess.TimeoutExpired:
            failures += 1
            (out / 'poll_error.log').write_text('poll subprocess timed out')
            if failures >= 3:
                raise RuntimeError('Three polling failures; session retained for recovery')
            time.sleep(30)
            continue
        markers = [line.split('=', 1)[1] for line in result.stdout.splitlines()
                   if line.startswith('LUMEN_WATCH_STATE=')]
        if result.returncode or not markers:
            failures += 1
            (out / 'poll_error.log').write_text(result.stdout + result.stderr)
            if failures >= 3:
                raise RuntimeError('Three polling failures; session retained for recovery')
            time.sleep(30)
            continue
        failures = 0
        state = json.loads(markers[-1])
        state.update(session=args.session, elapsed_watch_s=round(time.monotonic() - started))
        (out / 'state.json').write_text(json.dumps(state, indent=2) + '\n')
        print(json.dumps(state), flush=True)
        if state['finished']:
            downloads = [('lumen_validation.log', 'gpu_run.log'),
                         ('lumen_validation_exit.json', 'exit.json')]
            if state['archive']:
                downloads.append(('lumen_cycle3_validation.tar.gz', 'gpu_results.tar.gz'))
            for remote, local in downloads:
                subprocess.run(base + ['download', '-s', args.session, '/content/' + remote,
                                       str(out / local)], check=True, timeout=180)
            subprocess.run(base + ['stop', '-s', args.session], check=True, timeout=60)
            state['session_released'] = True
            (out / 'state.json').write_text(json.dumps(state, indent=2) + '\n')
            print('ARTIFACTS_DOWNLOADED_AND_SESSION_RELEASED', flush=True)
            return
        time.sleep(45)
    raise TimeoutError('Watch deadline exceeded; session retained for manual recovery')


if __name__ == '__main__':
    main()
