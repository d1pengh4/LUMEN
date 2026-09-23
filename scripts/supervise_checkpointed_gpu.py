"""Persist through transient T4/transport failures for an authorized frozen plan.

Allocates only a named T4, rechecks sessions before allocation, and never touches
other sessions. Runs the checkpoint runner; exports terminal scientific evidence.
Non-transient integrity failures stop with repair_required and preserved logs.
"""
import argparse
import fcntl
import json
import re
import subprocess
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

from gnina_checkpoints import ROOT, cached, export_evidence, load_plan, next_batch, write_json


def transient(text):
    return any(term in text.lower() for term in (
        'service unavailable', 'timeoutexpired', 'timed out', 'websocket',
        'connection reset', 'connection closed', 'connection aborted',
        'session not found', "' not found", '502 bad gateway', '503', '504 gateway',
        'precondition failed', 'toomanyassignments', 'nameresolutionerror',
        'failed to resolve', 'temporary failure in name resolution',
        'nodename nor servname provided',
        # A mid-batch Colab session drop (CLI: "appears to be lost (404/401)")
        # is a recoverable infra event: re-allocate a fresh session and resume
        # from the last verified checkpoint, not a terminal repair_required.
        'appears to be lost', '404', '401',
        # A slow/busy remote kernel makes remote_state polling raise
        # "TimeoutError: Timeout waiting for output" (or a closed WS frame);
        # both are recoverable — retry the poll, do not repair_required.
        'timeout waiting for output', 'connection is already closed',
        # A mid-poll TLS drop (SSLEOFError / UNEXPECTED_EOF_WHILE_READING) is a
        # recoverable transport error while the remote session stays alive.
        'ssl:', 'unexpected_eof', 'eof occurred'))


def shell_cli(*args, input=None, timeout=180):
    try:
        result = subprocess.run(['bash', str(ROOT / 'src/generation/colabx.sh'), *args],
                                input=input, text=True, capture_output=True, timeout=timeout)
        return result.returncode, result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        return 124, 'TimeoutExpired: Colab CLI observation timed out'


