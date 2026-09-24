> ⚠️ **[2026-09-24 검토 경고] 이 메모는 D06와 다른 골격을 대상으로 함.** 검토보고서(§3)에 따르면
> 본 메모는 N-설포닐-3-아릴메톡시피페리딘 계열을 조사한 것으로, D06(N-글리옥실릴 피페콜아마이드)에
> 결론을 그대로 이전할 수 없다. D06 선행기술은 `검토보고서.md` §3(PMID 12139466, US6376517B1 등)을 볼 것.

# 예비 선행기술 조사 메모 (Preliminary prior-art scan)

작성 2026-08-01. **성격: 웹 검색 기반 예비 조사 — 전문 FTO 조사도 법률 의견도 아님.**
실제 판단에는 변리사의 특허DB 부분구조 검색(SciFinder/Reaxys + KIPO/USPTO/EPO)이
반드시 필요합니다. 이 메모는 그 전문 조사의 **출발점**으로, 상담 효율을 높이기 위한 것.

---

## 조사 대상
1. 우리 골격 = **N-(아릴설포닐)-3-(아릴메톡시)피페리딘** (물질 신규성)
2. 용도 = **FKBP12 리간드로 비면역억제성 BMP 활성화 → PAH 치료** (용도 신규성)

## 발견 1 — 골격: 가장 가까운 특허는 우리와 "연결부"가 다름 (유리한 신호)
- 제목이 가장 유사한 **US 8,188,280 "3-substituted sulfonyl piperidine derivative"**를
  직접 확인한 결과: N-설포닐은 맞으나 **3-위치가 아마이드(3-arylcarboxamido)** 이고,
  표적은 **long-chain fatty acyl elongase(LCE)** — 당뇨/비만용. 즉 **우리의 3-에테르
  (3-arylmethoxy)와 연결부가 다르고 표적도 무관** → 이 문헌은 우리 골격을 직접 신규성
  부정(anticipate)하지 않음.
- **그러나 정직한 경고:** N-설포닐-3-치환-피페리딘은 여러 표적(5-HT6, LCE 등)에서
  **광범위하게 특허된 일반 골격**으로 확인됨("established class"). → **진보성(obviousness)
  리스크**가 핵심: 심사관이 "에테르 vs 아마이드"를 자명한 변형으로 볼 수 있고, 전문 조사는
  가까운 이웃(near-neighbor)을 다수 찾을 것. 물질특허는 **넓은 골격보다 특정 치환 조합
  (R2의 3,4-diF-벤질옥시 + 3,5-diCl-페닐설포닐)** 쪽이 현실적.

## 발견 2 — 용도: FKBP12→PAH 비면역억제 개념은 이미 선행기술 (제약)
- **US 특허 "Use of FK506 for the treatment of pulmonary arterial hypertension"** 존재.
- 발표 문헌: 저용량(비면역억제) 타크로리무스가 BMPR2 결핍 PAH를 구제(Spiekerkoetter 등).
- → **"FKBP12 리간드로 비면역억제성 BMP 활성화하여 PAH 치료"라는 개념 자체는 신규가 아님.**
  우리 용도특허는 **개념이 아니라 "이 신규 화합물"이 그 일을 한다**는 데 근거를 두어야 함
  (기존 FK506 용도특허를 회피·차별화하는 방식으로 청구 설계 필요).

## 발견 3 — 변리사 조사 출발점
- 리뷰 논문 **"FK506-binding protein 12 ligands: A patent review"** 존재 → FKBP12 리간드
  특허 지형을 정리한 자료. 전문 FTO의 시작점으로 변리사에게 전달 권장.
- 참고: 알려진 FKBP12 합성 리간드(SLF 등)는 **피페콜산/피라노스 계열**로 우리 골격과
  구조가 다름 → FKBP12 *용도* 맥락에서 우리 에테르-피페리딘-설폰아미드는 비정형(신규)임.
  (우리 자체 조사: ChEMBL FKBP12 리간드 725개 중 골격 포함 0개와 일관.)

## 전략적 함의 (예비)
1. **물질특허:** 넓은 골격 청구는 진보성에서 위험 → **특정 화합물/좁은 하위 계열**(에테르
   모티프 + 특정 치환)로 좁혀 청구하는 게 현실적. 정확한 구조가 어느 특허에도 없어야 성립
   → 전문 부분구조 검색으로 확인 필요.
2. **용도특허:** FK506-PAH 선행기술이 있으므로 **"신규 화합물 X를 PAH에 사용"** 형태로,
   기존 용도를 회피하도록 좁혀 설계.
3. **진보성 확보의 열쇠 = 실험 데이터.** 예상 못 한 효과(예: 특정 비면역억제 선택성,
   FKBP12/12.6 구별)를 실측으로 보이면 자명성 반박에 결정적.

## 변리사에게 반드시 넘길 것 (이 조사로 못 하는 것)
- [ ] 전문 **부분구조 FTO 검색**(Reaxys/SciFinder + KIPO/USPTO/EPO): 우리 정확한 구조
      또는 근접 구조가 *어떤* 특허에든 있는가.
- [ ] 위 발견 1·2를 근거로 한 **물질 vs 용도 청구 전략** 확정.
- [ ] 진보성 의견 및 청구범위 설정.

## 출처
- Use of FK506 for the treatment of pulmonary arterial hypertension (US, image-ppubs.uspto.gov/…/12521379)
- US 8,188,280 B2 "3-substituted sulfonyl piperidine derivative" (patents.google.com/patent/US8188280B2)
- "FK506-binding protein 12 ligands: A patent review" (ResearchGate 255984186)
- Drug repositioning in PAH; low-dose tacrolimus (Spiekerkoetter) — PMC6852366 등
