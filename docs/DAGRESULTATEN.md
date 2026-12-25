# Twee foute antwoorden kunnen samen genoeg informatie bevatten

**H1 · Helpt het om drie foute oplossingen aan een nieuwe poging te geven?** Daarvoor is nog geen overtuigend bewijs. In de eerdere proef op 343 taalopgaven met drie foutieve antwoorden leverde dit zes goede antwoorden op, tegenover tien bij opnieuw beginnen. De nieuwe proeven toetsen een kleiner deel van die vraag met twee bronnen.

**H2 · Voegt gerichte expertroutering iets toe?** We hebben geen nauwkeurigheidswinst aangetoond. De ingreep veranderde daadwerkelijk de actieve experts. In de laatste proef met Granite als lezer ontstonden zes strikte herstelgevallen bij gerichte routering en zeven bij gewone routering. De steekproef sluit kleine verschillen in beide richtingen niet uit.

**H3 · Kunnen twee afzonderlijke fouten elk een onmisbare goede bijdrage leveren?** Ja, in een gecontroleerde taak met aanwijzingen. In vijf gevallen doorstond Granite zowel omkering van de volgorde, verwijdering van elke bron als vier wijzigingen aan de getallen. De proef vertelt het model welke soort berekening het moet verkiezen. Zelf herkennen welke bron betrouwbaar is blijft een open vraag.

[Artikel in het Engels](EXPERIMENTS.md) · [PDF](Evidence-from-wrong-answers.pdf) · [Protocol van de nieuwe toets](../confirmation/PROTOCOL.md) · [Reproductie](REPRODUCE-DAY.md)

## Het sterkste tegenbewijs

Een eenvoudige instructie voor een computerprogramma volstond om alle 96 opgaven op te lossen. Neem steeds de twee getallen met het label voor de korte berekening en tel ze op. Dat lukte doordat de korte berekeningen hier altijd juist waren. De proef toont dat een taalmodel soms twee bronnen kan gebruiken als we het vertellen welk kenmerk betrouwbaar is. Voor een praktisch voordeel van het model boven die eenvoudige regel is hier geen bewijs.

Ook de oorspronkelijke uitleg van de formatproef hield geen stand. Bij losse antwoordvelden leken 1.212 van de 1.536 sommen fout. In 1.209 gevallen lazen we alleen het begin van een juiste som. Het verschil tussen 324 en 1.530 goede antwoorden verdween na uitlezen van de regel. De losse velden eindigden op 1.533 en de vergelijking op 1.530. De vergelijking leverde het antwoord wel acht posities eerder bij de 1.209 aangevulde sommen.

## Wat de indeling veranderde

In een nieuwe reeks van 96 opgaven maakte Granite twee pogingen met verschillende, wiskundig gelijkwaardige formuleringen. Iedere poging bevatte een korte en een lange deelberekening. Het model dat de antwoorden samenvoegde zag alleen de vier tussenresultaten en hun labels. Het kreeg de opgave en de voorgestelde eindantwoorden niet te zien.

Van de 96 paren voldeden er 26 aan de strengste voorwaarden voor een kans op herstel. Beide eindantwoorden waren fout, elk was de correcte som van de eigen voorspelde getallen, geen enkele poging had beide goede onderdelen en alleen samen leverden ze de benodigde waarden. We tellen alle 96 opgaven mee, ook de 70 zonder zo’n kans.

| Lezer van dezelfde gerichte Granite-pogingen | Per poging gegroepeerd | Per onderdeel gegroepeerd | Ook alle vier wijzigingen goed |
|---|---:|---:|---:|
| Granite, hetzelfde model | 1 | 6 | 5 |
| Qwen, een ander model | 1 | 17 | 15 |

Voor elk geteld geval moesten beide getallen en het totaal kloppen bij beide bronvolgordes. Zodra we één van de twee bronnen weghaalden, moest het juiste eindantwoord verdwijnen. Voor de laatste kolom verhoogden we elk relevant getal afzonderlijk met één en veranderden we ook beide afleiders apart. Alleen de relevante wijzigingen mochten het berekende totaal veranderen.

Bij Granite is het verschil van vijf gevallen onzeker. De tweezijdige gepaarde toets geeft p = 0,125. Bij Qwen won de indeling per onderdeel zestien keer en verloor ze nooit, p = 0,000031. Het geschatte voordeel is 16,7 procentpunt met een conservatief 95%-interval van 4,6 tot 27,0 punten. Deze uitkomst geldt voor één lezer, deze opgaven en deze labels. De vooraf gestelde eis dat beide lezers een aantoonbaar voordeel moesten behalen is niet gehaald.

