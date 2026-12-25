"""Generate the research note from Markdown. Run from repository root on macOS."""
from pathlib import Path
import html,re,json
from urllib.parse import urljoin
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import A4
D=Path('docs')
for font,name in [('Serif','Georgia'),('Heading','Arial Bold'),('Sans','Arial')]:
 pdfmetrics.registerFont(TTFont(font,'/System/Library/Fonts/Supplemental/'+name+'.ttf'))
C=Canvas(str(D/'Evidence-from-wrong-answers.pdf'),pagesize=A4)
ink='#142F3D';sea='#00645B';rust='#B34720';light='#E8F0EF';muted='#465D69';line='#C7D6D6'
url='https://github.com/jasperdew/moe-route-recombination/blob/main/docs/'
C.setTitle('When two wrong answers contain the right numbers')
C.setAuthor('MoE route recombination research project')
C.setCreator('ReportLab · Open research draft')
C.setSubject('Expert routing, cross-source arithmetic and answer boundaries')
def rule(x,y,u,v,col=line,w=.7):
 C.setStrokeColor(HexColor(col));C.setLineWidth(w);C.line(x,y,u,v)
def text(x,y,s,font='Sans',n=9,col=ink,right=False):
 C.setFillColor(HexColor(col));C.setFont(font,n)
 (C.drawRightString if right else C.drawString)(x,y,s)
def box(x,y,w,h,col):
 C.setFillColor(HexColor(col));C.rect(x,y,w,h,stroke=0,fill=1)
def paragraph(s,font='Serif',size=10.4,leading=14.85,col=ink,gap=11):
 global y
 s=html.escape(s.replace('**','').replace('`',''))
 s=re.sub(r'\[([^]]+)\]\(([^)]+)\)',lambda m:f'<a href="{urljoin(url,m[2])}" color="{sea}"><u>{m[1]}</u></a>',s)
 s=s.replace('10⁻⁵³','10<super>−53</super>')
 p=Paragraph(s,ParagraphStyle('normal',fontName=font,fontSize=size,leading=leading,textColor=HexColor(col)))
 h=p.wrap(495,720)[1];y-=h;p.drawOn(C,50,y);y-=gap
def table(block):
 global y
 rows=[[c.strip() for c in r.strip('|').split('|')] for r in block.splitlines() if not r.startswith('|---')]
 widths=[max(pdfmetrics.stringWidth(r[i],'Heading' if j==0 else 'Sans',9.1) for j,r in enumerate(rows))+16 for i in range(len(rows[0]))]
 assert sum(widths)<495,(rows[0],sum(widths))
 widths[0]+=(495-sum(widths))*.5
 for i in range(1,len(widths)):widths[i]+=(495-sum(widths))/(len(widths)-i)
 for j,row in enumerate(rows):
  box(50,y-22,495,22,sea if not j else '#F3F6F5' if j%2==0 else light)
  x=50
  for i,s in enumerate(row):
   w=widths[i];text(x+8 if not i else x+w-8,y-14.5,s,'Heading' if not j else 'Sans',9.1,'#FFFFFF' if not j else ink,i>0);x+=w
  y-=22
 y-=15
def chart():
 global y
 data=json.load(open('results/sprint-main-summary.json'))['results']['modes']
 text(50,y-10,'Correct sums by response boundary','Heading',11)
 text(545,y-10,'1,536 matched presentations','Sans',9,muted,True);y-=32
 for k,label,col in [('eq','Equation',sea),('fields','Fields',rust)]:
  for j,key in enumerate(['right','extended']):
   x=50+255*j
   if k=='eq':text(x,y,'At token 17' if not j else 'After line completion','Heading',9,muted)
   v=data[k][key];text(x,y-20,label,'Sans',9.4)
   box(x+53,y-21,139,8,light);box(x+53,y-21,139*v/1536,8,col)
   text(x+236,y-20,f'{v:,}','Heading',10,col,True)
  y-=21
 y-=16
 paragraph('Read the two columns at the same maximum allowance per format. Completed field answers often used eight more positions than equations. Each continuation used its existing cache.', 'Sans',9.2,12.5,muted,15)
def draw(i,page,n):
 global y
 y=750
 text(50,793,'LANGUAGE MODELS     /     EXPERIMENTAL REPORT','Heading',8.4,sea)
 text(545,793,'25 DECEMBER 2026     •     WORKING PAPER','Heading',8.3,muted,True)
 rule(50,780,545,780);rule(50,58,545,58)
 text(50,39,'MoE route recombination     /     Open research draft','Sans',8.8,muted)
 C.linkURL(urljoin(url,'../'),(50,32,280,50),relative=0)
 text(545,39,f'{i:02}     /     {n:02}','Heading',8.8,sea,True)
 for s in page.split('\n\n'):
  s=s.strip()
  if not s:continue
  if s.startswith('# '):paragraph(s[2:],'Serif',30,34,ink,18)
  elif s.startswith('## '):paragraph(s[3:],'Heading',21,25,ink,15)
  elif s.startswith('### '):paragraph(s[4:],'Heading',12.3,16,sea,6)
  elif s.startswith('|'):table(s)
  elif s=='<!-- CHART -->':chart()
  elif s.startswith('> '):paragraph(s[2:],'Sans',12.2,16.3,sea,14)
  else:paragraph(s)
 print(i,round(y,1));assert y>=57
 C.showPage()
pages=(D/'EXPERIMENTS.md').read_text().strip().split('\n---\n')
for i,page in enumerate(pages,1):draw(i,page,len(pages))
C.save()
