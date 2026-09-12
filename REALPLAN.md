# LUMEN 실제 검증 및 연구 연결 로드맵

> **`docs/ROADMAP.md`(단일 master 로드맵 v3)의 Layer 3: 실세계 검증·아웃리치 계획.**
> master가 전체 층 구조와 진입 조건을 정의하고, 이 문서는 그 Layer 3의 상세
> (Route A–P, Track 1–5, Step 1–9)를 담는다. Layer 1(계산 검증)이 "합성할 가치 있는
> 후보"를 확정한 뒤에 본격 착수한다.

> 작성 기준: 2026-09-09  
> 연구자: 개인 연구자  
> 현재 단계: 계산 기반 후보 분자 도출 완료 / 실제 합성·실험 미진행

---

# 1. 현재 LUMEN의 위치

LUMEN은 현재 신약을 개발한 상태가 아니다.

현재까지 진행한 것은 다음과 같다.

1. PAH(폐동맥고혈압) 관련 치료기전 조사
2. FK506–FKBP12–BMP signaling 선행연구 조사
3. 새로운 후보 분자 생성
4. 머신러닝 기반 후보 평가
5. Docking / GNINA
6. Molecular Dynamics
7. 합성 가능성 및 역합성 평가
8. 최종 후보 구조 선정

현재 결과를 정확하게 표현하면 다음과 같다.

> **"계산화학 및 AI를 이용해 실제 실험 후보가 될 가능성이 있는
> 분자 구조를 선정했다."**

아직 실제로 확인되지 않은 것은 다음과 같다.

- 실제 합성 가능 여부
- 화학적 안정성
- FKBP12 실제 결합 여부
- BMP signaling 활성화 여부
- calcineurin 관련 작용 여부
- 면역억제 여부
- 세포독성
- PAH 관련 세포에서의 효과
- 동물에서의 효과

따라서 앞으로의 목표는
"더 좋은 docking score"가 아니라
**실제 실험 데이터 확보**로 이동한다.

---

# 2. 최종 연구 질문

LUMEN의 핵심 가설은 다음과 같다.

> FKBP12/BMP 관련 원하는 작용을 유지하면서
> calcineurin 관련 면역억제 작용은 감소시킨
> 새로운 저분자 물질을 만들 수 있는가?

이를 실제로 확인하려면

후보 분자

↓

실제 합성

↓

구조 확인

↓

FKBP12 관련 작용 확인

↓

BMP signaling 확인

↓

calcineurin/NFAT 관련 작용 확인

↓

독성 확인

↓

PAH 관련 모델 검증

순서로 증거를 쌓아야 한다.

---

# 3. 현재 가장 중요한 목표

지금 당장 목표는

"폐동맥고혈압 신약을 만든다."

가 아니다.

첫 번째 목표는

> **"현재 후보 중 실제 합성해서 실험할 가치가 있는 분자가 존재하는가?"**

를 전문가에게 판단받는 것이다.

따라서 앞으로 진행해야 할 일은 크게 5개다.

1. 후보의 계산 결과 검증
2. 신규성 및 선행기술 조사
3. 외부 전문가 검토
4. 실제 합성
5. 실제 생물학적 검증

---

# 4. 외부에 공개하기 전에 해야 할 일

후보 분자 전체 구조를 바로 인터넷에 공개하지 않는다.

특히 다음은 주의한다.

- GitHub
- SNS
- 블로그
- 공개 발표자료
- 온라인 커뮤니티
- 공개 논문/프리프린트

후보가 신규 화합물이라면
향후 특허 가능성과 관련될 수 있기 때문이다.

따라서 자료를 두 종류로 분리한다.

## Public / Non-confidential 자료

외부에 비교적 자유롭게 보여줄 수 있는 자료.

포함:

- 연구 배경
- 연구 목적
- 표적
- 전체 파이프라인
- 계산 방법
- 후보 개수
- 익명화된 결과
- 현재 한계

정확한 구조는 제외할 수 있다.

---

## Confidential Technical 자료

관심을 보이는 연구자/기관과 공유.

포함:

- 정확한 2D 구조
- SMILES
- InChI
- docking pose
- MD 결과
- 합성 경로
- 세부 계산 결과
- raw data

