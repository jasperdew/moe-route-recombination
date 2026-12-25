from pathlib import Path
import re,html
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import A4
D=Path('fase2')
base=Path('/System/Library/Fonts/Supplemental')
for name,file in [('Text','Georgia'),('Head','Arial Bold'),('Label','Arial')]:
 pdfmetrics.registerFont(TTFont(name,str(base/(file+'.ttf'))))
p=D/'output/pdf/Granite-MoE-research-draft.pdf'
c=Canvas(str(p),pagesize=A4);width,height=A4
c.setTitle('Does expert diversity help when every answer is wrong?')
ink='#192C3A';accent='#06675F';muted='#526573'
def text(x,y,s,font='Label',size=9,col=muted):
 c.setFont(font,size);c.setFillColor(HexColor(col));c.drawString(x,y,s)
def frame(i):
 global y
 text(50,793,'SPARSE MODELS     /     REASONING', 'Head',9,accent)
 text(413,793,'RESEARCH DRAFT     25 DEC 2026','Head',8)
 c.setStrokeColor(HexColor('#C3D0D0'));c.line(50,781,545,781);c.line(50,57,545,57)
 text(50,39,'Granite 3.1    /    Initial results and prospective study')
 text(460,39,'IN PROGRESS     %02d'%i,'Head',8,accent);y=754
def para(s,size=10.3,lead=14.6,font='Text',col=ink,gap=11):
 global y
 s=html.escape(s.replace('**',''))
 s=re.sub(r'\[([^]]+)\]\(([^)]+)\)',r'<a href="\2" color="#06675F"><u>\1</u></a>',s)
 q=Paragraph(s,ParagraphStyle('normal',fontName=font,fontSize=size,leading=lead,textColor=HexColor(col)))
 h=q.wrap(494,700)[1];y-=h;q.drawOn(c,50,y);y-=gap
data=(D/'manuscript/draft.md').read_text().split('\n\n')
for i,s in enumerate(data):print(i,s[:28])
def table(s):
 global y
 for j,row in enumerate(s.splitlines()):
  if j==1:continue
  cells=[x.strip() for x in row.strip('|').split('|')]
  c.setFillColor(HexColor(accent if not j else '#E9F1F1' if j%2==0 else '#F4F7F7'));c.rect(50,y-25,495,25,stroke=0,fill=1)
  for t,x in zip(cells,[57,275,326,367,410,501]):text(x,y-16,t,'Head' if not j else 'Label',8.8,'#FFFFFF' if not j else ink)
  y-=25
 y-=15
for page,bounds in enumerate([(0,8),(8,14),(14,len(data))],1):
 frame(page)
 for i in range(*bounds):
  s=data[i].strip()
  if s.startswith('# '):para(s[2:],25,29,'Head',ink,15)
  elif s.startswith('## '):para(s[3:],15,19,'Head',accent,9)
  elif s.startswith('|'):table(s)
  elif s.startswith('1. Chen'):
   for z in s.splitlines():para(z,9.6,13,'Label',ink,7)
  elif i==1:continue
  else:para(s)
 print('page',page,y)
 c.showPage()
c.save()
