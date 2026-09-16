# Benchmark-v3 — potency-ranking 설계·플랜 동결 (2026-09-16, 미실행)

## 배경

Benchmark-v2는 "active vs 물성-매칭 presumed decoy 변별"을 물었고
GNINA AUC 0.55375로 게이트 실패. 그러나 후보 선별의 실제 질문은 다르다:
**측정된 결합 potency를 CNNaffinity가 순위 매길 수 있는가.** v2 실패와
별개 가설이며, v3는 이를 ChEMBL 실측치로 직접 검정한다.

탐색적 프로브(비용 0): v2의 20개 active CNNaffinity vs ChEMBL median
pChEMBL → Spearman ρ=0.234 (p=0.32, n=20) — 검정력 부족으로 판정 불가,
v3 필요성 확인.

## 설계

- 소스: `data/processed/fkbp12_activities.csv`, standard_type ∈ {Ki,Kd,IC50}
  (binding만; EC50 제외), 분자별 median pChEMBL → 689개 unique isomeric.
- 표본: potency 구간 [0,5.5,6.5,7.5,8.5,12] 5개 빈에서 각 24개 계층 표본
  (seed 20260916) = **신규 120개** + v2 검증 active **20개 재사용**
  (smoke+4배치, donor provenance) = 총 140개, 29배치.
- 프로토콜·런타임·수용체: v2 donor와 동일 (source.pdb/runtime.py 복사,
  해시 고정). plan_id `9502cd7d…`.
- **사전선언 게이트**: point Spearman ρ ≥ 0.30 AND 하위 95% bootstrap CI
  > 0 → `potency_ranking_passed`. n=140이면 ρ≥0.25도 검출 가능한 검정력.
- 해석 한계(기록): 혼합 assay(Ki/Kd/IC50)는 상관을 attenuate → 보수적
  추정. 통과 시에도 "제한된 범위 내 랭킹 신호"이지 calibrated affinity
  모델이 아님. 실패 시 GNINA는 포즈 신호로 강등되고 랭킹 통화는
  RF potency 모델(ρ 0.749, 실측 검증됨)+구조 규칙으로 이동.

## 산출물

`results/validation/2026-09-16-benchmark-v3/checkpointed_v1/{plan.json,
source.pdb,runtime.py,potency_selection.csv,selection_manifest.json,
reuse_provenance.json,donor_archives/,checkpoints/(5 reused)}`.
스크립트: `scripts/benchmark_v3_potency.py` (prepare/export).

## 다음 실행 단계

로컬 프리플라이트(선택 SMILES 파싱/임베딩 확인) 후 동일 supervisor 패턴으로
T4 실행: `scripts/supervise_checkpointed_gpu.py --plan … --campaign …
--output results/validation/2026-09-16-benchmark-v3/gpu_evidence
--session lumen-benchmark-v3 --max-allocation-attempts 3`.