def supervise(args):
    plan_root = args.plan.resolve()
    plan = load_plan(plan_root)
    work = plan_root / 'supervision'
    work.mkdir(exist_ok=True)
    state_path = work / 'state.json'
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    if state and (state['session'] != args.session or state['plan_id'] != plan['plan_id']):
        raise ValueError('Supervisor identity changed')
    state.update(session=args.session, plan_id=plan['plan_id'])
    state.pop('error', None)
    failures = 0

    def record(status, **fields):
        state.update(status=status, updated_utc=datetime.now(timezone.utc).isoformat(), **fields)
        write_json(state_path, state)
        print(json.dumps(state), flush=True)

    def backoff(message):
        nonlocal failures
        failures += 1
        seconds = min(300, 60 * 2 ** min(failures - 1, 3))
        record('retry_wait', consecutive_transient_failures=failures, retry_after_seconds=seconds,
               last_error=message[-1500:])
        # Short sleeps keep termination responsive; the parent need not block.
        for _ in range(seconds // 10):
            time.sleep(10)

    unidentified = 0
    while True:
        rows, fingerprint = cached(plan_root, plan)
        batch, status = next_batch(plan, rows)
        record('checking', verified_batches=len(rows), next_batch=batch['key'] if batch else None)
        if batch is None:
            destination = args.output.resolve()
            if destination.exists():
                decision = json.loads((destination / 'decision.json').read_text())
                if decision['plan_id'] != plan['plan_id']:
                    raise ValueError('Existing export is from another plan')
            else:
                decision = export_evidence(plan_root, args.campaign.resolve(), destination)
            # The runner normally releases first; retry release after a lost acknowledgement.
            code, listing = shell_cli('sessions')
            if code:
                if transient(listing):
                    backoff(listing)
                    continue
                raise RuntimeError(listing)
            if f'[{args.session}]' in listing:
                code, output = shell_cli('stop', '-s', args.session)
                if code:
                    if transient(output):
                        backoff(output)
                        continue
                    raise RuntimeError(output)
            record('complete', outcome=decision, session_released=True)
            return

        code, listing = shell_cli('sessions')
        if code:
            if transient(listing):
                backoff(listing)
                continue
            raise RuntimeError(listing)
        if f'[{args.session}]' not in listing:
            if '[?]' in listing:
                # An unnamed assignment may be foreign session churn that resolves
                # itself; only a persistent one needs human inspection (it could
                # be a lost session of ours). Our own sessions are always named.
                unidentified += 1
                if unidentified >= 12:
                    raise RuntimeError('Unidentified server assignment persists; inspect before any new allocation')
                backoff('Unidentified server assignment [?] present; waiting for it to resolve')
                continue
            unidentified = 0
            number = state.get('allocation_attempts', 0) + 1
            limit = getattr(args, 'max_allocation_attempts', 0)
            if limit and number > limit:
                record('allocation_limit_reached', allocation_limit=limit)
                return
            # Persist intent before the network request. If its reply is lost,
            # the next server listing can safely resume this named allocation.
            state['attempt'] = 'supervised-' + uuid.uuid4().hex[:12]
            state['provisioned'] = False
            record('allocating_t4', allocation_attempts=number)
            code, output = shell_cli('new', '-s', args.session, '--gpu', 'T4', timeout=240)
            (work / f'allocation_{number:03d}.log').write_text(output)
            if code:
                if transient(output):
                    backoff(output)
                    continue
                raise RuntimeError(output)
            record('allocated')
        if not state.get('attempt'):
            # Adoption requires explicit local metadata; never guess an attempt.
            raise RuntimeError('Named session exists without supervisor attempt metadata; inspect it first')
        if not state.get('provisioned'):
            version = fingerprint['rdkit_version'] if fingerprint else args.rdkit_version
            if not re.fullmatch(r'[0-9.]+', version):
                raise ValueError('Invalid RDKit version')
            setup = ('import subprocess,sys,json\n'
                     "gpu=subprocess.run(['nvidia-smi','--query-gpu=name,driver_version','--format=csv,noheader'],capture_output=True,text=True,check=True).stdout\n"
                     "assert 'T4' in gpu, gpu\n"
                     'subprocess.run([sys.executable,"-m","pip","install","-q",'
                     + repr('rdkit==' + version) + ',"numpy==2.1.3"],check=True)\n'
                     'import rdkit,numpy\nprint(json.dumps({"gpu":gpu,"rdkit":rdkit.__version__,"numpy":numpy.__version__,"python":sys.version}))\n')
            record('provisioning')
            code, output = shell_cli('exec', '-s', args.session, '--timeout', '240', input=setup, timeout=300)
            (work / f"{state['attempt']}_environment.log").write_text(output)
            if code:
                if transient(output):
                    backoff(output)
                    continue
                raise RuntimeError(output)
            state['provisioned'] = True
        failures = 0
        log = work / f"{state['attempt']}_runner.log"
        record('running_batches', runner_log=str(log))
        with log.open('a') as stream:
            result = subprocess.run([sys.executable, str(ROOT / 'scripts/run_checkpointed_colab.py'),
                                     'run', str(plan_root), '--session', args.session,
                                     '--attempt', state['attempt']], stdout=stream, stderr=subprocess.STDOUT)
        latest, _ = cached(plan_root, plan)
        record('runner_finished', verified_batches=len(latest))
        if result.returncode:
            message = log.read_text()[-5000:].rsplit('Traceback', 1)[-1]
            if transient(message):
                backoff(message)
                continue
            # A saved execution failure is a terminal diagnostic outcome, not an allocation issue.
            record('repair_required', last_error=message[-1500:])
            raise RuntimeError('Runner needs inspection; see preserved log')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--campaign', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--session', required=True)
    parser.add_argument('--rdkit-version', default='2026.03.6')
    parser.add_argument('--max-allocation-attempts', type=int, default=0,
                        help='Total persisted allocation cap; zero retains unlimited retries')
    args = parser.parse_args()
    if args.max_allocation_attempts < 0:
        parser.error('max-allocation-attempts must be nonnegative')
    with (args.plan / '.supervisor.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            supervise(args)
        except Exception as exc:
            path = args.plan / 'supervision/state.json'
            if path.exists():
                state = json.loads(path.read_text())
                state.update(status='repair_required', error=f'{type(exc).__name__}: {exc}')
                write_json(path, state)
            raise


if __name__ == '__main__':
    main()
