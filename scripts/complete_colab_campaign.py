"""Finish local evidence assembly after the GPU watcher has retrieved and released."""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('campaign', type=Path)
    parser.add_argument('--evidence', type=Path)
    parser.add_argument('--retro-directory', type=Path)
    args = parser.parse_args()
    campaign = args.campaign.resolve()
    completion = campaign / 'completion.json'
    if completion.exists():
        raise FileExistsError(completion)
    completion.write_text(json.dumps({'status': 'waiting_for_gpu_download'}) + '\n')
    deadline = time.monotonic() + 10800
    state_path = campaign / 'gpu_download/state.json'
    try:
        while time.monotonic() < deadline:
            try:
                state = json.loads(state_path.read_text())
            except (FileNotFoundError, json.JSONDecodeError):
                state = {}
            if state.get('session_released'):
                command = [sys.executable, str(ROOT / 'scripts/finalize_colab_evidence.py'), str(campaign)]
                if args.evidence:
                    command += ['--evidence', str(args.evidence.resolve())]
                if args.retro_directory:
                    command += ['--retro-directory', str(args.retro_directory.resolve())]
                with (campaign / 'finalization.log').open('w') as log:
                    subprocess.run(command,
                                   stdout=log, stderr=subprocess.STDOUT, check=True, timeout=180)
                decision = json.loads((campaign / 'next_gate_decision.json').read_text())
                completion.write_text(json.dumps({'status': 'evidence_assembled', 'decision': decision}, indent=2) + '\n')
                print('Evidence assembled; see next_gate_decision.json', flush=True)
                return
            time.sleep(30)
        raise TimeoutError('No released/downloaded GPU result within completion deadline')
    except Exception as exc:
        completion.write_text(json.dumps({'status': 'error', 'error': f'{type(exc).__name__}: {exc}'}, indent=2) + '\n')
        raise


if __name__ == '__main__':
    main()