---

# 5. Route A — 의약화학 교수 / 연구자

가장 먼저 접촉해야 할 전문가다.

필요한 사람은 단순히 AI 전문가가 아니라

**Medicinal Chemistry / Drug Discovery / Small Molecule Design**

연구자다.

이 사람에게 묻고 싶은 것은 다음이다.

### 질문 1

이 분자 구조가 화학적으로 타당한가?

### 질문 2

실제로 합성 가능한가?

### 질문 3

의약화학적으로 문제가 되는 부분이 있는가?

### 질문 4

기존 FK506 derivative와 비교했을 때 연구 가치가 있는가?

### 질문 5

실제로 합성해서 assay를 해볼 가치가 있는가?

처음부터

"제 분자를 합성해주세요."

라고 요청하지 않는다.

먼저

> **"제가 계산적으로 얻은 후보인데,
> 실제 합성 및 실험 단계로 넘어갈 가치가 있는지
> 전문가 의견을 받고 싶습니다."**

라고 접근한다.

---

# 6. Route B — 관련 논문의 저자에게 직접 연락

일반적인 교수보다 오히려 더 정확한 방법일 수 있다.

LUMEN과 직접 관련된 논문을 찾는다.

예:

- FK506
- FKBP12
- BMP receptor
- BMPR2
- PAH
- non-immunosuppressive FK506 analog
- FKVP
- oxtFK

그리고 해당 논문의

- Corresponding Author
- First Author
- Senior Author

에게 직접 연락한다.

이 사람들은 LUMEN의 연구 질문을 이미 연구한 사람들이므로

> "이 가설이 생물학적으로 말이 되는가?"

를 가장 정확하게 평가할 가능성이 높다.

---

# 7. Route C — 대학원생 / 박사후연구원

교수만 대상으로 하지 않는다.

실제 연구실에서

- organic synthesis
- docking
- MD
- protein assay
- cell assay

를 수행하는 사람은 대학원생이나
박사후연구원인 경우가 많다.

연구실 홈페이지와 논문의 저자를 조사해서
LUMEN과 가장 가까운 연구를 실제 수행한 사람에게 연락한다.

---

# 8. Route D — 계산신약개발 전문가

LUMEN의 계산 파이프라인 자체를 검증받는다.

전문 분야:

- Computational Chemistry
- Molecular Modeling
- Molecular Dynamics
- AI Drug Discovery
- Cheminformatics

검토받을 내용:

- docking protocol
- receptor preparation
- docking box
- scoring
- GNINA 사용 방법
- MD 설정
- force field
- protonation
- ligand parameterization
- ML leakage
- train/test split
- dataset bias
- positive/negative control

목적은

> "계산 결과가 좋아 보인다."

가 아니라

> **"이 계산 결과를 실제 합성 후보 선정 근거로 사용해도 되는가?"**

를 검증하는 것이다.

---

# 9. Route E — PAH / BMP 생물학 연구자

다음으로 필요한 전문가는 생물학자다.

분야:

- Pulmonary Hypertension
- BMPR2
- BMP signaling
- FKBP12
- vascular biology
- pulmonary vascular biology

이들에게 물어볼 것은

> "어떤 실험을 해야 LUMEN의 가설을 검증할 수 있는가?"

이다.

예를 들어 단순 FKBP12 binding만으로는
PAH 치료 가능성을 입증할 수 없다.

따라서 어떤

- signaling assay
- cell model
- biomarker
- positive control
- negative control

이 필요한지 결정해야 한다.

---

# 10. Route F — 대학 연구실 공동연구

전문가 검토 결과

> "이 후보는 흥미롭다."

라는 판단을 받으면
그 다음부터 공동연구를 제안할 수 있다.

예:

LUMEN 측

- 후보 설계
- AI
- docking
- MD
- computational analysis

연구실 측

- 합성
- 화합물 분석
- binding assay
- cell assay

형태로 역할을 나눌 수 있다.

이 경우 실제 연구 결과가 나온다면
향후 논문 공동저자 문제도 논의할 수 있다.

---

# 11. Route G — KBIOHealth

