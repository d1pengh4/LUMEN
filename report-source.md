# LUMEN FKBP12 후보 고도화를 위한 심층 리서치

**대상:** LUMEN 연구·설계 의사결정자  
**기준일:** 2026-09-03  
**범위:** PAH용 비면역억제 FKBP12 ligand의 표적 타당성, benchmark ligand, 선택성·안전성, 계산 및 실험 전략

## 요약 결론

LUMEN의 기본 가설—FKBP12의 type-I BMP receptor 억제를 ligand로 해제해 PAH의 BMP 신호를 높인다—은 전임상 및 초기 임상 근거가 있다. 그러나 현재 후보를 더 완성하려면 단순 FKBP12 결합력이 아니라 다음 네 축을 동시에 최적화해야 한다.

1. FKBP12 직접 결합과 ALK1/2/3에서의 FKBP 이탈
2. calcineurin을 모집하지 않는 binary-complex 표면
3. FKBP12.6/RyR2 및 광범위 FKBP family에 대한 기능적 안전성
4. BMP-SMAD1/5 효능과 ALK2-hepcidin·TGF-β 계열 부작용 사이의 치료창

가장 중요한 연구 수정은 GPI-1046를 주된 고친화도 anchor로 취급하지 않는 것이다. 최근 동일 TR-FRET assay 비교에서 GPI-1046는 10 µM에서도 부분 억제만 보인 반면 Q-2361(L-685,818)은 약 2 nM 결합을 재현했다. 차기 결합 benchmark에는 Q-2361을 포함해야 한다. 다만 PDB 2FKE는 논문·entry 제목상 L-685,818 구조이면서 좌표 파일의 ligand component와 분자식은 1FKF와 동일한 `FK5`로 등록되어 있다. 따라서 2FKE 좌표를 독립적인 Q-2361 화학구조로 즉시 사용하지 말고 C18-OH/C21-ethyl 구조를 재구축해 검증해야 한다.

## 1. 표적과 임상 타당성

