from pathlib import Path
import sys,json,xml.etree.ElementTree as ET
sys.path.insert(0,str(Path('work/python-deps').resolve()))
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics import renderPDF
from svglib.svglib import svg2rlg
ROOT=Path('/Users/choieuro/Developer/LUMEN');d=ROOT/'docs/patent/도면_ACS1996_20260924'
pdfmetrics.registerFont(TTFont('Arial','/System/Library/Fonts/Supplemental/Arial.ttf'))
pdfmetrics.registerFont(TTFont('ArialBold','/System/Library/Fonts/Supplemental/Arial Bold.ttf'))
W,H=A4
c=canvas.Canvas(str(d/'LUMEN_특허도면_ACS.pdf'),pagesize=A4);c.setTitle('LUMEN D06 | ACS 1996 chemical drawings');c.setAuthor('LUMEN')
# Physical sizes remain fixed: a common 150% magnification of ACS structures.
layouts=[[(1,'formula_I',705,'I'),(2,'compound_01',395,'1')],[(3,'compound_01',700,'1'),(None,'compound_02',490,'2'),(None,'compound_03',280,'3')],[(3,'compound_04',665,'4'),(None,'compound_05',430,'5')]]
for page,items in enumerate(layouts,1):
 parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}pt" height="{H}pt" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="white"/>']
 def label(txt,x,y,bold=False,size=15):
  font='ArialBold' if bold else 'Arial';c.setFont(font,size);c.drawCentredString(x,y,txt)
  parts.append(f'<text x="{x}" y="{H-y}" text-anchor="middle" font-family="Arial,sans-serif" font-weight="{"bold" if bold else "normal"}" font-size="{size}">{txt}</text>')
 for fig,stem,top,number in items:
  if fig is not None:label('FIG. '+str(fig),W/2,top+45,size=16)
  g=svg2rlg(str(d/(stem+'.svg')));dw,dh=g.width*1.5,g.height*1.5;g.scale(1.5,1.5);g.width=dw;g.height=dh;x=(W-dw)/2;y=top-dh
  renderPDF.draw(g,c,x,y);label(number,W/2,y-25,bold=True)
  root=ET.parse(d/(stem+'.svg')).getroot();inner=''.join(ET.tostring(ch,encoding='unicode') for ch in root)
  parts.append(f'<g transform="translate({x} {H-top}) scale(1.5)">{inner}</g>')
 label(f'{page}/3',W/2,40,size=15);c.showPage();parts.append('</svg>');(d/f'sheet_{page:02d}.svg').write_text(''.join(parts))