오송첨단의료산업진흥재단의
신약개발지원센터를 활용할 가능성을 조사한다.

관련 기능:

- 후보물질 발굴
- 후보 최적화
- 모델링
- AI 기반 신약개발
- 약효평가
- 독성평가
- PK/PD
- 비임상 지원

현재 해야 할 것은
바로 실험 신청이 아니다.

먼저 기술상담을 요청한다.

문의:

> "개인 연구로 계산 기반 저분자 후보물질을 확보한 상태입니다.
> 현재 실제 합성 및 biological validation을 진행하려고 합니다.
> 개인 연구자의 경우 어떤 형태로 기술상담 또는
> 신약개발지원센터 서비스와 연결될 수 있는지 문의드립니다."

개인 자격으로 어렵다면

- 대학 연구자와 공동연구
- 사업자
- 연구기관
- 다른 지원 프로그램

등 어떤 형태가 필요한지 확인한다.

---

# 12. Route H — 다른 공공 신약개발 기관

KBIOHealth 하나만 보지 않는다.

추가로 조사할 대상:

- 신약개발지원센터
- 바이오 관련 정부출연연구기관
- 의약화학 연구센터
- 구조생물학 연구센터
- 대학 신약개발센터
- 병원 연구센터

목표는

> "개인 연구자가 가진 초기 저분자 후보를
> 실제 검증 단계로 연결할 수 있는 기관"

을 찾는 것이다.

---

# 13. Route I — Custom Synthesis

연구실 없이도 실제 분자를 확보할 수 있는 방법이다.

Custom Synthesis 업체에
신규 화합물 제작을 의뢰한다.

흐름:

L1 구조

↓

합성 가능성 검토

↓

Retrosynthesis 검토

↓

견적

↓

합성

↓

Purification

↓

HPLC

↓

LC-MS

↓

NMR

↓

실제 L1 sample 확보

처음부터 주문하지 않는다.

우선 2~5개 업체에

### Feasibility Request

를 보낸다.

확인:

- 합성 가능한가?
- 몇 단계인가?
- 예상 기간
- 예상 수율
- 최소 주문량
- 가능한 순도
- 1 mg / 5 mg / 10 mg 비용
- 분석자료 포함 여부

---

# 14. Custom Synthesis 사용 전 IP 확인

전체 구조를 업체에 보내기 전에 확인한다.

- NDA 가능한가?
- 구조정보를 외부에 공개하는가?
- 데이터 보관 정책
- Intellectual Property ownership
- 합성 결과의 소유권
- confidentiality policy

후보 구조가 정말 중요하다면
NDA 이후 구조를 전달하는 방법도 고려한다.

---

# 15. Route J — CRO

실제 분자를 확보했다면
연구실 없이 실험을 외주로 진행할 수도 있다.

CRO:

Contract Research Organization

즉 연구실 대신 실험을 수행해주는 회사다.

가능한 분야:

- biochemical assay
- binding assay
- cellular assay
- toxicity
- ADME
- pharmacology
- PK
- in vivo

---

# 16. 최초 실험 패널

구체적인 assay는 전문가와 결정한다.

개념적으로는 다음 순서다.

## Stage 1

Compound identity / purity

↓

## Stage 2

FKBP12 관련 작용

↓

## Stage 3

BMP signaling

예:

SMAD 관련 functional readout

↓

## Stage 4

원하지 않는 작용

calcineurin / NFAT 관련 평가

↓

## Stage 5

cytotoxicity

↓

## Stage 6

기본 ADME

↓

## Stage 7

PAH 관련 세포 모델

이 순서를 전부 처음부터 할 필요는 없다.

가장 저렴하고 중요한 실험부터 진행해서
중간에 후보가 실패하면 중단한다.

---

# 17. Route K — CRO + Custom Synthesis 완전 외주

돈이 충분하다면
대학 연구실 없이도 상당 부분 진행할 수 있다.

LUMEN

↓

Custom Synthesis 업체

↓

실제 L1 확보

↓

CRO

↓

Binding / Functional assay

↓

ADME / Toxicity

↓

결과 보고서

즉

**AI 설계 → 합성 → 실험**

