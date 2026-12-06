# 현재 상태 점검 (2026-11-01)

사용자 요청: 현재 상태 파악. 전략·세션 기록·로드맵·최근 커밋과 로컬 원자료를
대조했다. 신규 실험/설계/모델 학습/GPU 실행 없이 문서 상태를 정정했다.

## 확인된 상태

- 프로그램은 LIMITED / plateau, full_project_passes=0. D06은 실험 검증 우선
  가설이며 결합·기능·선택성·ADMET 실측값은 저장소에서 확인되지 않았다.
- benchmark-v3 `gpu_evidence/decision.json`: n=140, rho=0.5119658168,
  95% CI [0.3734674923, 0.6291476167], 기준 rho≥0.30 및 CI 하한>0 통과.
  순위 신호의 제한적 검증이며 정량 친화도/후보 효능 검증이 아니다.
  supervision/state.json: complete, 29 verified, session_released=true.
  이번에는 전체 체크포인트 해시나 통계를 다시 검증하지 않았다.
- 계획된 MD는 **23/24 결과 블록**이다. `S1_synth` seed 202 로그는
  `TimeoutError: Timeout waiting for output`이며 결과 블록이 없다.
  별도 `D04_seed42_1ns.log`가 있어 단순 glob 완료 개수는 24가 되지만 계획상의
  D04 ID는 `D04de432f1ced`이다. `scripts/md_supervisor.sh`의 done_count가
  계획 목록 대신 glob을 세는 문제를 확인했다. 인과상 유력한 조기 종료 원인이며,
  실제 원격 실행/파일 소실 여부는 추가 조사 필요. 코드는 이번에 수정하지 않았다.
- 완성된 계획 실행 23개는 모두 1 ns / pilot이며 seed·입력 SMILES 문자열이
  계획과 일치한다. 원격 trajectory/원자 연결성/동역학 수렴을 재검증한 것은 아니다.

| 대상 | 반복 수 | seed별 최대 docked-pose RMSD의 중앙값 (Å) | 저장 분류 |
|---|---:|---:|---|
| D06f130eb01ce | 3 | 3.54 | MARGINAL |
| De3f21a808b86 | 3 | 3.88 | MARGINAL |
| C4_py_5F_3 | 3 | 4.02 | MARGINAL |
| C4_py_6Cl_3 | 3 | 4.05 | MARGINAL |
| D04de432f1ced | 3 | 4.59 | FAIL/DRIFT |
| L1 | 3 | 2.51 | STABLE |
| R2_genus | 3 | 3.29 | MARGINAL |
| S1_synth | 2 | 4.745 | FAIL/DRIFT; 3번째 미확인 |

분류 기준은 기존 코드 그대로 STABLE≤2.9, MARGINAL≤4.5, 나머지 FAIL/DRIFT.
따라서 기존 문서의 ‘모든 후보 MARGINAL’, ‘24/24 검증’, ‘대조군 전체 복제 완료’는
정정한다. 후보는 4 MARGINAL + 1 FAIL, STABLE 0. 전체 대조군 반복 게이트는 미완료다.
현재 결과는 1 ns pilot이며 장기 안정성이나 결합 친화도를 입증하지 않는다.

- 선택성 CSV: 5/5 Trp59 접촉, 0/5 Ile90 접촉. 구조적 가설이며 측정 선택성 아님.
- 아웃리치 tracker: 25명 중 `sent(2026-10-03)` 8명, verified 16명, todo 1명.
  replied 상태/미팅 결과 없음. 메일함을 보지 않았으므로 실제 회신 부재를 뜻하지 않는다.
- 출원 기록: `docs/patent/FILING_RECORD.md`에 KR 10-2026-0186259,
  D0 2026-09-29로 기록. 접수증/법률 기한 외부 검증은 이번 범위에 포함하지 않았다.
- 최신 커밋 eb9ec47 (2026-10-03): 1차 아웃리치 발송 표시.
  초기 git 상태는 untracked `.agents/`, `skills-lock.json`뿐이며 그대로 보존했다.

## 명령과 증거 경로

실행한 주요 읽기 전용 명령:

```sh
git status --short
git log -6 --date=iso --format='%h %ad %s'
bash src/generation/colabx.sh sessions
ps -axo pid,ppid,etime,comm
cat results/md/2026-09-24-campaign/md_summary.json
cat results/md/2026-09-24-campaign/S1_synth_seed202_1ns.log
cat scripts/md_supervisor.sh scripts/run_md_campaign.sh scripts/summarize_md_campaign.py
```

Python 표준 라이브러리(csv/json/re/statistics)로 계획의 8개 이름×seed 42/101/202를
열거하고 각 로그의 BEGIN/END 1개, RMSD, ns, seed, 입력 SMILES를 확인했다.
계획 외 완료 로그와 MD 요약도 비교했다. 기계 판독 결과:
`results/analysis/2026-11-01-status-audit/audit.json`.

검사 대상:

- `results/design/2026-09-24-dual-rank/md_campaign_members.csv`
- `results/md/2026-09-24-campaign/{*_1ns.log,md_summary.json}`
- `results/selectivity/md_shortlist_selectivity.csv`
- `results/validation/2026-09-16-benchmark-v3/gpu_evidence/decision.json`
- `results/validation/2026-09-16-benchmark-v3/checkpointed_v1/supervision/state.json`
- `docs/outreach/mailmerge/targets_seed.csv`

Colab 조회 성공: 현재 CLI 계정에는 **v2b / L4 1개**만 표시. 용도/실행 작업은 미확인.
`lumen-*` 세션은 목록에 없고 다른 계정은 확인하지 않았다. 로컬 프로세스 목록에서
LUMEN supervisor/MD runner/wake watcher는 관찰되지 않았다. 기존 v2b는 건드리지
않았다. CLI 0.6.0이 0.7.5 업데이트를 안내했으나 업데이트하지 않았다.

## 다음 실행 단계

1. MD 완료 판단을 계획된 member/seed별로 수정하고, S1 seed 202의 보존 결과를
   조사한다. 복구 불가 시 재실행 계획·자원을 별도 검토한다. 누락을 통과로 보지 않는다.
2. 사용자가 받은 회신/미팅 결과를 tracker에 반영하고 D06 합성 경로의 화학선택성
   전문가 검토와 실제 합성·FKBP12 결합 시험을 추진한다. 이번에는 외부 연락 없음.
3. 추가 무근거 생성 사이클 없이 BMP·calcineurin/NFAT·FKBP12.6·ADMET의 미측정
   상태를 유지한다.

세션 상태 및 PROJECT_LOG를 정정했다. 실행 코드 변경이 없어 테스트를 새로 돌리지
않았으며 최종 문서 차이는 `git diff --check`로 확인한다.
