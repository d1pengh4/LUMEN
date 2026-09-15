"""Prepare/status locally; run only on an explicitly supplied dedicated Colab session.

No session allocation. Each completed batch is downloaded and validated before the
next launch. Reuse the same attempt name after CLI disconnection; use a new attempt
only after the previous VM/job is confirmed lost or stopped. Local checkpoints survive.
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

from gnina_checkpoints import (ROOT, accept, cached, export_evidence, identity, load_plan, next_batch,
                               prepare, recover_parser_archive, write_json)


def cli(*args, input=None, timeout=90):
    result = subprocess.run(['bash', str(ROOT / 'src/generation/colabx.sh'), *args],
                            input=input, text=True, capture_output=True, timeout=timeout)
    if result.returncode:
        raise RuntimeError(result.stdout + result.stderr)
    return result.stdout


def worker(root, remote, batch):
    plan = load_plan(root)
    source = (root / 'runtime.py').read_text()
    source += '\nBATCH = ' + repr(batch) + '\nREMOTE = ' + repr(remote)
    source += '\nSOURCE = ' + repr((root / 'source.pdb').read_bytes())
    source += '''
if __name__ == '__main__':
    import tarfile
    import traceback
    base = Path(REMOTE)
    source = base / 'source.pdb'
    source.write_bytes(SOURCE)
    binary = Path('/content/lumen_checkpoint_gnina')
    work = base / 'run'
    outcome = {'returncode': 1}
    try:
        argv = ['--work-dir', str(work), '--source-pdb', str(source), '--seed', '42']
        if binary.exists(): argv += ['--gnina', str(binary)]
        run_campaign(BATCH['data'], BATCH['config'], argv)
        if not binary.exists(): (work / 'gnina').replace(binary)
        outcome['returncode'] = 0
    except BaseException:
        outcome['error'] = traceback.format_exc()
    finally:
        with tarfile.open(base / 'result.tar.gz.part', 'w:gz') as archive:
            if work.exists():
                for path in work.iterdir():
                    if path.is_file() and path.name != 'gnina':
                        archive.add(path, arcname=path.name)
        (base / 'result.tar.gz.part').replace(base / 'result.tar.gz')
        (base / 'exit.tmp').write_text(json.dumps(outcome))
        (base / 'exit.tmp').replace(base / 'exit.json')
    raise SystemExit(outcome['returncode'])
'''
    compile(source, '<checkpoint-worker>', 'exec')
    return source


def remote_state(session, remote, script=None):
    # Exclusive launch marker prevents duplicate submission after a lost CLI reply.
    code = "import os,json,subprocess,sys\nfrom pathlib import Path\n"
    code += 'base=Path(' + repr(remote) + ')\nbase.mkdir(parents=True,exist_ok=True)\n'
    if script is not None:
        code += 'source=' + repr(script) + '\n'
        code += '''
job=base/'worker.py'
if job.exists() and job.read_text()!=source: raise ValueError('Remote worker identity changed')
job.write_text(source)
try:
    fd=os.open(base/'launch.lock',os.O_CREAT|os.O_EXCL|os.O_WRONLY)
except FileExistsError:
    pass
else:
    os.close(fd)
    with (base/'process.log').open('w') as log:
        process=subprocess.Popen([sys.executable,'-u',str(job)],stdin=subprocess.DEVNULL,
                                 stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
    (base/'pid.json').write_text(json.dumps({'pid':process.pid}))
'''
    code += "state=json.loads((base/'exit.json').read_text()) if (base/'exit.json').exists() else {'running_or_launch_unconfirmed':True}\n"
    code += '''
if 'returncode' not in state and (base/'pid.json').exists():
    pid=json.loads((base/'pid.json').read_text())['pid']
    try:
        os.kill(pid,0)
        command=Path(f'/proc/{pid}/cmdline').read_bytes()
        if str(base/'worker.py').encode() not in command: state={'orphaned':True}
    except (ProcessLookupError,FileNotFoundError):
        state={'orphaned':True}
'''
    code += "print('LUMEN_BATCH_STATE='+json.dumps(state),flush=True)\n"
    output = cli('exec', '-s', session, '--timeout', '45', input=code)
    markers = [line.split('=', 1)[1] for line in output.splitlines() if line.startswith('LUMEN_BATCH_STATE=')]
    if len(markers) != 1:
        raise ValueError('No unambiguous remote status; retain attempt for recovery')
    return json.loads(markers[0])


def run(root, session, attempt):
    plan = load_plan(root)
    # Paths use a digest, not arbitrary CLI strings.
    attempt_id = identity({'plan': plan['plan_id'], 'session': session, 'attempt': attempt})[:24]
    local = root / 'attempts' / attempt_id
    local.mkdir(parents=True, exist_ok=True)
    if (local / 'released.json').exists():
        raise ValueError('Attempt is closed; do not reuse it for a new session')
    write_json(local / 'attempt.json', {'session': session, 'attempt': attempt, 'plan_id': plan['plan_id']})
    while True:
        rows, _ = cached(root, plan)
        batch, status = next_batch(plan, rows)
        write_json(root / 'status.json', {'status': status, 'verified_batches': len(rows),
                                         'plan_id': plan['plan_id']})
        if batch is None:
            # Dedicated session only. Every accepted artifact is already local.
            cli('stop', '-s', session)
            write_json(local / 'released.json', {'session_released': True, 'status': status})
            return
        remote = '/content/lumen_' + attempt_id + '_' + batch['key']
        state = remote_state(session, remote, worker(root, remote, batch))
        deadline = time.monotonic() + 3600
        while 'returncode' not in state:
            if state.get('orphaned'):
                raise RuntimeError('Remote worker disappeared without a complete archive; retain attempt diagnostics')
            if time.monotonic() >= deadline:
                raise TimeoutError('Batch observation deadline; inspect attempt, do not duplicate launch')
            print(json.dumps({'batch': batch['key'], 'state': state}), flush=True)
            time.sleep(30)
            state = remote_state(session, remote)
        archive = local / (batch['key'] + '.tar.gz')
        partial = archive.with_suffix('.part')
        cli('download', '-s', session, remote + '/result.tar.gz', str(partial), timeout=180)
        partial.replace(archive)
        cli('download', '-s', session, remote + '/process.log', str(local / (batch['key'] + '.log')), timeout=180)
        write_json(local / (batch['key'] + '.exit.json'), state)
        if state['returncode']:
            if ('scores = parse_scores(' in state.get('error', '')
                    and ('ValueError: Molecule identity changed for ' in state.get('error', '')
                         or 'ValueError: Malformed or unscored GNINA pose' in state.get('error', ''))):
                repaired = local / (batch['key'] + '.parser_recovered.tar.gz')
                if not repaired.exists():
                    recover_parser_archive(archive, repaired, state, batch, plan)
                accept(root, repaired, batch, plan)
                print('CHECKPOINT_VERIFIED_WITH_PARSER_RECOVERY ' + batch['key'], flush=True)
                continue
            write_json(root / 'status.json', {'status': 'execution_failed', 'batch': batch['key'], 'outcome': state})
            cli('stop', '-s', session)
            write_json(local / 'released.json', {'session_released': True, 'status': 'execution_failed'})
            raise RuntimeError('Batch failed; diagnostics saved and dedicated session released')
        accept(root, archive, batch, plan)
        print('CHECKPOINT_VERIFIED ' + batch['key'], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    build = commands.add_parser('prepare')
    build.add_argument('campaign', type=Path)
    build.add_argument('output', type=Path)
    build.add_argument('--source', type=Path, required=True)
    build.add_argument('--batch-size', type=int, default=5)
    status = commands.add_parser('status')
    status.add_argument('output', type=Path)
    execute = commands.add_parser('run')
    execute.add_argument('output', type=Path)
    execute.add_argument('--session', required=True, help='Dedicated LUMEN session; stopped on terminal outcome')
    execute.add_argument('--attempt', required=True, help='Reuse after CLI loss; change only after old job is stopped/lost')
    export = commands.add_parser('export')
    export.add_argument('output', type=Path)
    export.add_argument('--campaign', type=Path, required=True)
    export.add_argument('--destination', type=Path, required=True)
    args = parser.parse_args()
    if args.action == 'prepare':
        print(json.dumps(prepare(args.campaign.resolve(), args.output.resolve(), args.source.resolve(), args.batch_size), indent=2))
    elif args.action == 'status':
        plan = load_plan(args.output)
        rows, _ = cached(args.output, plan)
        batch, status = next_batch(plan, rows)
        print(json.dumps({'status': status, 'verified_batches': len(rows), 'next_batch': batch}))
    elif args.action == 'export':
        print(json.dumps(export_evidence(args.output.resolve(), args.campaign.resolve(), args.destination.resolve()), indent=2))
    else:
        import fcntl
        with (args.output / '.runner.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            run(args.output.resolve(), args.session, args.attempt)


if __name__ == '__main__':
    main()
