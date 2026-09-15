# LUMEN 심층 분석 — 2026-09-15

## 결론과 분석 범위

LUMEN은 계산 후보 생성·선별·증거 보존의 기반을 갖췄다. 그러나 신규 화합물의 실제 결합력, BMP 활성, 비면역억제성, FKBP12.6 선택성은 미검증이다. 현재 가장 큰 병목은 생성량보다 **평가 지표가 실제 목표를 얼마나 반영하는가**이다. 이번 감사에서 분자량 단독 정렬이 현재 GNINA 대조군 AUC보다 높다는 사실을 확인했다. 다음 GPU 설계 캠페인 전에 대조군 편향과 평가 범위를 점검하는 것이 우선이다.

개발 전략·세션 상태·로드맵·실행계획·README·논문 일부·학습/생성/도킹/후처리/MD 코드와 Cycle-3·4 원본 체크포인트를 대조했다. 전 파일의 전수 보안 감사나 신규 실험 검증은 아니다. 기준 커밋은 `e2a392a`; 시작 시 working tree는 clean이었다. 신규 GPU 실행, 모델 재학습, 화합물 공개, 외부 연락은 하지 않았다.

## 1. 직접 재검증한 현황

| 항목 | Cycle-3 | Cycle-4 |
|---|---:|---:|
| 검증된 체크포인트 | 19/19 | 18/18 |
| 후보 기록 | 19 | 17 |
| strict 후보 | 7 | 6 |
| CNNaffinity 최고 | 7.103742 | 6.859972 |
| strict 최고 | 7.103742 | 6.788339 |
| stock-complete 경로 제안 보유 | 4 | 17 |
| strict + CNNaffinity ≥7 + 경로 제안 | 0 | 0 |
| control AUC | 0.76875 | 0.76875 |
| full_project_passes | 0 | 0 |

`load_plan`, `cached`, `review_completed_campaign.review`를 실제 저장 산출물에 실행했다. 계획·수용체·SDF 점수·체크포인트 영수증·export 해시·route tree 일치 검증을 통과했다. 재검토 결과는 원본을 덮어쓰지 않고 별도 폴더에 저장했다.

- 36개 기록에는 같은 구조 3개가 두 번 등장한다. **고유 isomeric canonical SMILES는 33개**다. 별도 reference 행은 이 집계에 포함하지 않았다.
- D04/C4_bz_3Cl4F, D07/C4_py_5CN_2, De3/C4_py_6CN_3는 각각 동일 구조이며 점수도 일치한다. 이것은 재현성 근거이며 신규 구조 성과로 중복 집계하면 안 된다.
- 경로 제안 보유 후보 최고점 개선: **+0.0716323853**. strict이면서 경로 제안을 보유한 후보 최고점 개선: **0.0**.
- cap 변형 17개의 관측 결과는 이 범위의 정체 검토를 지지한다. 136개 전체의 GNINA 점수, 다른 scaffold의 한계, 물리적인 결합력 상한을 측정한 것은 아니다. 두 개의 추가 개선 간격을 관측한 것으로 세어서는 안 된다.

근거: `results/analysis/2026-09-15-deep-audit/{audit.json,overlap.csv,cycle3_review/,cycle4_review/}`.

## 2. 최우선 발견: 대조군의 분자량 편향

동결된 Cycle-4 계획에서 **실제로 사용한 20 active + 40 presumed decoy**를 가져와 RDKit descriptor를 계산했다.

| 측정 | active | presumed decoy |
|---|---:|---:|
| 분자량 중앙값 | 431.8445 | 358.8230 |
| logP 중앙값 | 3.1811 | 3.7306 |
| QED 중앙값 | 0.5929 | 0.6071 |

| 정렬 지표: 큰 값 우선 | 같은 60개에서 ROC-AUC |
|---|---:|
| 분자량만 사용 | **0.82875** |
| GNINA CNNaffinity | **0.76875** |
| logP만 사용 | 0.36125 |
| QED만 사용 | 0.47875 |

**해석:** 이 대조군은 단순한 물성만으로도 높은 구분 성능이 나온다. GNINA가 분자량에 의존한다거나 두 AUC 차이가 통계적으로 유의하다고 입증한 것은 아니다. 다만 현재 AUC만으로 표적 특이적인 결합 판별 능력이나 동족체 내부의 정량적 affinity 순위를 입증할 수 없다. `build_enrichment_set.py`는 공통 MW/QED 범위에서 임의 분자를 고르며 active별 물성을 맞추지 않는다. decoy는 실측 비결합 물질도 아니다.

