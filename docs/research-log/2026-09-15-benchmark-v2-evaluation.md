# Benchmark-v2 실행 기록 — 2026-09-15

## 목적과 승인

사용자는 평가 체계 개선과 필요한 GPU 사용을 승인했으며 효율적인 진행을 요청했다.
기존 AUC≥0.70 및 후보 CNNaffinity≥7.0 기준은 유지한다. 추가 평가의 자료 선택,
물성 caliper, 균형 기준, bootstrap 판정은 `2026-09-15-benchmark-v2-plan.md`에
새 도킹 점수를 보기 전에 고정했다. 테스트 대조군은 presumed negative이며 실측
inactive로 취급하지 않는다. 새로운 후보 구조 생성은 수행하지 않았다.

## 로컬 자료 준비 완료

1. Cycle-4의 원본 체크포인트를 재검증하여 기존 60개 점수를 확보했다.
2. 초기 로컬 풀: eligible 1,159개, 20 active에 40 decoy 배정 성공. 그러나
   logP/HBD/HBA 표준화 평균 차이(SMD)가 0.2784/0.4093/0.6799로 기준 0.25를
   넘었다. `local_pool_v3/`에 실패를 보존했고 해당 집합으로 GPU를 실행하지 않았다.
3. 기준을 바꾸지 않고 ChEMBL 공개 molecule API를 10페이지(각 1,000개) 조회했다.
   MW250–550, QED≥0.4; seed20260915의 고정 offset 목록 사용. 원본 JSON과 요청
   인자/해시 보존. 기존 cache와 합쳐 10,683행, 정규화·제외 후 eligible 10,130개.
4. score-blind linear assignment로 각 active에 두 개씩, 서로 다른 decoy 40개를
   배정했다. 다섯 물성 모두 사전 균형 기준을 통과했다.

| 물성 | 기존 SMD | 새 SMD | 기존 AUC (큰 값 우선) | 새 AUC |
|---|---:|---:|---:|---:|
| MW | 1.381216 | 0.037562 | 0.828750 | 0.505000 |
| logP | 0.346765 | 0.075042 | 0.361250 | 0.478750 |
| HBD | 1.316253 | 0.000000 | 0.197500 | 0.500000 |
| HBA | 0.325038 | 0.200569 | 0.434375 | 0.456250 |
| Rotatable bonds | 0.557123 | 0.014469 | 0.674375 | 0.490000 |

판정: 모든 |SMD|≤0.25 및 모든 단변량 AUC∈[0.35,0.65] PASS.
새 집합의 가장 강한 방향 선택 단변량 AUC는 HBA 역방향 0.54375이다.
이는 이 다섯 변수의 균형 확인이며 모든 구조·물성 편향이 제거되었다는 주장은 아니다.

기존 active 20개는 로컬 ligand table과 입체화학을 보존한 identity로 결합했다.
모두 direct-binding으로 표기되었고 pChEMBL7.14–9.35 범위다. GNINA와의
Spearman=0.279974. 선택된 작은 표본과 assay 이질성이 있어 독립적인 효능 검증으로
취급하지 않는다.

## 실패 및 복구 기록

- `local_pool/`: known-ligand 제외 목록의 다성분 염까지 single-component eligibility를
  적용해 중단. benchmark에는 단일 성분을 요구하되, 제외 목록은 전체 구조와 개별
  성분을 모두 보수적으로 제외하도록 수정했다. 염을 새로운 inactive로 취급하지 않는다.
- `local_pool_v2/`: non-isomeric identity로 potency 자료를 결합하면서 여러
  입체이성질체가 충돌해 one-to-one join이 중단. exclusion은 stereo-insensitive로
  유지하고, 실제 potency 결합은 isomeric identity로 구분했다.
- 위 두 실행은 구현 오류이며 과학적 gate 실패와 구분한다. `local_pool_v3/`의
  composition 실패는 유효한 음성 결과다. 모든 실행 로그를 보존했다.

## GPU 계획 및 현재 실행

- Plan ID: `afc0546124059091e7638bc0ce046f94af48d4cbbaceebc020ea2f00a02cb9ad`.
- Session: `lumen-benchmark-v2`; attempt: `supervised-3208517a85c7`.
- T4 첫 배정 시도 성공. 최대 배정 시도 3회로 제한하는 supervisor 옵션을 추가했다.
- 총 13배치. 동일 프로토콜의 smoke+20 active에 해당하는 **5배치 재사용**,
  새 decoy40개에 해당하는 **8배치만 새로 실행**한다.
- 재사용은 donor 계획·영수증·원본 SDF·수용체·실행 환경을 검증하고, 새로운 receipt와
  별도 `reuse_provenance.json`을 기록했다. 이것은 active의 독립적인 재실험이 아니다.
