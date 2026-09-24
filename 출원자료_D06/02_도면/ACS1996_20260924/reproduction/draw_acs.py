from pathlib import Path
import math,json,csv,hashlib,re
from rdkit import Chem,rdBase
from rdkit.Chem import rdDepictor,rdMolDescriptors,Descriptors
from rdkit.Chem.Draw import rdMolDraw2D
ROOT=Path('/Users/choieuro/Developer/LUMEN');OUT=ROOT/'docs/patent/도면_ACS1996_20260924';OUT.mkdir(exist_ok=True)
rows={r['candidate_id']:r for r in csv.DictReader((ROOT/'results/design/2026-09-24-dual-rank/md_shortlist.csv').open())}
ids=['D06f130eb01ce','De3f21a808b86','C4_py_5F_3','C4_py_6Cl_3','D04de432f1ced']
ars=['5,6-디플루오로피리딘-3-일','5-시아노피리딘-2-일','5-플루오로피리딘-3-일','6-클로로피리딘-3-일','3-클로로-4-플루오로페닐']
caps=['*c1cc(F)c(F)nc1','*c1ccc(C#N)cn1','*c1cc(F)cnc1','*c1ccc(Cl)nc1','*c1cc(Cl)c(F)cc1']
core=Chem.MolFromSmiles('CC1(C(=O)C(=O)N2CCCC[C@H]2C(=O)NC)CCCC1');rdDepictor.Compute2DCoords(core)
c=core.GetConformer();a=c.GetAtomPosition(1);b=c.GetAtomPosition(15);t=-math.atan2(b.y-a.y,b.x-a.x)
for i in range(core.GetNumAtoms()):
 v=c.GetAtomPosition(i);c.SetAtomPosition(i,(v.x*math.cos(t)-v.y*math.sin(t),v.x*math.sin(t)+v.y*math.cos(t),0))
def prepare(s):
 m=Chem.MolFromSmiles(s);rdDepictor.GenerateDepictionMatching2DStructure(m,core)
 return rdMolDraw2D.PrepareMolForDrawing(m)
def draw(m,stem):
 d=rdMolDraw2D.MolDraw2DSVG(-1,-1);o=d.drawOptions()
 o.fontFile='/System/Library/Fonts/Supplemental/Arial.ttf';o.addStereoAnnotation=False
 rdMolDraw2D.DrawMoleculeACS1996(d,m)
 d.AddMoleculeMetadata(m)
 lengths=[]
 for bond in m.GetBonds():
  a=d.GetDrawCoords(bond.GetBeginAtomIdx());b=d.GetDrawCoords(bond.GetEndAtomIdx());lengths.append((a-b).Length())
 d.FinishDrawing();svg=d.GetDrawingText()
 # The ACS drawing coordinate units are treated as points for physical output.
 svg=re.sub(r"(width|height)='([0-9.]+)px'",r"\1='\2pt'",svg)
 (OUT/(stem+'.svg')).write_text(svg)
 return {'configured_bond_length_pt':14.4,'actual_mean_bond_length_pt':sum(lengths)/len(lengths),'actual_min_bond_length_pt':min(lengths),'actual_max_bond_length_pt':max(lengths),'line_width_pt':o.bondLineWidth,'font_size_pt':o.fixedFontSize,'font':'Arial','multiple_bond_offset':o.multipleBondOffset,'method':'rdMolDraw2D.DrawMoleculeACS1996'}
records=[]
for n,(cid,ar,cap) in enumerate(zip(ids,ars,caps),1):
 s=rows[cid]['smiles'];m=prepare(s);assert Chem.FindMolChiralCenters(m)==[(11,'S')]
 assert Chem.MolFromSmiles(s).HasSubstructMatch(Chem.MolFromSmarts(cap))
 block=Chem.MolToMolBlock(m);back=Chem.MolFromMolBlock(block)
 assert Chem.MolToSmiles(back,True)==Chem.MolToSmiles(Chem.MolFromSmiles(s),True)
 (OUT/f'compound_{n:02d}.mol').write_text(block)
 style=draw(m,f'compound_{n:02d}')
 records.append({'number':n,'id':cid,'Ar':ar,'smiles':s,'CIP':'S','formula':rdMolDescriptors.CalcMolFormula(m),'MW':round(Descriptors.MolWt(m),3),'source_and_mol_stereo_match':True,'cap_connectivity_match':True,'drawing':style})
generic=prepare('CC1(C(=O)C(=O)N2CCCC[C@H]2C(=O)NC[*])CCCC1')
for atom in generic.GetAtoms():
 if atom.GetAtomicNum()==0:atom.SetProp('atomLabel','Ar')
gstyle=draw(generic,'formula_I')
manifest={'rdkit':rdBase.rdkitVersion,'source':'results/design/2026-09-24-dual-rank/md_shortlist.csv','source_sha256':hashlib.sha256((ROOT/'results/design/2026-09-24-dual-rank/md_shortlist.csv').read_bytes()).hexdigest(),'method':'RDKit official ACS 1996 mode, Arial; ChemDraw application not installed or used','patent_scale':1.5,'notes':'ACS mode approximates stylesheet; flexi-canvas rounding yields small differences in actual bond lengths, recorded below. No manual reinterpretation of connectivity.','generic_drawing':gstyle,'compounds':records}
(OUT/'structure_style_verification.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
print(json.dumps([(r['id'],r['drawing']['actual_mean_bond_length_pt']) for r in records]))
