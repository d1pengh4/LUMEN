# Paralog pose-drift 정규화 — L1–L3 identity 감사 항목 해소 (2026-09-16)

## 배경

2026-09-15 deep audit에서 L1–L3의 FKBP12↔FKBP12.6 포즈 비교가
`connectivity_equal=False`로 보고됐다(`lead_pose_identity.json`,
`paralog_atom_mapping.csv`: `index_identity_is_graph_mapping=False`,
chirality-aware `graph_mapping_count=0`). FKBP12 포즈에만 존재하는
스테레오 주석 때문에 입체 인식 그래프 매칭이 실패한 것이며, 스테레오를
무시하면 index identity는 유효한 매핑이었다(`index_mapping_without_stereo=True`).

## 수정

`src/scoring/paralog_pose_drift.py`를 D90b에서 검증된 정규화 기계로 교체:

- `d90b_paralog_pose.py`의 `skeleton`/`skeleton_query`/`skeleton_isomorphic`/
  `load_pose`/`ca_map`을 공용 import (방향족·입체·H-count 제거,
  비살균 RemoveHs).
- `mapped_min_rmsd()`를 `d90b_paralog_pose.py`로 추출해 양쪽 스크립트가 공유
  — 단일결합 스켈레톤의 모든 그래프 동형사상에 대한 최소 직접 RMSD
  (대칭 인식, 재정합 없음).
- 각 쌍은 RMSD 계산 전 **스켈레톤 동형 identity 게이트를 통과**해야 함
  (실패 시 ValueError — fail-closed).

## 결과 (`results/selectivity/paralog_pose_drift.csv`)

21/21 쌍 identity 게이트 통과. 이전(naive index-match) 대비 변화는 대칭
분자에서 소폭 감소:

| ligand | 이전 RMSD (Å) | 정규화+대칭인식 RMSD (Å) |
|---|---|---|
| FK506 | 0.78 | 0.78 |
| C4_py_5CN_2 | 1.12 | 0.97 |
| C4_bz_4CF3 | 1.77 | 1.27 |
| C4_py_2F_3 | 1.78 | 1.69 |
| L1 | 4.37 | 4.37 |
| L2 | 5.35 | 5.32 |
| L3 | 6.87 | 6.87 |

(나머지 14개도 ≤0.07 Å 차이로 동일 해석 유지.)

## 해석

- 감사의 `connectivity_equal=False`는 표현 artifact로 확정 — 실제 분자
  불일치 아님. index-matched 수치가 우연히 거의 정확했지만, 이제 identity가
  **검증된** 상태에서 계산된다.
- L1–L3는 검증된 identity 하에서도 4.37–6.87 Å로 FKBP12.6에서 재배향됨
  — 구조적 선택성 신호 확인(ΔΔG 아님, counter-screen assay가 결정 수단).
- FK506이 0.78 Å로 양쪽 포켓에서 포즈 유지 — 양성 대조 일관.
- D90b 회귀 확인: 리팩터 후에도 6.68 Å 동일 출력.
- 60 unittest PASS (tests/ 변경 없음).