- 각 새 배치도 binary/RDKit/수용체/seed/전처리 fingerprint 일치를 요구한다.
- 로컬 신규40개 구조 준비 8/8배치 성공(RDKit2026.03.3). GPU는 donor와 동일한
  RDKit2026.03.6이므로 로컬 준비 결과를 GPU gate 통과로 대체하지 않는다.
  UFFTYPER charge 경고가 일부 있었으나 로컬 준비는 완료되었다.
- **작성 시점 GPU outcome pending.** 부분 점수로 전체 AUC나 통과를 선언하지 않는다.

## 코드 및 검증

- `src/scoring/benchmark_bias.py`: score-blind matching, 물성 진단, 원본 점수 재검증,
  알려진 구조 제외, 입체화학을 보존한 potency 연결, 자료 manifest.
- `src/data/collect_benchmark_decoys.py`: 최대 10페이지의 공개 source snapshot 수집.
- `scripts/benchmark_gpu.py`: composition 검증, 동결 계획, exact donor 재사용,
  matched cluster bootstrap 및 control-only evidence export.
- `scripts/gnina_checkpoints.py`: benchmark 계획을 전용 exporter로 분기. 기존 후보
  export 로직은 유지한다.
- `scripts/supervise_checkpointed_gpu.py`: 선택적 누적 배정 시도 상한. 기존 기본값은
  무제한 재시도이며 이번 작업만 3회 상한을 사용한다.
- `scripts/render_benchmark_comparison.py`: 로컬 PNG/SVG 비교 그림.
- `tests/test_benchmark_bias.py`, `tests/test_gpu_supervisor.py`: score-blind selection,
  caliper 실패·중복·불완전 cluster·비유한값 거절, bootstrap 방향, control-only export,
  배정 시도 상한. 테스트 데이터는 합성 fixture이며 연구 증거가 아니다.
- **58 tests PASS** (`tests_58.log`, 1.387s). `git diff --check` PASS.
- 물성 비교 그림 `composition_comparison.png`를 렌더링하고 육안 확인했다.

## 재현 명령

`PYTHON`은 아래 lumen 환경 인터프리터를 뜻한다:
`/usr/local/Caskroom/miniforge/base/envs/lumen/bin/python`.
기존 출력 폴더는 덮어쓰지 않으므로 재실행에는 새 output 경로를 지정한다.

```bash
python src/scoring/benchmark_bias.py \
  --plan results/design/2026-09-12-cycle4/checkpointed_gpu_v1 \
  --output results/validation/2026-09-15-benchmark-v2/local_pool_v3
python src/data/collect_benchmark_decoys.py \
  --local-pool data/processed/chembl_negatives.csv \
  --output results/validation/2026-09-15-benchmark-v2/expanded_pool
python src/scoring/benchmark_bias.py \
  --plan results/design/2026-09-12-cycle4/checkpointed_gpu_v1 \
  --negative-pool results/validation/2026-09-15-benchmark-v2/expanded_pool/pool.csv \
  --output results/validation/2026-09-15-benchmark-v2/expanded_match
python scripts/benchmark_gpu.py prepare \
  --matched results/validation/2026-09-15-benchmark-v2/expanded_match \
  --donor results/design/2026-09-12-cycle4/checkpointed_gpu_v1 \
  --output results/validation/2026-09-15-benchmark-v2/checkpointed_gpu_v1
python scripts/supervise_checkpointed_gpu.py \
  --plan results/validation/2026-09-15-benchmark-v2/checkpointed_gpu_v1 \
  --campaign results/validation/2026-09-15-benchmark-v2/checkpointed_gpu_v1 \
  --output results/validation/2026-09-15-benchmark-v2/gpu_evidence \
  --session lumen-benchmark-v2 --max-allocation-attempts 3
python -m unittest discover -s tests -v
python scripts/render_benchmark_comparison.py results/validation/2026-09-15-benchmark-v2
```

## Artifact root

`results/validation/2026-09-15-benchmark-v2/`

- `local_pool*/execution.log`: 초기 구현 실패와 로컬 pool 시도 기록.
- `local_pool_v3/{matched_controls.csv,coverage.csv,report.json,manifest.json}`.
- `expanded_pool/{page_*.json,pool.csv,manifest.json,execution.log}`.
- `expanded_match/{matched_controls.csv,coverage.csv,historical_controls.csv,
  historical_active_potency.csv,report.json,manifest.json,execution.log}`.
- `checkpointed_gpu_v1/{plan.json,source.pdb,runtime.py,matched_controls.csv,
  selection_manifest.json,reuse_provenance.json,donor_archives/,checkpoints/,
  supervision/,attempts/,status.json}`.
- `local_preflight/{controls_*/input.sdf,report.json}`.
- `supervisor.log`, `prepare.log`, `tests_57.log`, `tests_58.log`.
- `composition_comparison.{png,svg}`.
- 완료 후 `gpu_evidence/{evidence.csv,decision.json,manifest.json}` 및
  `benchmark_comparison.{png,svg}` 생성 예정. 미완료 시 존재하는 것으로 간주하지 않는다.

