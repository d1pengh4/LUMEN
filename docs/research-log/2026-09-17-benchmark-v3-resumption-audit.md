# Benchmark-v3 재개 감사 (2026-09-17)

## 방향 검증 및 수정

v2의 property-matched decoy 변별 실패와 v3의 실측 potency 순위 검정은
다른 질문이다. v3 실행은 합리적인 제한적 후속 검증이다. 후보 생성은 잠금
유지하며 ρ ≥ 0.30 AND percentile bootstrap 95% CI 하한 > 0을 바꾸지 않는다.

실행 전 `gnina_checkpoints.py`에서 두 연결 결함을 발견하고 수정했다.
1. v3의 모든 control 배치 수집 후 연속 potency label이 기존 binary AUC
   검사로 전달되는 문제: v3는 전체 배치 완료를 scores_complete로 반환한다.
   v3 플랜에 candidate stage가 있으면 거부하여 후보 실행 우회를 막는다.
2. supervisor export가 v3 전용 exporter로 연결되지 않아 일반 campaign
   입력을 찾는 문제: frozen purpose로 기존 v3 exporter에 연결한다.

동결 `plan.json`, `runtime.py`, `source.pdb`, selection 및 평가 스크립트는
변경하지 않았다. 기존 평가 스크립트의 해시가 유효하다. synthetic fixture로
완료·누락·양/음의 순위·export 연결 및 후보 stage 거부를 검증했다.

## 검사 및 산출물

Python: `/usr/local/Caskroom/miniforge/base/envs/lumen/bin/python`.

- `python -m unittest discover -s tests -q`: 기존 60 PASS → 변경 후 62 PASS.
  로그: `results/validation/2026-09-16-benchmark-v3/tests_20260917.log`.
- `python scripts/preflight_benchmark_v3.py --plan results/validation/2026-09-16-benchmark-v3/checkpointed_v1 --output results/validation/2026-09-16-benchmark-v3/local_preflight_20260917`
  소스·평가 코드·선택 해시, identity 140/140 unique, 신규 5 bins ×24,
  전체 potency median 원본 일치, v2 donor 13/13 및 재사용 5/5 receipt/archive/
  score 일치 확인. 이어 frozen runtime의 embedding, MMFF 2000 iteration
  수렴, SDF roundtrip identity/stereo 및 유한 좌표 검사를 수행한다.
  `local_preflight_20260917/report.json`이 완료 여부의 원본이다.
- v2 evidence.csv에서 sklearn ROC AUC 재계산: **0.55375**, 원래 FAIL 유지.
- `audit_20260917.json`: 선택 140개와 연결된 Ki/Kd/IC50 기록 151개,
  41 assays, B 148 / A 3; Ki 72 / IC50 43 / Kd 36; confidence 결측 151/151.
  potency 범위 3.45–10.52. assay_type A인 선택 분자는 CHEMBL4761531,
  CHEMBL4792523, CHEMBL4794577이다. `binding만`이라는 기존 문구는 엄밀하지 않다.

## 해석 한계 및 결과를 보기 전 보조 분석 계획

혼합 Ki/Kd/IC50 및 assay 이질성이 상관을 항상 낮추는 것은 보장되지 않는다.
기존 문서/동결 평가 코드의 `conservative`는 검증된 성질이 아니다. 계층 표본의
넓은 potency 범위에서 얻은 상관은 좁은 신규 analog series 성능을 보장하지
않는다. 유사 scaffold 의존성 때문에 molecule bootstrap CI도 낙관적일 수 있다.
v2는 historical AUC의 물성 편향 설명을 강하게 지지하지만 모든 차이의 인과
기여를 단독으로 확정하는 실험은 아니다.

주 평가·게이트를 유지하고, 결과 후 별도 보조 산출물로 (1) 위 A-type 3개 분자
제외, (2) Ki/Kd만의 실측 순위, (3) MW/logP 등 descriptor 순위 기준선,
(4) 신규 120개와 재사용 20개 분리 분석을 제시한다. 보조 분석은 사전 게이트를
대체하거나 실패를 통과로 바꾸지 않는다. scaffold-aware CI는 별도 진단이다.

RF ρ=0.749는 ChEMBL 실측 라벨의 retrospective scaffold-CV 성능이며 새로운
후보의 전향적 실험 검증이 아니다. GNINA와 다른 자료·분할 성능의 직접 비교나
RF로의 무조건적 랭킹 전환은 부적절하다. RF 대체 시 학습 중복·AD 및 같은
비교 집합에서의 누출 없는 평가가 필요하다. v3 통과도 generation 자동 해제
조건이 아니며 후속 해석 검토가 필요하다.

## 실행 상태

시작 시 `bash src/generation/colabx.sh sessions`: active sessions 없음;
실행 중 supervisor 없음. 최종 실행 상태는 아래 및 SESSION_STATE에 갱신한다.


