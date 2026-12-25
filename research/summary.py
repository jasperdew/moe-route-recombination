from core import *
from bounds import interval
from reporting import num
from ablate import cases
def table():
 gold={x['id']:number(x['answer']) for x in json.loads(Path('runs/test.json').read_text())}
 out=[]
 for x in cases():
  k=x['id']
  arms=json.loads(Path('runs/ablate',k+'.json').read_text())['result']
  row={name:int(parse(v['text'],v['cut'])==gold[k]) for name,v in arms.items()}
  row['id']=k;row['order']=''.join(str(i+1) for i in x['order'])
  row['seconds']=sum(v['seconds'] for v in arms.values())
  out.append(row)
 return out
def figure():
 d=json.loads(Path('logs/test.json').read_text())
 h=d['h1'];c=d['contrasts']
 a=[('Notities versus herkansing',h),('Zelfde invoerlengte, zonder feiten',c['wwwRneutral']),('Eén bron',c['wwwRsingle']),('Gewone sampling + synthese',c['Oparts']),('Methodeprompts + synthese',c['Pparts']),('Vier pogingen met stemming',c['vote4'])]
 s=['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="486" viewBox="0 0 1040 486"><rect width="1040" height="486" fill="#f7fafb"/><g font-family="Helvetica,Arial" fill="#172f44">']
 def label(x,y,t,size=16,bold=400,anchor='start'):
  s.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-weight="{bold}" font-size="{size}">{t}</text>')
 label(26,38,'Hoeveel voegt synthese na routervariatie toe?',26,700)
 label(26,67,'Verschil in procentpunten ten opzichte van de genoemde controle, met gepaard 95%-bootstrapinterval.',17)
 x=lambda v:570+44*v
 for v in range(-5,6):
  col='#556975' if not v else '#dfe7ea'
  s.append(f'<path d="M{x(v)} 110 V398" stroke="{col}" stroke-width="1"/>')
  label(x(v),425,str(v),15,400,'middle')
 label(26,105,'Drie geldige fouten · 343 vragen',17,700)
 label(26,267,'Alle 420 vragen',17,700)
 for i,(name,v) in enumerate(a):
  y=139+42*i+(36 if i>=3 else 0)
  lo,hi=v['ci'];z=v['delta']
  col='#00695a' if i==0 else '#245884'
  label(26,y+5,name,16)
  s.append(f'<path d="M{x(lo)} {y} H{x(hi)} M{x(lo)} {y-6} v12 M{x(hi)} {y-6} v12" fill="none" stroke="{col}" stroke-width="3"/><circle cx="{x(z)}" cy="{y}" r="6" fill="{col}"/>')
  label(810,y+5,f'{num(z)}  [{num(lo)}, {num(hi)}]',16,600 if not i else 400)
 label(26,462,'Links van nul scoort de controle beter. Alleen de eerste vergelijking was primair.',16)
 return ''.join(s)+'</g></svg>'
if __name__=='__main__':
 Path('effecten.svg').write_text(figure())
 r=table()
 cols='id order 1 2 3 12 13 23 pad1 pad2 pad3 pad12 pad13 pad23 123'.split()
 rows=['# Diagnostische herhalingen na selectie','','Alleen de zes herstelde WWW-vragen. Een 1 in de tabel betekent een juist eindgetal. De kolomkop geeft de zichtbare bron-ID’s, in de oorspronkelijke volgorde. Bij pad zijn ontbrekende bronnen vervangen door x-tokens tot de oorspronkelijke invoerlengte. Reguliere weglating maakt de prompt korter. Iedere poging heeft dezelfde vierde seed en een schone cache. Deze selectie achteraf levert geen nieuwe toets of schatting van een populatie-effect.','','| '+' | '.join(cols)+' |','|'+'---|'*len(cols)]
 for x in r:rows.append('| '+' | '.join(str(x[k]) for k in cols)+' |')
 rows+=['',f"De 78 oproepen kostten {num(sum(x['seconds'] for x in r))} seconden. Alle oorspronkelijke volledige antwoorden zijn op tokenniveau gecontroleerd.",'']
 Path('ablatie.md').write_text('\n'.join(rows))
 print('\n'.join(rows[-9:]))