2013년 연구에서 저용량 FK506는 FKBP12를 ALK1, ALK2, ALK3에서 이탈시키고 SMAD1/5, MAPK와 ID1을 활성화했으며, 환자 유래 폐동맥 내피세포와 BMPR2 결손 동물 모델에서 BMP 신호를 회복했다. 이는 LUMEN의 방향성을 직접 지지한다. ([Spiekerkoetter et al., JCI, 2013](https://pubmed.ncbi.nlm.nih.gov/23867624/))

하지만 23명 규모의 16주 phase IIa 시험은 주로 안전성·내약성을 평가했고, tacrolimus가 대체로 내약 가능하다는 결과는 얻었지만 임상 효능을 확정하지 못했다. 따라서 인간에서의 target engagement 가능성은 있으나 PAH 효능은 여전히 미검증이다. ([TransformPAH phase IIa](https://pubmed.ncbi.nlm.nih.gov/28893866/), [ClinicalTrials.gov NCT01647945](https://clinicaltrials.gov/study/NCT01647945))

또한 FKBP12 ligand의 효과는 BMPR2 직접 결합이 아니라 type-I receptor의 GS-domain 조절에서 발생한다. ALK2 구조에서는 FKBP12가 receptor의 억제 상태를 안정화하며, FOP 변이는 이 상호작용을 약화시켜 ligand-independent signaling을 만든다. ([ALK2–FKBP12 구조 연구](https://pmc.ncbi.nlm.nih.gov/articles/PMC3481300/))

## 2. 기존 비면역억제 ligand에서 배울 점

GPI-1046는 FKBP12의 PPIase pocket에 결합하되 FK506의 calcineurin-facing effector domain을 제거한다는 원리로 설계되었고, T-cell proliferation과 정제 calcineurin assay에서 비면역억제성을 보였다. ([GPI-1046 원 연구](https://pmc.ncbi.nlm.nih.gov/articles/PMC20035/)) 그러나 문헌상 결합력은 assay에 따라 크게 달라 신뢰 가능한 affinity anchor로 쓰기 어렵다.

2023년 직접 비교에서는 다음 결과가 보고됐다.

| ligand | 동일 TR-FRET에서 관찰된 결과 | 해석 |
|---|---:|---|
| Tacrolimus | Kd 약 1.7 nM | 고친화도·면역억제 기준 |
| Rapamycin | Kd 약 1.0 nM | 고친화도·mTOR glue 기준 |
| Q-2361 / L-685,818 | Kd 약 2.0 nM | 가장 강하게 재현된 비면역억제 기준 |
| V10-367 | Kd 약 432 nM | 과거 PPIase 값보다 약함 |
| VX-710 | Kd 약 180 nM | 중간 수준 |
| GPI-1046 | 10 µM에서 부분 경쟁 | 강한 결합을 재현하지 못함 |

출처: [Q-2361 TR-FRET 및 T-cell 연구](https://pmc.ncbi.nlm.nih.gov/articles/PMC10496666/).

Q-2361와 FK506의 FKBP12-bound 구조는 거의 같지만, solvent-exposed 부위의 작은 변화가 calcineurin 결합을 차단한다. 즉 “40s loop까지의 거리”보다 **FKBP12–ligand binary complex 전체의 calcineurin-facing 표면 상보성**이 더 직접적인 설계 변수다. 원 문헌은 L-685,818이 C18 hydroxyl과 C21 allyl→ethyl 변화를 가진다고 설명하지만, RCSB 2FKE ligand annotation은 이를 구분하지 못하므로 좌표 기반 계산 전에 화학 identity audit가 필요하다. ([PDB 2FKE 및 원 구조 연구](https://www.rcsb.org/structure/2FKE), [L-685,818 치환 근거](https://pmc.ncbi.nlm.nih.gov/articles/PMC149324/))

## 3. 선택성과 심장 안전성의 재해석

FKBP12.6는 FKBP12와 83.3% 동일하며 ALK2와 직접 1:1 complex를 만들고 거의 같은 방식으로 type-I receptor에 결합한다. FKBP12.6도 BMP/TGF-β receptor brake일 수 있으므로, FKBP12.6 결합을 완전히 제거하면 안전성은 좋아질 수 있지만 BMP 활성 효능이 일부 감소할 가능성도 있다. 이는 현재 자료로 해결되지 않은 기능적 trade-off다. ([ALK2–FKBP12.6 구조 연구](https://pmc.ncbi.nlm.nih.gov/articles/PMC7911104/))

한편 심장 RyR2는 FKBP12.6에 약 1 nM, FKBP12에는 약 200 nM 친화도를 보였고 FKBP12.6가 Ca-spark를 억제했다. 따라서 FKBP12.6 결합 및 RyR2 기능 검사는 합리적인 심장 안전성 gate다. 다만 FKBP12.6 제거와 부정맥의 인과관계는 문헌에서 완전히 합의되지 않았다. ([심근세포 결합·Ca-spark 연구](https://pmc.ncbi.nlm.nih.gov/articles/PMC2895429/), [FKBP12.6-null 반대 근거](https://pubmed.ncbi.nlm.nih.gov/17921453/))

FKBP12.6의 Phe59는 여러 rotamer를 취하고 pocket을 부분적으로 가릴 수 있으며 Gly89–Val90 peptide도 conformational heterogeneity를 보인다. 고정 구조에서 Trp59/Phe59 거리만 재는 방식은 선택성을 과대평가할 수 있다. ([apo FKBP12.6 구조 연구](https://pmc.ncbi.nlm.nih.gov/articles/PMC3949516/))

## 4. on-mechanism 위험

FKBP12 sequestration은 ALK2를 통해 BMP-SMAD와 hepcidin을 증가시킨다. GPI-1046도 BRE-Luc, HAMP-Luc, endogenous hepcidin과 Id1을 증가시켰다. 따라서 전신 노출 시 iron homeostasis 변화는 실제 mechanism-based 위험이다. ([ALK2–hepcidin 연구](https://pmc.ncbi.nlm.nih.gov/articles/PMC5755682/))

또한 FKBP12 이탈 상황에서 wild-type ALK2가 Activin A에 반응할 수 있다는 보고가 있다. 후보 평가에는 SMAD1/5만 아니라 Activin A 조건, SMAD2/3, hepcidin을 포함해야 한다. ([Activin A–ALK2 연구](https://pmc.ncbi.nlm.nih.gov/articles/PMC7555472/))

폐 흡입 전달은 국소 농도를 높이고 전신 투여량을 낮출 잠재력이 있으므로, 이 기전의 systemic liability를 완화하는 제품 전략으로 타당하다. 다만 PAH의 병리적 폐에서 deposition과 endothelial exposure를 별도로 최적화해야 한다. ([PAH 흡입 전달 연구 검토](https://pmc.ncbi.nlm.nih.gov/articles/PMC9182169/))

## 5. 계산 전략에 대한 결론

### 구조 기준

- 1FKF/FK506만 사용하지 말고 2FKE/Q-2361, 1F40/GPI-1046, apo FKBP12 및 복수 FKBP12.6 conformer를 포함한다.
- calcineurin 회피는 ligand 원자와 calcineurin 간 최소거리 대신 ternary-complex docking 또는 protein–protein interface score로 평가한다.
- ligand의 protonation, tautomer, stereoisomer와 conserved/buried water를 명시한다. 결합수의 처리는 docking과 free-energy 결과를 뒤집을 수 있다. ([AMBER BFE 모범 사례](https://pmc.ncbi.nlm.nih.gov/articles/PMC7686026/))

### MD와 자유에너지

- 1 ns 단일 trajectory의 ligand RMSD는 탈락용 smoke test로만 사용한다.
- 상위 후보는 FKBP12 및 FKBP12.6에서 각각 독립 3회, 최소 20–50 ns로 선별하고 최종 후보는 3×100 ns 이상으로 평가한다.
- 동일 scaffold analogue에는 RBFE를 사용하고, scaffold가 다른 L1/L2/aryl_CC 비교는 ABFE 또는 실험값을 anchor로 한 별도 network가 필요하다.
- free-energy 결과는 일반적으로 유리한 조건에서도 1–2 kcal/mol 오차가 가능하므로 cycle closure, overlap, replica 분산, atom mapping을 함께 보고한다. ([Alchemical FE 모범 사례](https://pmc.ncbi.nlm.nih.gov/articles/PMC8388617/), [binding benchmark 지침](https://pmc.ncbi.nlm.nih.gov/articles/PMC9662604/))
- OpenFE는 congeneric series의 RBFE 실행과 Cinnabar network 분석에 적합하다. ([OpenFE 공식 튜토리얼](https://docs.openfree.energy/en/latest/tutorials/index.html))

## 6. 권장 후보 설계 방향

1. **Q-2361 pharmacophore를 학습 기준으로 추가:** pipecolate-like pocket anchor와 solvent-exposed non-calcineurin surface를 분리해 분석한다.
2. **aryl_CC focused library:** scaffold를 유지하면서 dichlorophenyl의 단계적 F/Cl/CN/heteroaryl 교환으로 logD와 metabolic liability를 낮춘다.
3. **selectivity를 연속값으로 취급:** FKBP12/FKBP12.6 완전 선택보다 두 단백질의 결합·ALK displacement·RyR2 기능을 함께 측정해 실제 therapeutic window를 찾는다.
4. **합성 전 계산 gate:** ensemble pose 합의, 3-replicate MD, RBFE, solubility/logD, microsomal stability 및 hERG 예측을 통과한 3–5개만 합성한다.
5. **기능 assay를 affinity와 병렬화:** FKBP12 binding만 높은 후보보다 PAEC의 pSMAD1/5·ID1을 올리면서 NFAT, hepcidin, SMAD2/3, RyR2 Ca handling에 영향이 낮은 후보를 우선한다.

## 7. 가장 정보가치가 높은 실험 순서

1. Tacrolimus/Q-2361/GPI-1046/aryl_CC/R2-v2의 동일 조건 TR-FRET 또는 FP binding
2. FKBP12.6에 동일 binding assay
3. FKBP12–ALK2/ALK3 displacement assay
4. calcineurin phosphatase와 T-cell NFAT/IL-2 counter-screen
5. PAEC/PASMC pSMAD1/5, ID1 및 BMPR2-rescue
6. SMAD2/3, hepcidin, cardiomyocyte Ca-spark safety panel

이 순서는 계산 score와 실제 binding 사이의 calibration을 가장 먼저 만들고, 이후 생성 모델과 RBFE에 실험 anchor를 제공한다.

## 한계와 남은 쟁점

- PAH에서 tacrolimus의 임상 효능은 작은 phase IIa 시험으로 확정되지 않았다.
- Q-2361는 비면역억제 benchmark로 강하지만 크고 복잡한 FK506 analogue여서 LUMEN의 소형 scaffold에 그대로 이식할 수 없다.
- FKBP12.6 회피가 심장 안전성을 얼마나 개선하는지, BMP efficacy를 얼마나 희생하는지는 직접 데이터가 없다.
- 계산 자유에너지는 실험값 없이 절대적인 potency 증거가 될 수 없다.
- 공개 문헌 검색만으로 조성물 특허의 freedom-to-operate를 판단할 수 없다.

## 조사 기록과 종료 기준

검색은 표적/PAH 임상, 기존 비면역억제 ligand, FKBP12.6·RyR2, BMP receptor biology, MD·free-energy 모범 사례를 대상으로 수행했다. 각 핵심 결론에 원 연구 또는 공식 데이터베이스 근거를 확보했고, GPI-1046 affinity와 FKBP12.6 안전성처럼 충돌하는 내용은 불확실성으로 보존했다. 추가적인 일반 review 검색은 설계 결론을 바꿀 가능성이 낮아 이 단계에서 종료했다.