최종 관측 (2026-09-17 01:04 KST): 로컬 프리플라이트 **29/29 PASS**.
Supervisor PID **53813**, session **lumen-benchmark-v3**, 첫 할당 성공.
GPU **Tesla T4**, RDKit **2026.03.6**, NumPy **2.1.3**, Python **3.13.15**.
상태 `running_batches`, 검증 **5/29** (재사용분), next **potency_000**.
신규 GPU 점수/과학적 게이트는 아직 pending. 작업은 백그라운드에서 지속된다.

실제 실행 명령 (Python 경로는 위와 동일):
```sh
python -u scripts/supervise_checkpointed_gpu.py \
  --plan results/validation/2026-09-16-benchmark-v3/checkpointed_v1 \
  --campaign results/validation/2026-09-16-benchmark-v3/checkpointed_v1 \
  --output results/validation/2026-09-16-benchmark-v3/gpu_evidence \
  --session lumen-benchmark-v3 --max-allocation-attempts 3
```

실행 로그: `results/validation/2026-09-16-benchmark-v3/supervisor_20260917.log`.
세부 로그: `checkpointed_v1/supervision/supervised-2f2abef6b289_runner.log` 및
`supervised-2f2abef6b289_environment.log`. 다음 단계는 state/runner 로그 관측,
완료 후 `gpu_evidence/decision.json` 검증 및 위 보조 분석이다. 중복 실행 금지.
`repair_required`이면 기존 archive/오류 로그를 먼저 검사하고, allocation cap은
자동 초기화하지 않는다. `git diff --check` PASS. 미해결: assay metadata 결측,
scaffold 의존성/모델 훈련 중복 가능성, 신규 GPU 결과 및 후보 biology/MD 게이트.


### GPU 모니터링 — 01:08 KST

Colab sessions로 T4 세션 유지 확인. 원격 exec의 `nvidia-smi`,
`ps -C gnina -o pid,etime,time,pcpu,pmem,stat` 및 gnina.log 읽기로 관측:
PID 3446 / CPU 133%, 경과 2:57 / CPU time 3:56, T4 545 MiB / 60 C /
순간 GPU 0%. 첫 조회의 도킹 progress 이후 m1 pose/CNN 표와 다음 탐색이
나타나 진행 확인. 아직 재사용 5/29만 검증되었고 potency_000 실행 중이다.
Kekulization 및 initial pose not within box 경고는 기록했으며 최종 배치
identity 검사 이전에 성공으로 간주하지 않는다. 원격 추가 조회 응답 지연은
있었지만 정상 종료했다. 재할당/재시작 없음, supervisor PID 53813 유지.
산출물 `results/validation/2026-09-16-benchmark-v3/monitor_20260917_0108.json`.
다음 단계: 다음 CHECKPOINT_VERIFIED 및 checkpoint status 확인.


### 자동 재개 및 지속 개발 승인

사용자가 GPU 종료 시 스스로 재개하고, 부정적 결과로 방법론 정리만 하고
끝내지 말고 계속 시도/발전할 것을 명시했다. DEVELOPMENT_STRATEGY와
SESSION_STATE에 지속 지침을 기록했다. 실패 게이트의 임의 완화는 없다.

설치된 `codex --help` 및 `codex queue --help`에서 현재 thread에 메시지를
queue하는 기능 확인. `scripts/wake_after_gpu.py`를 구현, `test_gpu_wake.py`
2 tests PASS (terminal/exit 감지, 전달 전 영속 기록, 정상 전달, timeout 시
중복 재전송 방지). 명령: `python -m unittest discover -s tests -p test_gpu_wake.py -v`.
`git diff --check` PASS. 실제 queue 전달은 GPU 이벤트 대기 중이며 아직 미검증.

watcher PID 54499; supervisor PID 53813. 60초마다 local state만 읽으며
GPU를 추가 할당하거나 중단하지 않는다. 잠금으로 중복 watcher 방지;
complete/repair_required/allocation_limit_reached/프로세스 종료 시 현재 대화
`01a0aaf0-de36-74f1-a47e-ce13b42b4167`에 재개 지침 1회 전달.
산출물 `results/validation/2026-09-16-benchmark-v3/checkpointed_v1/wake/`
(`watcher.json`, `watcher.log`, `watcher.lock`, 향후 `delivery.json`).
Mac 및 Codex app-server 실행 유지 필요. 전달 불명확/실패는 receipt를 보존하고
자동 반복 전달하지 않는다. 다음 GPU 계획으로 넘어갈 때 watcher를 다시 연결한다.

공식 문서도 로컬 scheduled work에 컴퓨터/앱 실행 유지를 요구한다:
https://learn.chatgpt.com/docs/automations?surface=app
이번 구현은 UI scheduled task가 아닌 설치된 CLI queue를 이용한 로컬 이벤트 감시다.