기존의 사전 정의된 **AUC ≥0.70 점추정 gate는 PASS 그대로 유지**한다. 평가 범위의 한계가 새로 확인됐으므로 향후의 더 강한 주장에는 추가 검증이 필요하다.

탐색적 class-stratified bootstrap(분자 단위 복원추출, seed=20260915, 10,000회)의 GNINA AUC 95% percentile 구간은 **0.644969–0.875000**이었다. scaffold 의존성을 반영하지 않으므로 일반화 신뢰구간으로 확대하면 안 된다. 하한을 새 gate로 도입하지 않는다. 같은 60개를 두 번 측정한 것은 독립적인 외부 검증 두 건이 아니다.

권고: 기존 benchmark를 보존하고 별도 버전으로 MW/logP/HBD/HBA/rotatable bonds 분포를 맞춘 대조군을 만들며, 단순 descriptor baseline과 같은 조건에서 비교한다. 가능한 실측 inactive, scaffold/source 분리, 알려진 유사체의 potency 순위 검증을 별도로 설계한다. 이는 재설계 권고이며 이번 세션에서 새 benchmark 통과를 선언하지 않았다.

## 3. ML: 학습 검증과 실제 설계 집합의 차이

장점:

- 구조 정규화와 중복 제거, enrichment 구조의 classifier 학습 제외.
- Ki/Kd 우선 집계와 median 사용, scaffold split.
- classifier/regressor의 training ID 일치 검사, 각 모델의 개별 AD 참조 구조 보존.
- 불확실성 지표와 미측정 생물학 상태를 별도로 저장.

현재 `models/training_metrics.json`은 direct-binding 512개, scaffold Spearman **0.749074**, MAE **0.673871**을 기록한다. 이번 세션에서 학습을 재실행해 얻은 수치는 아니다.

실제 후보 표에서 계산한 `pred_pchembl`–`cnnaffinity` Spearman은:

- Cycle-3 n=19: **0.019307**.
- Cycle-4 n=17: **0.137988**.

두 계산 모델의 순위가 이 선택된 집합에서 거의 일치하지 않는다. 어느 모델이 실측 binding을 더 잘 맞히는지는 이것으로 알 수 없다. 표본이 작고 선택 범위가 제한되었으며 ML 점수는 반올림되어 있다. 그럼에도 RF 점수 상승을 GNINA 개선으로 취급할 근거는 없다.

AD ≥0.30과 novelty <0.40는 알려진 구조에 충분히 가까우면서도 너무 가깝지 않은 좁은 선택 공간을 만든다. 이는 설계상 선택이지 신뢰도가 보정된 확률 구간이 아니다. ECFP는 현재 chirality를 사용하지 않아 입체이성질체 효능 차이를 학습하는 데 한계가 있다.

추가 데이터 감사: 로컬 `fkbp12_activities.csv`의 `confidence_score`는 **819/819 누락**이다. 코드가 열을 보존하는 것과 실제 assay confidence를 확보한 것은 다르다. 필요한 경우 assay metadata를 명시적으로 결합해야 한다. 학습 provenance도 양성 CSV 해시는 있지만 음성 cache·전체 학습 환경·전체 설정을 포괄하는 완전한 manifest는 아니다.

## 4. 생물학적 목표: binding에서 BMP 기능으로 가는 연결이 열려 있다

프로젝트의 가장 중요한 질문은 “FKBP12에 결합하면서 calcineurin 억제를 피한 분자가 BMP 기능을 충분히 회복하는가?”다. 현재 평가 축은 binding proxy, 물성, 합성 경로에 집중되어 있고 이 기능적 연결을 직접 관측하지 못한다.

