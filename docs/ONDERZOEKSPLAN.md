# Van tussenresultaat naar aantoonbaar informatiegebruik

**Onderzoeksontwerp · 25 december 2026**

Het [dagprogramma](DAGPROGRAMMA.md) bepaalt de uitvoering. Dit document motiveert ook vervolgvragen buiten de dagproef.

Dit is een beslisdocument. Het is geen preregistratie, geen toestemming voor uitgaven en geen wijziging van de reeds vastgelegde onderzoeken.

## 1. Wat de paper moet bewijzen

**Hoofdvraag.** Als een taalmodel twee juiste waarden ter beschikking heeft, maakt de manier waarop het die waarden opschrijft dan aantoonbaar verschil voor de juistheid van de volgende berekening, bij gelijk aantal modelaanroepen en tokens?

**Uitbreiding.** Als elke oorspronkelijke oplossing fout is, kan het model dan zelfstandig twee bruikbare bijdragen herkennen en combineren? Vergroot doelbewuste sturing van de interne experts de kans daarop?

Deze vragen verdienen afzonderlijke uitkomsten. De eerste studie kan op zichzelf staan. De uitbreiding mag alleen tot een claim over MoE leiden als de router daadwerkelijk extra waarde heeft boven gewone sampling.

### Wat al vaststaat

- In de [eerste studie](rapport.md) won synthese 6 keer en verloor ze 10 keer van een nieuwe poging op 343 vragen met drie geldige verkeerde antwoorden. De uitkomst was niet beslissend.
- In de [kleine vervolgproef](CROSSED.md) ontstond op 32 vragen geen geval waarin uitsluitend de combinatie van bronnen alle juiste deelwaarden bevatte. Zonder die gelegenheid is een uitspraak over het vermogen tot combineren niet mogelijk.
- In de aanvullende optelproef waren beide waarden in beide late antwoordvormen steeds aanwezig. De vergelijking leverde 64 juiste sommen op, de losse velden 7. Dat zijn acht geselecteerde families met herhaalde metingen. De proef is bedacht na eerdere uitkomsten. De programmacode gaf de bewerking en de breedte van de velden. De volgorde van de twee overgenomen getallen was niet altijd gelijk.
- In drie achteraf geselecteerde gevallen zijn de relevante feiten vooraf uitgezocht en gelabeld. Eén geval doorstond alle controles. Dat zegt nog niets over autonome selectie. Op één andere pilotvraag leverden twee elkaar opheffende fouten het juiste eindantwoord.

Al deze data blijven ontwikkelmateriaal. De oudere fase 2A blijft onder haar oorspronkelijke protocol. Gebruik geen gedeeltelijke scores daarvan voor deze studie.

## 2. Wat hier oorspronkelijk aan kan zijn

