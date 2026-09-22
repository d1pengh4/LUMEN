"""Queue one continuation on the existing Codex thread after GPU supervision ends.

Local watcher only: never launches or stops a GPU job. Keep the host and Codex
app-server running. Ambiguous delivery is preserved for inspection, not retried.
"""
import argparse
import fcntl
import json
import os
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

TERMINAL = {'complete', 'repair_required', 'allocation_limit_reached'}


def event(state, supervisor_alive):
    if state.get('status') in TERMINAL:
        return state['status']
    if not supervisor_alive:
        return 'supervisor_exited'
    return None


def alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False


def save(path, payload):
    payload['updated_utc'] = datetime.now(timezone.utc).isoformat()
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(payload, indent=2) + '\n')
    temporary.replace(path)


def deliver(args, state, reason, receipt):
    message = (f'[LUMEN GPU 자동 재개 — 사용자가 2026-09-17 승인] '
               f'GPU supervisor가 {reason} 상태입니다. plan={args.plan}; '
               f'plan_id={state.get("plan_id")}. '
               'docs/DEVELOPMENT_STRATEGY.md와 docs/SESSION_STATE.md를 읽고 실제 '
               '체크포인트, 세션, 프로세스를 재확인하세요. 완료면 모든 배치/identity/'
               'manifest와 동결 Spearman 게이트를 검증하고, 사전 기록한 assay/'
               'descriptor/new-only 보조 분석을 수행한 뒤 다음 개선을 실제로 진행하세요. '
               '실패나 중단이면 보존된 로그로 원인을 조사하고 허용된 복구를 진행하세요. '
               '사용자는 나쁜 결과만으로 방법론 정리/프로젝트 종료를 원하지 않으며 '
               '검증 가능한 새로운 시도와 발전의 지속을 명시적으로 요청했습니다. '
               '실패 게이트/임계값/후보 생성 잠금은 임의 해제하지 말고, 대체 랭킹의 '
               '누출 없는 검증 등 새 증거를 얻으세요. 중복 GPU 실행, 무한 동일 재시도, '
               '유료 단위 구매, 외부 연락은 하지 마세요. 다음 GPU 대기가 생기면 '
               '자동 재개 감시를 새 작업에 연결하세요. 상태/정확한 산출물/다음 실행 '
               '단계를 문서에 갱신하고 한국어로 보고하세요.')
    payload = {'status': 'delivery_started', 'thread': args.thread,
               'reason': reason, 'plan_id': state.get('plan_id'), 'message': message}
    save(receipt, payload)
    try:
        result = subprocess.run([args.codex, 'queue', '--thread', args.thread,
                                 '--message', message], capture_output=True,
                                text=True, timeout=120)
        payload.update(status='queued' if result.returncode == 0 else 'delivery_failed',
                       returncode=result.returncode, output=result.stdout + result.stderr)
    except subprocess.TimeoutExpired:
        payload.update(status='delivery_unknown', error='Queue timed out; inspect thread before retry')
    except OSError as exc:
        payload.update(status='delivery_failed', error=str(exc))
    save(receipt, payload)
    return payload


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--thread', required=True)
    parser.add_argument('--supervisor-pid', type=int, required=True)
    parser.add_argument('--codex', default='/usr/local/bin/codex')
    args = parser.parse_args()
    args.plan = args.plan.resolve()
    work = args.plan / 'wake'
    work.mkdir(exist_ok=True)
    with (work / 'watcher.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        receipt = work / 'delivery.json'
        if receipt.exists():
            raise RuntimeError('Delivery already attempted; inspect receipt before any retry')
        expected = json.loads((args.plan / 'plan.json').read_text())['plan_id']
        while True:
            state = json.loads((args.plan / 'supervision/state.json').read_text())
            if state['plan_id'] != expected:
                raise ValueError('Supervisor plan identity changed')
            reason = event(state, alive(args.supervisor_pid))
            save(work / 'watcher.json', {'status': 'triggering' if reason else 'watching',
                 'pid': os.getpid(), 'supervisor_pid': args.supervisor_pid,
                 'thread': args.thread, 'plan_id': expected, 'supervisor_status': state['status']})
            if reason:
                print(json.dumps(deliver(args, state, reason, receipt)), flush=True)
                return
            time.sleep(60)


if __name__ == '__main__':
    main()