원래 FK506 연구는 FKBP12 결합과 calcineurin 억제의 복합 작용을 보고하며, 다른 FKBP12 ligand가 효과를 동일하게 재현하지 못했다고 설명한다. 따라서 calcineurin 회피와 BMP 효과 보존의 동시 달성은 별도 검증 가설이다. 이것은 프로그램 불가능성의 증명도 아니다. 출처: [Spiekerkoetter et al., JCI 2013](https://www.jci.org/articles/view/65592).

후속 실험 설계 문서에는 binding, BMP 반응(pSMAD1/5 또는 ID1 등), calcineurin/NFAT, FKBP12.6 counter-screen을 서로 분리해야 한다. binding 및 두 counter-screen만으로 PAH/BMP 가설 검증이 끝나지는 않는다. 이번 감사는 임상 유효성 평가나 치료 권고가 아니다.

## 5. 합성·선택성·MD 증거의 경계

### 합성

17/17 stock-complete route는 운영상 진전이다. 그러나 `solved`는 계획이며 수율·입체선택성·현 재고·실험 합성 성공은 아니다. `not_found`는 해당 stock/policy/시간 예산 아래 탐색 결과이며 `unmakeable` 또는 `non-synthesizable`로 번역하면 안 된다. 따라서 현재 trade-off는 정확히는 **GNINA 점수와 경로 탐색 성공 간 관측 trade-off**다. D90b의 화학적 합성 가능성까지 기각할 수 없다.

### FKBP12.6 및 calcineurin

`paralog_pose_drift.py:78–80`은 atom index가 동일하다고 가정하고 좌표를 빼며 identity/stereo 검사를 하지 않는다. 실제 21개 쌍을 검사했다:

- Cycle-4 17개와 FK506은 stereo-aware graph mapping에 index 대응이 포함됨.
- L1–L3는 stereo-aware mapping 실패. 추가 검사에서 heavy-atom index/bond 대응은 있으나 FKBP12.6 SDF의 수소 표현 및 stereochemistry가 원본과 다름을 확인.
- 따라서 “원자 순서가 뒤섞였다”는 결론은 내리지 않는다. 수소 정규화·지정 stereo 확인·대칭 원자 처리를 보강한 후 이 세 비교를 다시 해석해야 한다. 저장 좌표가 잘못되었다는 증명도 아니다.

여러 후보에 symmetry mapping이 존재한다. symmetry를 고려하지 않은 RMSD는 재배향 크기를 과장할 가능성이 있다. 큰 RMSD는 배제나 약한 binding의 직접 증거가 아니며, 단일 FK506 대조군의 pose 유지가 선택성 분류기를 검증하지도 않는다. calcineurin까지의 거리도 안전성 판정이 아니다.

### MD

새 MD 구현은 seed, NVT/NPT, docked pose 기준과 production 기준 RMSD, pocket contact를 분리한다. 개선 방향은 적절하지만 새로운 GPU protocol의 실제 smoke와 matched replicated MD는 미완료다. 과거 1 ns 결과와 현재 G3 기준은 분리해야 한다. README의 “G3 PASS / all 3 stay bound”가 현재 통과로 읽히는 것을 바로잡아야 한다.

## 6. 엔지니어링 및 문서 운영

강점은 체크포인트다. 모델 개선보다 독립적인 가치가 있다: 계획과 입력 해시, 분자 identity/stereo 검사, 수용체·binary 일치, 배치별 내구성 있는 보존, 실패 기록, 재개, route audit, 미측정 상태 유지. 실제 두 캠페인 전체 검증을 통과했다.

남은 문제:

1. **문서 상태 충돌.** README는 7월 lead/G3 상태, ROADMAP 일부는 cycle-3 진행 상태, MEGAPLAN은 만료된 OAuth와 93개 미커밋 상태를 현재처럼 표현한다. SESSION_STATE의 NOW는 완료인데 Current objective는 실행 중 GPU 완료를 요구했다. 이 세션에서 SESSION_STATE의 모순을 수정한다. 나머지 문서는 발견 사항으로 남긴다.
2. **용어 혼동.** README의 −0.01 selectivity 결과는 PROJECT_LOG의 FKBP12–FKBP5 결과를 FKBP12.6 문맥과 섞어 읽히게 한다. 다른 paralog의 음성 결과를 그대로 전이하면 안 된다. `not learnable`, `unmakeable`, `safe side`, `only open question` 등의 일반화도 교정 대상이다.
3. **실제 export 실패를 테스트가 충분히 대표하지 않음.** 51개 테스트는 통과하지만 `test_campaign_review.py`의 2개 테스트는 Pareto 계산만 다룬다. minimal queue → uncertainty → route evidence → export → review 흐름의 fixture가 필요하다. 이번 실제 재검토는 복구된 snapshot의 통합 검증이다.
4. **입력 해석.** `summarize_design_evidence.py:32`는 미인식 bool 값을 오류로 거절하지 않고 False로 바꾼다. 엄격한 schema validation으로 보완할 여지가 있다. 이번 데이터가 잘못 파싱됐다는 증거는 발견하지 않았다.
5. **재현성 이식.** Conda/pyproject 의존성은 완전히 잠기지 않았고 원자료 및 모델은 gitignored이다. 일부 manifest는 절대 경로를 보유한다. clean clone만으로 이 시점의 결과를 정확히 복원할 수 있는지 별도 검증은 하지 않았다. 공개 없이 접근 통제된 artifact bundle/manifest를 준비할 수 있다.
6. **오래된 저장소 지침.** AGENTS.md는 자동 테스트가 없다고 하지만 실제 unittest 51개가 존재한다.

## 7. 다음 실행 우선순위

### P0 — 신규 설계 전에 처리

1. 현재 AUC gate는 보존하고, descriptor baseline 0.82875 및 benchmark 제한을 README/ROADMAP/논문에 일관되게 표시한다.
2. 별도 benchmark-v2 설계안을 동결한다: 물성 균형, source/scaffold 분리, 실측 label 범위, 단순 baseline, within-series potency 평가를 구분한다. 우선 CPU로 현재 benchmark를 진단한다.
3. candidate registry에서 isomeric identity를 기준으로 36 records/33 structures와 3개 재측정을 구분한다.
4. 합성 불가능성 주장과 MD/선택성 과장 표현을 정리한다.

### P1 — 재개 가능성을 높이는 국소 검증

- L1–L3 paralog SDF 수소/stereo 복원·검증 및 symmetry-aware RMSD 재계산.
- minimal queue 전체 export/review 회귀 테스트와 실행 전 필수 입력 검사.
- D90b 및 대표적인 routable 구조의 구체적 경로 난점 검토안을 작성한다. 외부 연락은 별도 승인 범위다.

### P2 — 증거가 갖춰진 후 분기

- 새 평가에서 합리적인 후보가 나오면 기존 stage gate에 따라 matched replicated MD와 기능 실험 handoff를 준비한다.
- 그렇지 않으면 LIMITED 방법론 결과로 정리한다. 기여는 generator 성능 우월성보다 benchmark 편향, proxy 불일치, route-search trade-off, 재개 가능한 evidence pipeline에 있다. 논문 채택이나 특허 가능성을 판단한 것은 아니다.
- 현재 데이터만으로 cap 변형 cycle-5를 바로 반복하는 것은 권하지 않는다. threshold 7.0을 사후 완화하지 않는다.

## 8. 실행 및 산출물 기록

검증 명령:

```bash
/usr/local/Caskroom/miniforge/base/envs/lumen/bin/python -m unittest discover -s tests -v
# Ran 51 tests in 1.116s; OK
/usr/local/Caskroom/miniforge/base/envs/lumen/bin/python results/analysis/2026-09-15-deep-audit/audit.py
# 실제 실행은 stdout/stderr를 아래 파일로 분리 저장; 기존 review 출력 폴더가 있으면 재실행 거절
colab sessions
# [colab] No active sessions found on server.
```

분자량 baseline 재현(동결 plan 사용; 새 데이터 다운로드 없음):

```python
import json
from pathlib import Path
from rdkit import Chem
from rdkit.Chem import Descriptors
from sklearn.metrics import roc_auc_score
plan = json.loads(Path('results/design/2026-09-12-cycle4/checkpointed_gpu_v1/plan.json').read_text())
pairs = [pair for batch in plan['batches'] if batch['stage'] == 'controls' for pair in batch['data']]
print(roc_auc_score([label for _, label in pairs],
                    [Descriptors.MolWt(Chem.MolFromSmiles(s)) for s, _ in pairs]))
# 0.82875
```

로컬 감사 artifact root: `results/analysis/2026-09-15-deep-audit/`

- `audit.py`, `audit.stdout.log`, `audit.stderr.log`, `audit.json`
- `cycle3_review/{candidate_review.csv,review.json,provenance.json}`
- `cycle4_review/{candidate_review.csv,review.json,provenance.json}`
- `control_scores.csv`, `overlap.csv`, `data_audit.json`
- `paralog_atom_mapping.csv`, `lead_pose_identity.json`

stderr의 2D tag/비영 Z 좌표 경고는 보존했다. SDF stereo/수소 문제의 원인 수정 및 대칭 보정 RMSD는 이번 분석에서 미실행이다. GPU 작업은 없으며 active session도 없다. canonical gate 및 score는 변경하지 않았다. 새 파생 통계만 PROJECT_LOG에 덧붙인다. 감사 스크립트와 원본 대용량 파일은 gitignored이므로 이 문서의 재현 코드와 기록만으로 모든 원자료가 배포되는 것은 아니다.

작업 말미에 별도 생성된 untracked `src/generation/design_ketoamide_cycle5.py`를 발견했다. 본 감사에서 생성·수정·검토하지 않았으며 분석 대상 snapshot에 포함하지 않는다. `git diff --check`는 통과했다.