## Hielp de router bij de betere lezer?

We hebben de Qwen-proef na de eerste uitkomst herhaald met de gewone Granite-pogingen. Ook dan hielp groeperen per onderdeel, met 13 herstelgevallen tegenover 1 bij groeperen per bron. De relevante vergelijking voor de router is dus **17 tegenover 13**. Op tien opgaven won gerichte routering en op zes verloor ze. Dat verschil is onzeker (p = 0,454). De totale nauwkeurigheid in de eerste volgorde was 83 tegenover 81 van de 96 (p = 0,688). Met de eerdere berekeningen meegerekend kostten de strikte controles 128,45 en 128,06 actieve seconden.

## Vijf controleerbare voorbeelden binnen één Granite-model

| Opgave | Eerste poging | Tweede poging | Goede combinatie | Totaal na weghalen van bron 1 / 2 |
|---|---|---|---|---|
| confirm-02 | 41 + 41 = 82 | 31 + 51 = 82 | 41 + 51 = 92 | 82 / 82 |
| confirm-39 | 25 + 49 = 74 | 35 + 41 = 76 | 25 + 41 = 66 | 76 / 74 |
| confirm-45 | 53 + 41 = 94 | 61 + 35 = 96 | 53 + 35 = 88 | 70 / 94 |
| confirm-61 | 53 + 12 = 65 | 67 + 22 = 89 | 53 + 22 = 75 | 89 / 65 |
| confirm-68 | 38 + 47 = 85 | 52 + 41 = 93 | 38 + 41 = 79 | 93 / 85 |

In een zesde geval, confirm-17, ging het fout toen alleen een afleider veranderde. Die uitkomst hoort bij de zes primaire successen en valt af bij de verdergaande controle. De getallen staan in de [meetgegevens](../results/confirmation.json).

## Waarom we de antwoorden opnieuw hebben uitgelezen

Soms telde een kandidaat zijn eigen getallen op tot een driecijferig antwoord, terwijl onze meetmethode na twee cijfers stopte. We herhaalden alle 384 kandidaatberekeningen met identieke voorspelde cijfers, prompts en expertkeuzes. Alle 107 afgekapte sommen eindigden bij doorschrijven op de juiste som van de eigen voorspellingen. De oorspronkelijke opgave bleef dan fout beantwoord.

Deze controle achteraf vergroot het aantal geldige herstelgevallen van 6 naar 20 met gerichte routering en van 7 naar 21 met gewone routering. De lezer kreeg exact dezelfde tussenresultaten. De oorspronkelijk vastgelegde primaire toets blijft leidend. Het meetprobleem is juist een van de belangrijkste bevindingen.

## Kosten, uitvoering en bewijsgrenzen

Beide indelingen kostten voor de strikte Granite-vergelijking ieder 576 toegerekende aanroepen, 42.048 invoerposities en 22.656 uitvoerposities. De actieve tijd bedroeg 146,21 en 146,22 seconden. Voor de twee Qwen-lezingen waren het elk 384 aanroepen boven op dezelfde kandidaatberekeningen, 31.104 invoerposities en 11.904 uitvoerposities. Dat kostte 77,95 en 78,19 seconden. In de nieuwe routerproef wisselde de expertsamenstelling bij 9.172 van de 9.216 gerichte laagkeuzes. Meer aanroepen verklaren het verschil tussen de indelingen dus niet. De langere vervolgmetingen zijn apart geboekt.

In totaal omvatten de studies van deze dag 22.240 aanroepen inclusief controles en herhalingen. De opgetelde actieve tijd was ongeveer 94 minuten, exclusief laden, technische controles, onderbroken werk en rustpauzes. De extra infrastructuurkosten waren €0.

Een Codex Cloud-taak kreeg geen verifieerbare startbevestiging. Parallelle AI-agents deden literatuuronderzoek, kritiek en herberekeningen. De modelmetingen draaiden lokaal, één proces tegelijk, met lage prioriteit, rustpauzes en automatische onderbreking bij drukte. Er waren geen betaalde diensten en geen GitHub Actions. De oudere fase 2A blijft onvolledig en telt niet mee. De code en de tweede implementatie controleren dezelfde meetgegevens. Er is geen externe menselijke replicatie of peerreview uitgevoerd.

**Kleinste beslissende vervolg.** Laat bij nieuwe opgaven de lange en korte berekening even vaak de betrouwbare bron zijn. Verberg het betrouwbaarheidslabel, geef beide lezers hetzelfde controleerbare bewijs en vergelijk met een simpele selectieregel. Zolang een vaste aanwijzing alle antwoorden prijsgeeft, is een claim over zelfstandig redeneren te sterk.
