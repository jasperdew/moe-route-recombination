from pathlib import Path
import re,html
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import A4
D=Path('docs')
base=Path('/System/Library/Fonts/Supplemental')
for name,file in [('Text','Georgia'),('Head','Arial Bold'),('Label','Arial')]:
 pdfmetrics.registerFont(TTFont(name,str(base/(file+'.ttf'))))
p=D/'Crossed-arithmetic-pilot.pdf'
c=Canvas(str(p),pagesize=A4);width,height=A4
c.setTitle('Which step fails when wrong answers are combined?')
ink='#192C3A';accent='#06675F';muted='#526573'
def text(x,y,s,font='Label',size=9,col=muted):
 c.setFont(font,size);c.setFillColor(HexColor(col));c.drawString(x,y,s)
def frame(i):
 global y
 text(50,793,'SPARSE MODELS     /     REASONING', 'Head',9,accent)
 text(413,793,'RESEARCH NOTE     25 DEC 2026','Head',8)
 c.setStrokeColor(HexColor('#C3D0D0'));c.line(50,781,545,781);c.line(50,57,545,57)
 text(50,39,'Granite 3.1    /    Controlled routing and answer format')
 text(460,39,'PILOT REPORT     %02d'%i,'Head',8,accent);y=754
def para(s,size=10.2,lead=14.3,font='Text',col=ink,gap=11):
 global y
 s=html.escape(s.replace('**',''))
 s=re.sub(r'\[([^]]+)\]\(([^)]+)\)',r'<a href="\2" color="#06675F"><u>\1</u></a>',s)
 q=Paragraph(s,ParagraphStyle('normal',fontName=font,fontSize=size,leading=lead,textColor=HexColor(col)))
 h=q.wrap(494,700)[1];y-=h;q.drawOn(c,50,y);y-=gap
from urllib.parse import urljoin
url='https://github.com/jasperdew/moe-route-recombination/blob/main/docs/'
data=(D/'CROSSED.md').read_text().strip().split('\n\n')
def table(i,s):
 global y
 positions={8:[55,148,212,276,345,411,469],17:[55,188,265,341,411,476],23:[55,215,320,398,456]}
 heads={8:['Strategy','All wrong','Both parts','Only jointly','By source','By field','Conflicts'],
        17:['Response frame','Both inputs','Sum correct','Copied one','Strict pass','Seconds'],
        23:['Test item','Source pool','Fields','Equation','Strict pass']}
 for j,row in enumerate(s.splitlines()):
  if j==1:continue
  cells=[x.strip() for x in row.strip('|').split('|')] if j else heads[i]
  c.setFillColor(HexColor(accent if not j else '#E9F1F1' if j%2==0 else '#F4F7F7'))
  c.rect(50,y-24,495,24,stroke=0,fill=1)
  for t,x in zip(cells,positions[i]):text(x,y-15,t,'Head' if not j else 'Label',8.5,'#FFFFFF' if not j else ink)
  y-=24
 y-=13
def figure():
 global y
 text(50,y-9,'Correct totals on 64 presentations', 'Head',11,ink)
 y-=30
 for label,n in [('Answer first',1),('Separate fields',7),('Explicit equation',64)]:
  text(50,y-3,label,'Label',10,muted)
  c.setFillColor(HexColor('#E6EFEF'));c.rect(162,y-6,336,11,fill=1,stroke=0)
  c.setFillColor(HexColor(accent if n==64 else '#406883'));c.rect(162,y-6,336*n/64,11,fill=1,stroke=0)
  text(508,y-3,str(n),'Head',10,ink)
  y-=21
 y-=7
for page,sections in enumerate([range(8),range(8,15),[*range(15,20),30,31],range(20,30)],1):
 frame(page)
 if page==2:para('Routing results across 32 questions',16,20,'Head',accent,12)
 for i in sections:
  s=data[i]
  s=re.sub(r'\]\(([^)]+)\)',lambda m:']('+urljoin(url,m[1])+')',s)
  if i==17:figure()
  if s.startswith('# '):para(s[2:],24,28,'Head',ink,15)
  elif s.startswith('##'):para(s.lstrip('# '),14,18,'Head',accent,8)
  elif s.startswith('|'):table(i,s)
  elif i==31 or i==29:para(s,9.5,13,'Label',muted,9)
  elif page==4:para(s,9.8,13.4,gap=8)
  else:para(s)
 print(page,y)
 assert y>54
 c.showPage()
c.save()