[Scratchpads](https://arxiv.org/abs/2112.00114), [verschillende rekennotaties](https://arxiv.org/abs/2607.16693), [expertvariatie](https://proceedings.mlr.press/v306/chen26er.html) en [diversiteit van redeneermethoden](https://arxiv.org/abs/2610.37375) zijn al onderzocht. Ook de [vergelijking met een onafhankelijke poging](https://arxiv.org/abs/2608.18379) heeft een duidelijk precedent.

De mogelijke bijdrage is een meetmethode die onderscheid maakt tussen vier gebeurtenissen. Beide benodigde feiten zijn beschikbaar, het model neemt ze in de juiste rol over, het gebruikt ze aantoonbaar allebei en het berekent de uitkomst correct. Gebruik verwisselde bronnen, doelgerichte wijzigingen, afleiders en verwijderingen om alternatieve verklaringen te testen. Publiceer ook een voorbeeld waarin alleen de eindscore een onjuiste mechanistische conclusie zou geven.

Herhaal vóór registratie en vóór indiening een gerichte zoekactie in arXiv, ACL Anthology, OpenReview en de citaties van bovenstaande artikelen. Archiveer zoektermen, versies en de dichtstbijzijnde vergelijking per studie. Als de methode al bestaat, positioneer het werk als onafhankelijke replicatie of kies de nog niet geteste uitbreiding. Geen claim van een primeur op basis van deze verkenning.

## 3. Werkvolgorde en beslissingen

| Stap | Uitvoering | Beslissing |
|---|---|---|
| A · Audit | Laat een tweede beoordelaar geblindeerd voorbeeldgevallen controleren. Laat een tweede implementatie de sommen, seeds, tokenposities en scoretabellen verifiëren. | Eerst alle fouten oplossen die de uitkomst kunnen veranderen. Documenteer elke correctie. |
| B · Falsificatie | Ontwikkel op 24 nieuwe families met vier antwoordvormen. Onderzoek of het effect verdwijnt met een neutrale instructie, een natuurlijk antwoordveld en passende controles. | Schaal de sterke claim alleen op bij een voorsprong van minstens 3 van 24 families tegenover de actieve controle en dezelfde richting onder minstens twee instructieteksten. Dit is een praktische selectiegrens, geen significantietoets. |
| C · Vastleggen | Leg de definitieve methode, minimale interessante winst, steekproef, uitsluitingen, controlevarianten, toetsvolgorde en kosten vooraf vast. Laat een onafhankelijke lezer proberen de hypothese met de controles te weerleggen. | Geen toetsdata genereren vóór het vastzetten van protocol, code en seedprocedure. |
| D · Bevestiging | Voer één gepaarde hoofdvergelijking uit op nieuwe opgaven met Granite. Voer de onafhankelijke replicatie ongewijzigd uit op een tweede architectuur als het eerste bewijs en het beschikbare budget dat rechtvaardigen. | Alleen een claim over meerdere modellen bij een afzonderlijk positief resultaat op elk model. |
| E · Autonome combinatie | Onderzoek op nieuwe taken waar verschillende natuurlijke fouten ontstaan. Voer pas na een haalbaarheidstoets een aparte routerstudie uit. | Stop deze uitbreiding als complementaire gevallen te zeldzaam blijven. Publiceer dan de grenzen van de methode. |
| F · Publicatie | Maak een Engelstalig artikel, benchmark, onafhankelijke verificatie en reproduceerbaar archief. | Controleer claims, licenties en anonimiteit. Geen openbare registratie of indiening zonder akkoord. |

Bij uitblijven van een effect in B is een kleine, vooraf vastgelegde replicatie van de oorspronkelijke opzet nog waardevol. Beschrijf die als een onderzoek naar de omstandigheden waaronder het effect verdwijnt. Verander na inzage in D geen primaire uitkomst of steekproef.

## 4. Proef B en D — probeer de eenvoudigste verklaring te winnen

### Actieve vergelijking

Beide condities krijgen exact dezelfde invoer. In de ene schrijft het model twee gelabelde waarden en een totaal. In de andere schrijft het een expliciete berekening. Het model genereert elk cijfer zelf. Stuur geen antwoord of berekende deelwaarde naar de decoder. Gebruik één oproep per conditie, dezelfde tokenlimiet, gelijke voorinvulling, dezelfde posities voor het eindantwoord en gekoppelde toevalsreeksen. Randomiseer uitvoeringsvolgorde. Meet invoer, uitvoer, actieve tijd en geheugen apart. Vermeld geforceerde tekens en hoeveel informatie de opgegeven antwoordbreedte geeft.

### Belangrijkste tegenverklaringen

| Alternatieve verklaring | Controle | Gevolg voor de conclusie |
|---|---|---|
| De oude instructie vroeg alleen om de som terwijl de decoder meerdere velden afdwong. | Geef in beide condities een neutrale instructie die tussenstappen toestaat. Herhaal de oude instructie apart. | Verdwijnt het verschil, rapporteer een interactie tussen instructie en decoder. |
| Het plusteken verklapt wat het model moet doen. | Geef de bewerking even expliciet in beide prompts. Vergelijk met een neutraal scheidingsteken op dezelfde positie en met de bewerking in woorden. | Alleen winst met de juiste operator ondersteunt een bewerkingsspecifiek effect. |
| Andere volgorde, opvulling of positie verklaart de winst. | Varieer de bronvolgorde en verwissel labels. Gebruik een tweede uitlijning zonder leidende lege regels. Controleer de feitelijke token-ID’s per tokenizer. | Resultaten alleen binnen de werkende vorm rapporteren. |
| De ene vorm laat het model andere invoergetallen overnemen. | Score op alle gevallen. Voer daarnaast een afzonderlijke diagnose uit met exact dezelfde opgelegde operanden in dezelfde volgorde voor beide vormen. | Daarmee scheiden we extractie van de uitvoering van een bewerking. Deze diagnose meet geen autonome extractie. |
| Het model kopieert of gokt. | Verander A en B onafhankelijk, varieer irrelevante C, verwijder elk relevant gegeven apart. Laat in een aparte vrije conditie ook “onvoldoende informatie” toe. | Correcte getallen bij onvolledige invoer zijn geen bewijs dat de ontbrekende waarde gebruikt is. |
| De score komt door twee elkaar opheffende fouten. | Scoor zowel beide tussenwaarden in de juiste rol als de einduitkomst en de rekenkundige consistentie. | Meld eindscore en correctheid van het hele traject apart. |
| Het werkt alleen bij korte optelsommen. | Reserveer afzonderlijke toetsen met aftrekken, meerdere termen, wisselende antwoordlengte en een niet-rekenkundige taak zoals het combineren van twee tabelrelaties. | Beperk de claim tot taken waarvoor replicatie slaagt. |

**Ontwikkeling.** Gebruik 24 nieuwe families met verschillende getalgroottes, met en zonder tientalovergang. Verdeel ze vooraf evenwichtig over drie instructieteksten. Vier vormen maal elf presentaties per familie kosten 1.056 aanroepen. Aanvullende controles zijn aparte, vooraf begrote proeven. Laat de inhoud van de bevestigingsset gesloten.

**Hoofdtoets.** Neem voor de eerste publiceerbare claim alleen de vooraf gekozen opteltaak en twee late antwoordvormen. Gebruik nieuwe, willekeurig getrokken basisparen en voorkom overlap van de afgeleide combinaties tussen families en met de pilot. Kies wisselende veranderingen met vier verschillende doeluitkomsten, voorkom zichtbare doelgetallen en balanceer tientalovergangen. Eén familie omvat vier waardecombinaties, elk in twee volgordes, één afleidervariant en twee weglatingen. Een tweede seed en extra taaksoorten zijn gevoeligheidsanalyses, geen extra onafhankelijke observaties.

**Primaire uitkomst.** Een familie slaagt volledig als bij alle acht complete presentaties de juiste deelwaarden en uitkomst verschijnen, het relevante antwoord bij de afleider behouden blijft en het model bij beide weglatingen de oorspronkelijke uitkomst niet reproduceert. Voor optellen telt een verwisseling van de twee operanden niet als rekenfout. Controleer labeltoewijzing daarnaast apart. Voor aftrekken is volgorde essentieel. Rapporteer per component de score, zodat één fout in een weglatingsproef de overige prestaties niet verbergt.

**Statistiek.** Kies één primaire vergelijking op familietotaal. Rapporteer de vier cellen van de gepaarde tabel, verschil in procentpunten, een vooraf gespecificeerd 95%-interval voor gepaarde proporties en een tweezijdige exacte McNemar-toets bij 0,05. Bij weinig wisselingen ook een conservatief interval. Bepaal de intervalmethode en controleer de dekking vóór registratie. Schat verschillen in gemiddelde presentatie-accuratesse met herhalingen per familie geclusterd. Corrigeer eventuele extra bevestigende toetsen met Holm of leg een vaste toetsvolgorde vast. Nul discordanties betekenen dat de vergelijking geen richting kan onderscheiden.

### Steekproef en rekenbudget

Voorgesteld minimaal interessant verschil voor de strenge familiescore is 15 procentpunt. Bij 192 onafhankelijke families geeft een exacte berekening voor een werkelijk verschil van 15 procentpunt de volgende detectiekansen. De discordantie is het aandeel families waarin precies één antwoordvorm slaagt.

| Aangenomen discordantie | Detectiekans |
|---:|---:|
| 30% | 96,9% |
| 40% | 90,0% |
| 50% | 82,0% |

Dit zijn scenario’s onder een identieke verdeling over onafhankelijke families. Controleer de aannames op ontwikkeling en simuleer vóór registratie ook het definitieve, gestratificeerde ontwerp. De acht oude families schatten de effectgrootte te onzeker om de steekproef daarop te baseren. De berekening betreft het aantonen van een verschil ten opzichte van nul. Een claim van minstens 15 procentpunt winst vereist dat ook de ondergrens boven 15 ligt.

**Rekenregel.** Neem m discordante paren uit een binomiale verdeling met parameters n en q. Gegeven m is het aantal winsten binomiaal met succeskans (q + 0,15) / (2q). Sommeer voor ieder m de kansen op alle uitkomsten die volgens de tweezijdige exacte toets onder kans 0,5 worden verworpen. Weeg deze kansen met de verdeling van m.

Per model kost de hoofdvergelijking 192 × 2 × 11 = 4.224 aanroepen. De eerdere korte formatproef gebruikte circa 119 seconden actieve generatietijd voor 264 aanroepen. Bij gelijkblijvende snelheid is dat ongeveer 32 minuten actieve tijd op dezelfde backend, exclusief laden, wachttijd en herstarts. Dit is geen doorlooptijd of cloudprijs. De tweede architectuur vergt eigen kalibratie en controle van de tokenizer. Geen opschaling wanneer de steekproef of onafhankelijke replicatie niet past. Beschrijf een kleinere studie als verkennend.

## 5. Proef E — echte verkeerde routes

**Stap 1. Vind een taak met voldoende kansen.** Kies op ontwikkeling taken waarin twee onafhankelijk te controleren feiten nodig zijn, bijvoorbeeld een nettovoorraad of twee opeenvolgende tabelrelaties. Alle drie pogingen ontvangen het volledige probleem. Meet hoeveel vragen drie geldige fouten én unieke gezamenlijke dekking opleveren zonder zichtbaar eindantwoord. Een nuttige informatiedichtheid moet volgen uit de gewenste gevoeligheid en het resterende budget. Bij 2% echte kansen zijn gemiddeld 5.000 vragen nodig om 100 gevallen te vinden. Dat is geen powergarantie.

**Stap 2. Houd selectie en combinatie uit elkaar.** Vergelijk dezelfde bronset in ruwe vorm, automatisch gegroepeerd met alle conflicten zichtbaar en met vooraf door een beoordelaar geselecteerde juiste feiten. Die laatste conditie is alleen een bovengrens. Een automatische selector ziet geen referentieantwoord, geen oplossing en geen indicatie welke route juist is. Bewaar fouten en ontbrekende velden. Twee onafhankelijke beoordelaars beoordelen een vooraf getrokken, gemaskeerde steekproef met positieve en negatieve gevallen. Rapporteer overeenstemming en leg geschillen vast.

**Stap 3. Bewijs afhankelijkheid.** Na succes moeten verwijderingen van de onmisbare feiten het herstel wegnemen. Verwissel elk feit met een geldige variant uit een gekoppelde opgave. Verander het verwachte antwoord precies overeenkomstig. Controleer ook een irrelevant gewijzigd feit, elke bron afzonderlijk, omgekeerde volgorde en een nieuwe poging zonder bronnen. Maak onderscheid tussen een proef waarin het oorspronkelijke probleem zichtbaar blijft en een diagnose waarin opnieuw rekenen onmogelijk is.

**Stap 4. Isoleer de router.** Vergelijk gewone sampling, expliciete methodeprompts, temperatuurvariatie afgestemd op individuele prestaties, een even lange ingreep op een controlepositie en gerichte routering. Controleer werkelijke expert-ID’s vóór dispatch op dezelfde vaste tokens met ingreep aan en uit. Houd het aantal actieve experts, aantal oproepen en tokenbudget gelijk. Meet tijd en rapporteer ook accuratesse bij gelijke tijd. Vergelijk winst over alle vragen, aangevuld met dezelfde vragen waarop beide strategieën drie fouten produceren. Verschillende achteraf geselecteerde foutgroepen mogen de primaire winst niet bepalen.

**Beslissing.** Leg voor deze aparte studie een nieuwe steekproefberekening en een kleinere praktisch relevante winst vast. Alleen een aantoonbare verbetering van kans op bruikbare dekking én uiteindelijk correct herstel bij vergelijkbare kosten kan een claim over de toegevoegde waarde van de router ondersteunen. Als de methode alleen met vooraf geselecteerde gegevens werkt, ligt de bijdrage bij informatiegebruik en foutdiagnostiek.

## 6. Middelen, planning en verantwoord publiceren

- **Eerste mijlpaal.** Maak de 24 ontwikkelfamilies, een onafhankelijke scorer, een controle op overlappende getallen en een computervrije reproductie van de primaire statistiek. Leg een korte beslisnotitie vast voordat nieuwe toetsdata worden bekeken.
- **Tweede mijlpaal.** Kalibreer een geschikte inbegrepen rekenomgeving. Een overdracht van MLX naar een andere backend telt als een afzonderlijke uitvoering. Geen zware lokale run op een bezette computer. Geen GitHub Actions.
- **Derde mijlpaal.** Laat het protocol kritisch lezen. Bevries modelrevisies, promptbytes, tokenizer, software, rekenregels en analyse. Kies een toekomstige seedbron of een afgeschermde seed en maak een controleerbare tijdstempel. Vraag toestemming voor externe registratie, uitgaven en het benaderen van derden.
- **Vierde mijlpaal.** Voer de hoofdtoets één keer uit. Registreer technische afwijkingen en ongeldige uitkomsten. Geef de onafhankelijke replicator alleen protocol en code, zonder verwachte uitslagen. Tweede model en tweede uitvoerder beantwoorden verschillende vragen.
- **Laatste mijlpaal.** Lever een Engelstalig manuscript, taakgenerator, negatieve gevallen, bronverwijderingen, gepaarde uitkomsten, kostenlogboek en een reproduceerbaar archief met versienummer. Laat een onafhankelijke onderzoeker de tabellen reconstrueren. Controleer vóór een eventuele anonieme indiening de regels rond de al openbare repository.

**Financiële grens.** De eerste stappen zijn gepland op €0 extra. Er is geen betaalde rekenkracht goedgekeurd. Alleen als een korte meting het nut en de totale kosten onderbouwt, is een afzonderlijk voorstel van maximaal €20 inclusief eventuele belasting zinvol. Geen automatische vervolguitgaven. Als onafhankelijke menselijke controle niet beschikbaar is, meld dit expliciet en beperk de claims.

**Publicatiebesluit.** Een stabiel effect bij nieuwe opgaven, een sterke actieve controle, heldere foutanalyse en onafhankelijke replicatie rechtvaardigen een paper over gecontroleerd informatiegebruik. Een verdwijning van het effect bij neutrale instructie kan een waardevolle negatieve studie opleveren als de oorzaak aantoonbaar is. Een paper over samenwerking binnen een MoE vergt daarnaast bewijs uit proef E. Een grotere steekproef van hetzelfde meetprobleem is daarvoor onvoldoende.