## controls_030 실패·복구 (2026-09-15 ~20:25 KST)

- 원격 worker가 `controls_030`에서 `Malformed or unscored GNINA pose`로 종료.
  진단: m2 = `CCN(CC)c1ccccc1C[S+]([O-])c1nccn1-c1ncccc1OC`(입력은 전하분리형
  설포사이드)의 5개 출력 레코드가 `S+═O-` **이중결합**으로 기록되어 O-의
  explicit valence가 2가 됨 → sanitize 실패 → 레코드 전체가 None.
  gnina/obabel writer artifact이며 좌표·원자 순서·property block은 정상.
- `repair_charge_bond_records` 추가: ±1 전하 쌍의 다중결합만 단일결합으로
  강등(입력 표현과 동일), `AssignStereochemistryFrom3D`로 입체 복원 후 재기록.
  다른 malformed 유형은 거부. `recover_parser_archive`가 해당 오류 서명도
  처리하도록 확장, `parser_recovery.json`에 raw 해시·수리 규칙·레코드 인덱스 기록.
- 실제 아카이브에 적용: 5개 m2 포즈 전부 수리·살균·**설포사이드 입체중심 포함
  identity 검증 통과** → `controls_030` 체크포인트 수락(8/13). scores: m2
  CNNaffinity 6.4306 등 5/5. 원본 tar는 보존, recovered tar가 체크포인트가 됨.
- `run_checkpointed_colab.py`의 복구 트리거를 두 오류 서명 모두로 확장.
- 회귀 테스트 2개 추가(전하쌍 수리+검증, 비지원 malformed 거부) → **60 tests PASS**.
- Supervisor 재개(attempt `supervised-89fb1121ef57`), controls_035부터 진행 중.
  배정 상한 3회 유지(누적 카운터는 이전 실행의 1회를 포함).

## T4 용량 부족으로 일시 중단 (2026-09-15 ~20:35 KST)

- `controls_035` 할당 시도에서 Colab `assign` 엔드포인트가 503 Service
  Unavailable을 연속 반환(구글 측 T4 용량 부족; 프로젝트 코드 문제 아님).
- 배정 카운터가 상한 3에 도달(이전 실행 1회 + 재개 실행 2회) → supervisor가
  `allocation_limit_reached`로 정상 종료. 손상·손실 없음.
- **중단 지점: 8/13 verified, next_batch = `controls_035`** (남은 decoy 25개,
  5배치: controls_035/040/045/050/055).
- 재개 절차(용량 회복 후): 동일 supervisor 명령 재실행 — 체크포인트가
  controls_035부터 자동 재개. 배정 카운터는 `supervision/state.json`에
  누적되므로 재실행 전 `allocation_attempts`를 0으로 리셋하거나
  `--max-allocation-attempts`를 상향해야 추가 시도가 허용됨.
- 상태: `checkpointed_gpu_v1/supervision/state.json` →
  `status=allocation_limit_reached`, `attempt=supervised-3dbddfa60258`.

## 최종 결과 — CONTROL GATE FAILED (2026-09-16)

13/13 배치 검증 완료, export: `gpu_evidence/{evidence.csv(60행),decision.json,
manifest.json}` (전체 체크포인트 영수증 + 해시 포함). 세션 정상 해제.

- **GNINA AUC = 0.55375** (95% 부트스트랩 CI 0.406–0.699, 0.5 포함) —
  물성 균형 대조군에서 사실상 무작위 수준. 게이트 0.70 미달 → **FAIL**.
- 최강 지향 descriptor AUC = 0.54375. GNINA − descriptor = +0.010,
  paired bootstrap 95% CI [−0.159, +0.149] → 0 포함, 우위 없음.
- 분포: actives CNNaffinity 6.006–7.268 (평균 6.47), decoys 5.465–7.422
  (평균 6.35) — 최고 decoy 점수가 최고 active를 초과.
- 해석: 역대 0.76875 AUC는 상당 부분 물성 불균형(MW 편향) 산물이었음이
  확인됐다. **본 벤치마크에서 GNINA는 알려진 활성물질과 물성-매칭
  presumed decoy를 변별하지 못한다.** 단, decoy는 실측 비결합체가
  아니므로 AUC 하한 해석이며, 공유 스캐폴드 0·중앙 Tanimoto 0.25로
  양호한 ranker라면 분리가 기대됐다는 점에서 실질적 음성 신호다.
- `next_step = review_scoring_limitations_before_design`.
  후보 생성·순위 주장은 대체 랭킹 증거가 확보되기 전까지 잠금 유지.
  CNNaffinity ≥7.0 임계값은 point-estimate 관례일 뿐 검증된 enrichment를
  뒷받침하지 못하게 됐다.
- 방법론적 기여(논문 후보): 물성 편향 탐지 → 매칭 대조군 재구축 →
  재검증이라는 절차 자체가 이전 제어군 PASS를 정직하게 번복한 사례.
