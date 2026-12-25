from budget import *
from diagnostics import chart
def num(x,digits=2):return f'{x:.{digits}f}'.replace('.',',')
def fmt(a):
 if not a['n']:return 'onbepaald (geen passende vragen)'
 n=a['n'];ci=a['ci']
 s=f"{a['a']}/{n} ({num(100*a['a']/n,1)}%) tegen {a['b']}/{n} ({num(100*a['b']/n,1)}%), {a['w']} winst en {a['l']} verlies, Δ {num(a['delta'])} pp"
 s+=f", 95%-BI [{num(ci[0])}, {num(ci[1])}]" if ci else ', geen bruikbaar bootstrapinterval'
 if a['p']!=None:s+=', exact p='+num(a['p'],4)
 if a['low']:s+=', onvoldoende precisie'
 return s
def build(stage):
 rows=json.loads(Path('runs/'+stage+'.json').read_text())
 a=json.loads(Path('logs/'+stage+'.json').read_text())
 costs=compare(stage)
 n=len(rows);m=a['h1'];table=m.get('table',[[0,0],[0,0]])
 notes=[f'# Meetbijlage {stage} · {n} vragen','',f"R-parts tegen Fresh op WWW, {m.get('groups',0)} families. "+fmt(m)+'.','',
 '| R-parts ↓ / Fresh → | Fout of X | Goed |','|---|---:|---:|',f'| Fout of X | {table[0][0]} | {table[0][1]} |',f'| Goed | {table[1][0]} | {table[1][1]} |','',
 f"Netto op alle vragen {m.get('w',0)-m.get('l',0)}/{n} ({num(100*a['net'])} pp). Inclusief ongeldige kandidaten en zonder correcte kandidaat geldt "+fmt(a['noC'])+f". Bij {a['xrecover']} correcte R-parts-antwoorden in deze ruimere groep was er een X in het drietal.",'',
 '## Kandidaten en selectie','',
 'Alle kolommen geven aantallen vragen, behalve geldig (op 3n). Herhaald fout betekent minstens twee dezelfde geldige foute getallen. Verloren betekent ten minste één juiste kandidaat en foute of ongeldige synthese.','',
 '| Pool | Geldig | WWW | Eerste goed | Stemming | Pass@3 | Parts goed | Verloren | Herhaald fout |','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
 for k,v in a['pools'].items():notes.append('| '+k+' | '+' | '.join(str(v[z]) for z in ['valid','www','first','vote','pass','parts','lost','repeat'])+' |')
 notes+=['',f"R had {a['missing']}/{3*n} bronnen zonder bruikbare FACT-regels. {a['contains']}/{a['lines']} regels bevatten het eigen geparseerde eindgetal volgens de vooraf gekozen filter. Een numerieke match kan toevallig zijn. Er waren {a['cut']} afkappingen over {a['calls']} geregistreerde uitkomsten inclusief eventueel hergebruik van P1 als S1.",'',
 '## Gepaard tegenover R-parts','',
 'Steeds R-parts minus de genoemde arm. WWW duidt de R-deelgroep aan. Joint vereist WWW in beide pools. Alle secundaire intervallen zijn ongecorrigeerd en verkennend.','']
 for k,v in a['contrasts'].items():notes+=['- **'+k+'**  '+fmt(v)+'.']
 notes+=['','## Geldigheid per aanroep','','| Arm | C | W | X |','|---|---:|---:|---:|']
 for k,v in a['counts'].items():notes.append('| '+k+' | '+' | '.join(str(v.get(z,0)) for z in 'CWX')+' |')
 notes+=['','## Kosten','',f"Totaal {num(a['wall'])} s. Eerste tien volledige vragen {num(a.get('first10',0))} s. Piek volgens MLX {num(a['peak']/1e9)} GB. Elke aanroep verwerkt de volledige prefix opnieuw. De kolommen geven gemiddelde in- en uitvoertokens en wandtijd per vraag, daarna mediaan en p95. Alleen regels met only beperken zich tot één aanroep. Het combineren van runs veronderstelt seriële uitvoering.",'',
 '| Methode | In | Uit | sec | p50 | p95 |','|---|---:|---:|---:|---:|---:|']
 for k,v in a['cost'].items():notes.append('| '+k+' | '+' | '.join(num(x) for x in v)+' |')
 notes+=['','## Gelijke tijdslimieten','',
 'Getallen zijn juiste antwoorden binnen de tijd, gevolgd door het aantal te late ketens tussen haakjes. Elke noemer is de hele set. Dit is een retrospectieve deadline zonder herverdeling van bespaarde tijd.','',
 '| Methode | '+' | '.join(str(x)+' s' for x in next(iter(costs.values())))+' |','|---|'+'---:|'*len(next(iter(costs.values())))]
 for k,v in costs.items():notes.append('| '+k+' | '+' | '.join(f'{x} ({y})' for x,y in v.values())+' |')
 if 'mechanism' in a:notes+=['',f"Van de {n} vragen hadden {a['complement']} complementaire bronparen en {a['mechanism']} volledige verwijderingspatronen. Eén synthetisch sjabloon. Geen onafhankelijke precisieclaim."]
 if 'power' in a and stage!='smoke':
  p=a['power'];notes+=['','## Ontwerpsimulatie','',f"Bij een aangenomen netto-effect van +5 pp, discordantie {num(100*p['discordance'])}% (minimum 5%), WWW-fractie {num(p['rate']*100)}% en onafhankelijke vragen geeft de simulatie circa {p['eligible']} WWW-gevallen, dus {p['questions']} vragen voor ongeveer 80% power. Bij 300 vragen circa {num(100*p['planned_power'],1)}%. Monte Carlo met 10.000 trekkingen per omvang. De geschatte pilotpercentages hebben zelf onzekerheid."]
 plot=[(k,sum(x[k] for x in rows),n) for k in ['Fresh','Oparts','Rparts','Pparts','Sparts','vote4'] if k in rows[0]]
 Path(stage+'.svg').write_text(chart('Juiste antwoorden op alle vragen · '+stage,plot))
 notes+=['',f'![Nauwkeurigheid]({stage}.svg)','']
 if m['n']:
  Path(stage+'-www.svg').write_text(chart('Drie geldige fouten in R · '+stage,[(k,sum(x[k] for x in rows if x['R']=='WWW'),m['n']) for k in ['Fresh','Rparts','Rsingle','Ranswers','Rfull','Rfilter','Rsafe','Rplacebo'] if k in rows[0]]))
  notes+=['',f'![Herstel]({stage}-www.svg)','']
 return '\n'.join(notes)
if __name__=='__main__':
 for stage in sys.argv[1:]:Path(stage+'.md').write_text(build(stage))