전체를 외부 전문업체를 이용해 진행하는 것도
구조적으로는 가능하다.

다만 비용, 계약, IP, 미성년자 문제 때문에
보호자 또는 적절한 법적 계약 주체가 필요할 수 있다.

---

# 18. Route L — 특허 / IP

후보가 신규 화합물이라면
특허 가능성을 검토한다.

먼저 prior art search를 한다.

검색 대상:

- PubChem
- ChEMBL
- SciFinder
- Reaxys
- Google Patents
- Espacenet
- WIPO Patentscope
- KIPRIS
- 논문

확인할 것:

1. 동일 화합물이 존재하는가?
2. 매우 유사한 analog가 존재하는가?
3. 해당 scaffold가 특허로 보호되어 있는가?
4. FKBP12 용도가 이미 claim되어 있는가?
5. PAH/BMP 관련 용도가 이미 claim되어 있는가?

---

# 19. Route M — 변리사

후보가 정말 유망해 보인다면
변리사에게 상담한다.

질문:

- 신규 물질 특허 가능성
- composition-of-matter patent 가능성
- use patent 가능성
- 선행특허 충돌
- 공개 전에 해야 할 것

이 단계는 모든 후보에 할 필요는 없다.

전문가 검토에서

> "이건 실제로 합성해볼 가치가 있다."

정도가 나온 이후 고려한다.

---

# 20. Route N — 제약회사 / 바이오텍

현재 우선순위는 낮다.

하지만 실제 데이터가 생기면 중요해진다.

예:

L1

+

실제 합성

+

FKBP12 관련 데이터

+

BMP functional data

+

낮은 calcineurin activity

+

낮은 toxicity

정도가 나온다면

제약회사나 바이오텍의

- Open Innovation
- External Innovation
- Licensing
- 공동연구

등을 검토할 수 있다.

---

# 21. Route O — AI 신약개발 기업

일반 제약회사뿐만 아니라

- AI drug discovery 회사
- computational chemistry 회사
- medicinal chemistry CRO
- integrated drug discovery company

에도 접근할 수 있다.

특히 LUMEN의 계산 결과를
전문적으로 재검증하거나
후보 최적화를 진행할 파트너가 될 수 있다.

---

# 22. Route P — 국가신약개발사업

현재 직접 진입하기는 어렵다.

하지만

LUMEN

↓

대학/연구기관 공동연구

↓

실제 데이터

↓

후보물질 연구 프로젝트

가 되면

국가신약개발사업 등의
연구개발 지원체계를 장기적으로 검토할 수 있다.

---

# 23. 지금 동시에 진행할 5개 Track

## TRACK 1 — Scientific Validation

대상:

- 의약화학자
- 계산화학자
- FKBP12/BMP 연구자
- PAH 연구자

목적:

**현재 후보가 실험할 가치가 있는지 판단**

---

## TRACK 2 — Institutional

대상:

- KBIOHealth
- 신약개발지원센터
- 정부출연연
- 대학 신약개발센터
- 병원 연구센터

목적:

**실제 연구 인프라와 연결**

---

## TRACK 3 — Commercial

대상:

- Custom Synthesis
- Medicinal Chemistry CRO
- Biological CRO

목적:

**돈을 지불하면 어디까지 가능한지 확인**

처음에는 주문하지 않고

**가능 여부 + 견적**

만 조사한다.

---

## TRACK 4 — IP

- 구조 신규성
- 특허
- 선행기술
- NDA
- 공개 관리

목적:

**좋은 후보를 실수로 먼저 공개하지 않기**

---

## TRACK 5 — Partnership

- 대학 연구실
- 바이오텍
- AI 신약기업
- 제약회사

목적:

장기적으로

**공동연구 / 논문 / 특허 / 개발**

까지 연결.

---

# 24. 가장 먼저 해야 할 일

순서는 다음과 같다.

## STEP 1 — Candidate Freeze

현재 L1/L2/L3/R2 등의 구조를 고정한다.

각 후보에 version을 부여한다.

예:

L1-v1.0

L2-v1.0

---

## STEP 2 — 계산 결과 Audit

전체 계산을 다시 확인한다.

