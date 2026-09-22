# RF scaffold 제외 비교 및 GPU DNS 복구

## 실제 수행

v3 표본 140개 중 배포 RF의 학습 구조(입체 제거 identity) 중복 **101개**,
학습 scaffold 중복 **108개**. 배포 모델의 직접 예측으로 검증하면 안 된다.
`benchmark_v3_diagnostics.py prepare`로 score-independent inputs를 만들었다:
B-only 137개, B assay Ki/Kd median 확보 100개, scaffold 100개, 최대 군집 10개.

`benchmark_v3_rf_crossfit.py`로 배포 모델과 동일한 Morgan radius2/2048,
RF 400 trees/random_state42의 고정 레시피를 사용했다. 학습 512개와 평가
140개의 scaffold 합집합에 GroupKFold(5)를 적용하고 평가 scaffold 전체를
각 fold의 학습에서 제외. nonstereo identity 및 scaffold overlap 모두 0 검증.
Acyclic 구조는 하나의 군집으로 묶었다. 원본 모델과 학습 데이터 hash/row 순서
일치를 확인했으며 모델 덮어쓰기·튜닝·후보 생성은 수행하지 않았다.

- 전체 140개: Spearman **0.7362293619**.
- 신규 120개: **0.7535075565**.
- B-only 137개: **0.7396598061**.
- B assay Ki/Kd median 100개: **0.7930316503**.
- 고정 OOF 예측에 대한 scaffold cluster bootstrap (100군집, 2000회,
  seed20260917, 각 군집 내부 분자 모두 유지): 95% **[0.6232579420, 0.8165749812]**.
  이 구간은 모델 재학습 불확실성을 포함하지 않는다.
- held-out training max Tanimoto ≥0.30: 137/140. 이것은 potency AD만이며
  기존 scorer의 dual-AD 통과와 같지 않다.

회고적 보조 실험이며 독립 전향 검증이나 새로운 candidate-release gate가
아니다. GNINA의 주 게이트는 그대로 pending이고 후보 생성 잠금 유지.
학습/평가 scaffold 제외는 확인했으나 다른 scaffold의 유사 구조 및 assay
의존성, 표본 범위의 영향을 추가 검토해야 한다. RF로 즉시 전환하지 않는다.

## 재현 명령 및 산출물

Python `/usr/local/Caskroom/miniforge/base/envs/lumen/bin/python` 사용.
```sh
python scripts/benchmark_v3_diagnostics.py prepare --plan results/validation/2026-09-16-benchmark-v3/checkpointed_v1 --output results/validation/2026-09-16-benchmark-v3/diagnostic_inputs_20260917
python scripts/benchmark_v3_rf_crossfit.py --plan results/validation/2026-09-16-benchmark-v3/checkpointed_v1 --output results/validation/2026-09-16-benchmark-v3/rf_crossfit_20260917
python -m unittest discover -s tests -q
python -m unittest discover -s tests -p test_benchmark_v3_diagnostics.py -v
```
전체 suite 65 PASS 후 신규 diagnostics tests 3 PASS. 실제 RF 5 folds 완료 및
140/140 유한 예측, manifest hash 검증 완료. `git diff --check` PASS.
RF 출력: `rf_crossfit_20260917/{recipe.json,predictions.csv,diagnostics.json,
manifest.json,sensitivity.json}`. Inputs: `diagnostic_inputs_20260917/`.
모든 경로는 `results/validation/2026-09-16-benchmark-v3/` 아래.

## GPU 복구 / 자동 재개

2026-09-17 03:07 KST 기존 supervisor는 DNS NameResolutionError를 terminal로
잘못 분류하여 repair_required 종료. 6/29 verified (신규 potency_000 포함).
Watcher는 03:07 KST 현재 thread로 메시지 queue 성공, message id
`01a0ab66-d3fe-7ee0-9616-49d0e19253da`. 큐 수신 성공과 자동 turn 실행은 구별한다;
이번 작업은 사용자 continue 요청으로 재개한 것이다.

19:10 KST Colab sessions 조회: stale session 1개 정리, active 없음 확인.
DNS 오류만 transient classifier에 추가; integrity 오류는 여전히 terminal.
수정 회귀검사 포함 65 PASS. 기존 state/오류 로그 보존, allocation counter 유지.
두 번째 T4 할당 성공: `supervised-9ac89b1263ea`, session `lumen-benchmark-v3`.
19:11 KST `running_batches`, 6/29, next `potency_005`.
Supervisor **57100**, 재연결 watcher **57110**, 누적 할당 2/3.
기존 delivery는 `checkpointed_v1/wake/delivered_dns_failure_20260917/`에 보존.
새 watcher는 `checkpointed_v1/wake/watcher.json`, 로그는 `watcher.log`.
복구 로그 `supervisor_recovery_20260917.log`, 테스트 로그 `tests_recovery_20260917.log`.
기존 상태 `checkpointed_v1/supervision/state_before_dns_recovery_20260917.json`.

## 다음 실행

중복 supervisor를 띄우지 않고 현재 배치 수집을 지속. 완료/오류 시 watcher가
현재 thread로 재개 요청. 로컬 호스트와 Codex app-server 실행 유지 필요.
29/29 완료 및 기본 export 검증 후 아래 명령을 실행한다:
```sh
python scripts/benchmark_v3_diagnostics.py analyze --plan results/validation/2026-09-16-benchmark-v3/checkpointed_v1 --inputs results/validation/2026-09-16-benchmark-v3/diagnostic_inputs_20260917 --evidence results/validation/2026-09-16-benchmark-v3/gpu_evidence --output results/validation/2026-09-16-benchmark-v3/supplemental_diagnostics
```
이후 RF와 GNINA를 같은 identity/label 집합으로 비교하고 새 검증 계획을
동결한다. 부정적 GNINA 결과만으로 프로젝트를 종료하지 않는다.


### 지연 queue 재개 이벤트 검증

첫 attempt DNS 오류에 대한 큐 메시지가 복구 후 이 대화에 도착하여 turn이
실행되었다. 현재 supervisor 57100, runner 57134, watcher 57110 alive;
`supervised-9ac89b1263ea`의 `running_batches` 상태이므로 이전 오류의 지연
이벤트로 판정했다. 중복 재시작/할당 없음. `load_plan`+`cached`로 6개 모든
checkpoint receipt/hash/protocol/identity/score 재검증 PASS, next potency_005.
산출물 `results/validation/2026-09-16-benchmark-v3/queued_event_recheck_20260917.json`,
파서 경고 로그 `queued_event_recheck_20260917.stderr.log`.
다음 단계와 게이트는 동일: 현재 GPU 수집 지속, 종료 후 완전한 evidence만
평가하며 후속 보조 분석과 RF 비교를 진행한다. 새 watcher는 계속 watching.


### 연속 모니터링 19:41–19:42 KST

원격 potency_015 로그 4개 pose table 및 마지막 탐색 확인, CPU137%,
15:58 elapsed. 이후 19:42 CHECKPOINT_VERIFIED potency_015, local receipt 및
status 9/29 확인; potency_020 시작. 기존 supervisor57100/watcher57110 유지,
재시작 없음. 모니터 산출물 `results/validation/2026-09-16-benchmark-v3/monitor_20260917_1942.json`.
다음은 남은 20개 배치 수집과 완전한 evidence 평가. 현재 과학적 게이트 pending.