c.save()
# Tightly bounded D06 proof; output SVG remains the authoritative vector source.
g=svg2rlg(str(d/'compound_01.svg'));cw,ch=g.width*1.5+24,g.height*1.5+24
t=canvas.Canvas('work/drawing_qa/ACS_D06_proof.pdf',pagesize=(cw,ch));g.scale(1.5,1.5);renderPDF.draw(g,t,12,12);t.save()
readme='''# LUMEN 도면 — ACS 1996 방식

2026-09-24 / 화학구조 도면 우선 작업

## 파일
- LUMEN_특허도면_ACS.pdf: 특허 검토용 벡터 PDF, 3매. 도 1·도 2를 첫 장에, 도 3의 5종을 다음 두 장에 배치.
- compound_01~05.svg: ACS 1996 기본 배율의 개별 구조 벡터.
- compound_01~05.mol: ChemDraw 등에서 읽어 편집하는 분자구조 원본. 파일을 읽은 뒤 해당 프로그램의 ACS 1996 스타일을 적용할 수 있음.
- formula_I.svg: 좁은 일반식. 고정 1-메틸사이클로펜틸/(S)-피페콜아마이드 코어, Ar 가변.
- sheet_01~03.svg: PDF와 동일 배율의 도면 페이지 벡터.
- structure_style_verification.json: 원자료 해시, 구조·입체 검증, 설정값과 실제 도면 결합 길이.

## 적용 방식
ACS의 화학구조 지침은 ChemDraw 등의 화학 전용 프로그램을 사용하고 지정된 스타일을 적용하도록 한다. ACS 지침에 명시된 주요 값은 결합 길이 14.4pt, 선 굵기 0.6pt, 이중결합 간격 18%, Arial/Helvetica 10pt이다. 일반 삽화 생성 도구로 구조를 그리는 방식과 구분된다.

이 컴퓨터에는 ChemDraw가 설치되어 있지 않다. 따라서 RDKit의 공식 DrawMoleculeACS1996 모드 및 시스템 Arial 글꼴로 제작했다. ChemDraw에서 직접 출력한 파일이라고 주장하지 않는다. RDKit 모드는 ACS 스타일 근사를 제공하며, 자동 캔버스 계산에 따른 실제 결합 길이의 작은 차이는 검증 JSON에 기록했다. 모든 화합물에 같은 모드를 적용했다.

특허 PDF에는 원본을 모두 같은 비율인 150%로 배치했다. 따라서 선·문자·입체 쐐기가 비례해 확대되고, 2/3 축소하면 기본 배율로 돌아온다. PCT의 흑백 선, 명확한 문자, 축소 후 판독성 및 불필요한 설명문 최소화 취지를 반영했다. 본문 정의 및 출원 국가의 형식 요건과 최종 대조하는 절차는 별도이다.

## 도면과 구조 대응
| 화합물 번호 | 전체 ID | Ar |
|---|---|---|
| 1 | D06f130eb01ce | 5,6-디플루오로피리딘-3-일 |
| 2 | De3f21a808b86 | 5-시아노피리딘-2-일 |
| 3 | C4_py_5F_3 | 5-플루오로피리딘-3-일 |
| 4 | C4_py_6Cl_3 | 6-클로로피리딘-3-일 |
| 5 | D04de432f1ced | 3-클로로-4-플루오로페닐 |

도 1의 일반식 I는 국문 보강본의 좁은 계열이며 기존 초안의 가변 R1·5/7원 고리까지 모두 표시한 일반식이 아니다. 기존 문서에 삽입할 때는 일반식 정의와 도면 번호를 함께 맞춰야 한다. 표의 Ar 정의는 별도 본문에 기재한다.

## 검증
5종 모두 실제 계산에 쓰인 SMILES로부터 생성했다. 고리 질소 및 F/Cl/CN의 연결 위치를 부분구조로 점검했고, 입체 쐐기가 포함된 MOL 저장·재읽기 후 원자료와의 입체구조 동일성을 확인했다. 모두 피페리딘 2-위치 (S)이다. 입체배치는 쐐기 결합으로 표현하고 작은 (S) 중복 주석은 생략했다.

특히 기존 본문의 De3 명칭 “6-시아노피리딘-3-일”은 저장된 구조와 다르다. 이번 그림은 올바른 저장 구조인 “5-시아노피리딘-2-일”을 표시한다. 분자의 연결성을 이름에 맞춰 임의 변경하지 않았다.

## 확인한 공식 자료
- ACS 저자 지침, Structural Formulas: https://researcher-resources.acs.org/publish/author_guidelines?coden=afsthl
- ACS ChemDraw 교육자료(일반적 도구·스타일 사용 맥락): https://www.acs.org/content/dam/acsorg/acs-webinars/2025/labnotes/2025-09-17-labnotes-chemdraw-insider-secrets-every-chemist-should-know.pdf
- IUPAC 구조 도면 권고: https://iupac.qmul.ac.uk/drawing/drawing.html
- IUPAC 입체배치 도면 권고: https://iupac.qmul.ac.uk/drawing/stereo.html
- RDKit 공식 ACS 모드: https://www.rdkit.org/docs/cppapi/namespaceRDKit_1_1MolDraw2DUtils.html
- WIPO PCT Rule 11(특히 11.11, 11.13): https://www.wipo.int/en/web/pct-system/texts/rules/r11

이번 작업 범위는 도면이다. 명세서·실험·선행기술에 남아 있는 검토를 완료한 것으로 취급하지 않는다.
'''
(d/'README.md').write_text(readme)
print(d/'LUMEN_특허도면_ACS.pdf')
