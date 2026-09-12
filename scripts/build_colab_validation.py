"""Build a standalone smoke -> control gate -> candidate GPU job, without submitting it."""
import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

DRIVER = '''
if __name__ == '__main__':
    import json
    import subprocess
    import sys
    import tarfile
    from pathlib import Path
    root = Path('/content/lumen_cycle3_validation')
    root.mkdir(exist_ok=False)
    outcome = {'status': 'started', 'control_gate_passed': False}
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'rdkit', 'numpy'], check=True)
        subprocess.run(['nvidia-smi', '-L'], check=True)
        run_campaign(SMOKE, {'name': 'smoke', 'kind': 'smoke', 'exhaustiveness': 4, 'num_modes': 1},
                     ['--work-dir', str(root / 'smoke'), '--seed', '42'])
        binary = root / 'smoke' / 'gnina'
        protocol = {'name': 'controls', 'kind': 'gate', 'exhaustiveness': 8, 'num_modes': 5}
        run_campaign(CONTROLS, protocol,
                     ['--work-dir', str(root / 'controls'), '--gnina', str(binary), '--seed', '42'])
        scores = json.loads((root / 'controls' / 'scores.json').read_text())
        outcome.update(control_gate(scores))
        if not outcome['control_gate_passed']:
            raise ValueError('Control AUC gate failed; candidates were not evaluated')
        outcome['control_gate_passed'] = True
        protocol.update(name='candidates', kind='candidate')
        run_campaign(CANDIDATES, protocol,
                     ['--work-dir', str(root / 'candidates'), '--gnina', str(binary), '--seed', '42'])
        outcome.update(status='scores_complete',
                       scope='single receptor computational ranking; further validation required')
    except Exception as exc:
        outcome.update(status='failed', error=f'{type(exc).__name__}: {exc}')
        raise
    finally:
        (root / 'outcome.json').write_text(json.dumps(outcome, indent=2) + '\\n')
        with tarfile.open('/content/lumen_cycle3_validation.tar.gz', 'w:gz') as archive:
            for path in root.rglob('*'):
                if path.is_file() and path.name != 'gnina':
                    archive.add(path, arcname=str(path.relative_to(root)))
        print('ARTIFACT=/content/lumen_cycle3_validation.tar.gz', flush=True)
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('campaign', type=Path)
    args = parser.parse_args()
    campaign = args.campaign.resolve()
    destination = campaign / 'colab_validation.py'
    if destination.exists():
        raise FileExistsError(destination)
    frozen = json.loads((ROOT / 'src/config/gnina_campaigns.json').read_text())
    queue = pd.read_csv(campaign / 'gpu_queue.csv')
    refs = pd.read_csv(campaign / 'reference_rescore.csv')
    candidates = list(zip(queue.smiles, queue.candidate_id)) + list(zip(refs.smiles, refs.candidate_id))
    source = (ROOT / 'src/scoring/gnina_runtime.py').read_text()
    source += '\n' + (ROOT / 'src/scoring/gnina_validation.py').read_text()
    source += '\nSMOKE = ' + repr(frozen['colab_gnina_smoke']['data'])
    source += '\nCONTROLS = ' + repr(frozen['colab_gnina_gate']['data'])
    source += '\nCANDIDATES = ' + repr(candidates) + '\n' + DRIVER
    compile(source, str(destination), 'exec')
    destination.write_text(source)
    manifest = {'script_sha256': hashlib.sha256(destination.read_bytes()).hexdigest(),
                'queue_sha256': hashlib.sha256((campaign / 'gpu_queue.csv').read_bytes()).hexdigest(),
                'control_threshold': .70, 'candidates_including_references': len(candidates),
                'protocol': '1FKF A, exhaustiveness 8, modes 5, seed 42',
                'threshold_source': 'docs/research-log/2026-06-28-docking-benchmark.md'}
    destination.with_suffix('.manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(destination)


if __name__ == '__main__':
    main()