- 데이터 오류
- protein preparation
- protonation
- docking configuration
- scoring
- MD
- ML leakage
- duplicate molecule
- retrosynthesis

---

## STEP 3 — Reference Benchmark

FK506 및 관련 선행물질을
동일한 파이프라인에서 평가한다.

---

## STEP 4 — Prior Art

후보 구조의 신규성을 조사한다.

---

## STEP 5 — Medicinal Chemistry Review

의약화학자에게 보여준다.

가장 중요한 질문:

> **"이 중 실제로 합성해서 실험할 가치가 있는 후보가 있습니까?"**

---

## STEP 6 — Biological Review

FKBP12/BMP/PAH 연구자에게 보여준다.

질문:

> **"어떤 최소 실험으로 이 가설을 검증해야 합니까?"**

---

## STEP 7 — Institutional Contact

KBIOHealth 및 관련 연구기관에 문의한다.

---

## STEP 8 — Commercial Feasibility

Custom Synthesis 업체에

- 합성 가능성
- 비용
- 기간

을 문의한다.

CRO에는

- 가능한 assay
- 필요한 sample 양
- 비용
- 기간

을 문의한다.

---

## STEP 9 — Go / No-Go

모든 정보를 모아서 결정한다.

### GO

실제 합성 진행

### MODIFY

분자 구조 개선 후 다시 평가

### NO-GO

현재 후보 폐기

---

# 25. GO가 나오면

후보 하나를 선택한다.

예:

L1

↓

합성

↓

NMR / LC-MS / HPLC

↓

실제 sample 확보

↓

첫 biological assay

↓

결과 분석

여기까지가 LUMEN의 첫 번째 중요한 실험 milestone이다.

---

# 26. 첫 번째 실험이 성공하면

그때부터 프로젝트의 단계가 달라진다.

현재:

> Computational Candidate

실험 성공 후:

> **Experimentally Validated Hit**

에 가까운 단계로 이동한다.

그 이후:

Hit

↓

Hit Confirmation

↓

Hit-to-Lead

↓

Lead Optimization

↓

ADME / PK

↓

PAH model

↓

Preclinical Research

순서로 발전시킬 수 있다.

---

# 27. 앞으로 필요한 문서

## 01. LUMEN Overview — Public

외부 첫 접촉용.

약 2페이지.

---

## 02. LUMEN Technical Appendix — Confidential

정확한 구조 및 계산결과.

---

## 03. Candidate Comparison

FK506 / 선행물질 / L1 / L2 / L3 비교.

---

## 04. Prior Art Report

논문·DB·특허 조사.

---

## 05. Expert Review Package

전문가에게 전달할 자료.

---

## 06. Synthesis RFQ Package

합성업체 견적 요청용.

---

## 07. CRO RFQ Package

실험업체 견적 요청용.

---

## 08. Contact Database

| 대상 | 종류 | 전문분야 | 우선순위 | 연락 | 결과 |
|---|---|---|---|---|---|
| 연구자 A | 교수 | 의약화학 | S | | |
| 연구자 B | 연구원 | BMP | S | | |
| 기관 A | 공공기관 | 신약개발 | A | | |
| 업체 A | 합성 | Custom synthesis | A | | |
| 업체 B | CRO | Assay | A | | |

---

# 28. 전체 LUMEN 실행 구조

                        LUMEN
                          │
                  Computational Candidate
                          │
             ┌────────────┼────────────┐
             │            │            │
        전문가 검증     신규성/IP     기관 문의
             │            │            │
             └────────────┼────────────┘
                          │
                  Medicinal Chemistry
                          │
                    GO / NO-GO
                          │
                         GO
                          │
                 Custom Synthesis
                          │
                    실제 화합물
                          │
                         CRO
                          │
            ┌─────────────┼─────────────┐
            │             │             │
         Binding       Function       Toxicity
            │             │             │
            └─────────────┼─────────────┘
                          │
                   실험 결과 분석
                          │
                       성공?
                      /     \
                    NO       YES
                    │         │
                  재설계   대학/기관 공동연구
                              │
                         Hit-to-Lead
                              │
                       특허 / 논문 / 연구비
                              │
                         추가 신약개발