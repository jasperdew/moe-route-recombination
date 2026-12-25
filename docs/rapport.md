# Kunnen drie foute oplossingen samen één goed antwoord opleveren?

**H1 · Onbeslist.** Na drie geldig foute antwoorden hielpen de notities bij 6 vragen en schaadden ze bij 10 van de 343. De geschatte winst is −1,17 procentpunt. Een voordeel van vijf procentpunt is in deze opzet onwaarschijnlijk.

**H2 · Geen aangetoonde meerwaarde van routervariatie.** Het model maakte minder vaak tweemaal dezelfde fout. Uiteindelijk loste het met routervariatie 31 van 420 vragen op, met gewone sampling en dezelfde synthese 33. De gevarieerde keten kostte gemiddeld 4,95% meer tijd.

**H3 · Spontane combinatie van deeloplossingen niet aangetoond.** Bij alle zes herstelde vragen waren de twee nieuwe feitregels letterlijk gelijk aan die van de eerst getoonde bron. Met kunstmatig verdeelde informatie kon hetzelfde model wél beide bronnen nodig hebben.

## Het sterkste tegenbewijs

Bij een juiste uitkomst na drie fouten is de verleiding groot om die uitkomst toe te schrijven aan samenwerking. De onafhankelijke vierde poging laat zien wat er zonder samenwerking was gebeurd. Op precies dezelfde vragen en met dezelfde vierde seed lukte het vaker zonder notities.

| Uitkomst bij drie geldige fouten | Fresh fout | Fresh juist | Samen |
|---|---:|---:|---:|
| Synthese fout of ongeldig | 327 | 10 | 337 |
| Synthese juist | 6 | 0 | 6 |
| Samen | 333 | 10 | 343 |

Synthese gaf 1,75% goed en Fresh 2,92%. De gepaarde 95%-bootstrap met 10.000 trekkingen per vraagfamilie geeft voor het verschil [−3,50, +1,17] pp. Exact tweezijdig McNemar geeft p = 0,4545. Slechts 16 paren verschilden, minder dan de vooraf vereiste 20. Ook het ruimere, simultane Clopper–Pearson-interval [−5,12, +2,84] pp bevat nul. Het sluit de beoogde +5 pp uit onder de aanname van onafhankelijke, gelijk verdeelde vragen. Kleinere voordelen en schade blijven mogelijk. Op alle 420 vragen komt het nettoverschil uit de WWW-groep overeen met −4/420, of −0,95 pp.

De zes goede antwoorden zijn geen optelsom van zes onafhankelijke bewijzen van samenwerking. Bij vijf stond het juiste getal al ergens in de aangeboden regels. Dat kan toeval zijn. Bij drie stond er een expliciete berekening die het eindantwoord al gaf. De vooraf bepaalde filter verwijdert alleen het **eigen voorgestelde eindgetal** van de kandidaat. Als een kandidaat 18 uitrekent en toch 2 rapporteert, kan het juiste getal dus zichtbaar blijven.

Een eerdere [Qwen3-4B-studie, tabel 1 en bijlagen F, H en M](https://arxiv.org/html/2608.18379v2) vond bij vier foute kandidaten een achterstand van 12,3 pp. Herberekening van de gepubliceerde verschillen gaf −12,27 pp over 55 vragen. Ons resultaat heeft dezelfde richting, met een ander model, een andere taak, kortere notities en veel minder correcte antwoorden. In [Beyond Consensus, tabellen 37–38](https://arxiv.org/html/2605.29116v1) zat de duidelijke winst bij betwiste vragen. Slechts 29 van onze 343 WWW-vragen hadden driemaal hetzelfde foute getal. [De literatuurmatrix](bronnen.md) geeft de afbakening en de controles uit latere publicaties.

![Gepaarde effecten met intervallen](effecten.png)

## Wat dezelfde rekentijd opleverde

Elke productieketen in de tabel telt vier modelaanroepen, zonder hergebruik van berekende prefixen. De laatste kolom telt juiste antwoorden per 1.000 seconden op basis van gemeten seriële tijden. De vragen verschillen in moeilijkheid. Dit is een beschrijvende kostenmaat op dezelfde set.

| Methode | Goed op 420 | In / uit in tokens | Gem. tijd | p50 / p95 | Goed per 1.000 s |
|---|---:|---:|---:|---:|---:|
| Gewoon, dan synthese | 33 (7,86%) | 712 / 190 | 5,90 s | 5,74 / 8,33 s | 13,33 |
| Routervariatie, dan synthese | 31 (7,38%) | 712 / 195 | 6,19 s | 5,91 / 8,79 s | 11,93 |
| Methodeprompts, dan synthese | 24 (5,71%) | 731 / 188 | 5,94 s | 5,80 / 8,66 s | 9,62 |
| Vier gewone pogingen en stemming | 32 (7,62%) | 578 / 191 | 5,61 s | 5,47 / 7,86 s | 13,57 |

R tegen O gaf 13 winsten en 15 verliezen, −0,48 pp [−3,10, +1,90]. Op de 323 gezamenlijke WWW-vragen waren het 4 tegen 5 juiste antwoorden. Tegen de promptcontrole was het verschil over alles +1,67 pp [−1,19, +4,52] en op de 315 gezamenlijke WWW-vragen 4 tegen 3 juist. Met een deadline van zes seconden per vraag, waarbij te laat als fout telt, scoorden R, O, P en viermaal stemmen respectievelijk 15, 18, 14 en 20. Bij acht seconden waren het 28, 31, 23 en 31. Er is geen reden de technische ingreep voor deze taak te verkiezen.

Voor H1 leverde één losse Fresh over alle vragen 20/420 in 1,46 s per vraag, tegenover 31/420 voor de complete R-keten. Dat verschil vermengt informatie en kosten. Binnen WWW bedroeg de volledige tijd met drie pogingen plus Fresh 5,89 s en met synthese 6,12 s. Een vierde poging met exact evenveel invoertokens als synthese, gevuld met x-tekens, leverde 8/343 in 6,13 s. Eén willekeurige bron gaf 5, alle eindantwoorden zonder werk 1, volledige voorstellen 0, de filter op eigen getal 8 en alleen rekenkundig geverifieerde regels 9. De niet-informatieve tekst kan zelf hinderen. De resultaten geven geen consistent voordeel boven een nieuwe poging. Alle secundaire contrasten zijn verkennend.

## Waar diversiteit verloren gaat

De router koos daadwerkelijk andere experts. Bij dezelfde acht vervolgposities, twee interventies en 24 lagen veranderden 380 van 384 keuzes tegenover de normale top acht op de eigen lokale invoer. Tegen de ongewijzigde volledige uitvoering was gemiddeld 71,94% van de expertset gelijk. Het maximale absolute verschil in volgende-tokenlogits bedroeg 4,76 en 6,52. Bij uitgeschakelde ingreep waren expert-ID's, logits en greedy-uitvoer identiek binnen de backend. Een aparte tijdproef met 20 afgewisselde paren op 32 vaste tokens gaf 18,2% extra decodetijd tijdens variatie. In de volledige keten zijn slechts twee van vier pogingen gevarieerd.

R gaf op 159 vragen een herhaald fout getal tegen 206 bij O. Zelfs waar alle zes kandidaatposities geldig waren, waren dat 152 tegen 191 op 385 vragen. De kans op ten minste één juist antwoord steeg nauwelijks, van 50 naar 53 vragen. Van die 53 behield synthese er 24 en verloor er 29. Op diezelfde 53 loste Fresh er 9 op. Daar zit de verklaring voor het gunstiger totaalbeeld bij synthese. Zonder correcte kandidaat, inclusief ongeldige uitkomsten, was het 7 tegen 11 op 367. Het extra herstel met een ongeldige kandidaat lukte ook zonder notities.

De automatische methode-indeling vond op 168 R-vragen en 147 O-vragen minstens twee herkenbare methodetypen. Slechts op 2 respectievelijk 4 vragen hadden twee typen een juist eindgetal. Het gaat om tekstkenmerken. In een geblindeerde Codex-beoordeling van 30 pilotteksten kwamen 25 labels overeen met de heuristiek. Acht teksten hadden voor Codex geen duidelijke methode. Dit is geen menselijke validatie van de afleidingen.

## Wat de bronnen afzonderlijk doen

Op de twaalf technische sommen leverde geen enkel geldig fout drietal de vereiste verdeling van correcte deelwaarden over verschillende routes zonder dat één route beide al had. De mechanistische subgroep is dus leeg. Dat is een beperking van de proef. In een aparte controle met twaalf optellingen waren de aantallen alleen in de notities beschikbaar. Met beide aantallen waren er zes juiste antwoorden, met alleen links één, met alleen rechts nul, met twee maskers nul en zonder notities één. Alle zes successen met beide aantallen verdwenen bij elke weglating. De vier notitievarianten waren even lang in tokens. Dat bewijst dat de opzet informatiegebruik kan detecteren bij bewust verdeelde gegevens. Er is maar één opgavesjabloon en deze informatie kwam niet uit fout redenerende routes.

Na de toets zijn **alle zes** juiste WWW-syntheses opnieuw gegenereerd met alle zeven niet-lege broncombinaties en zes opgevulde varianten. De volledige antwoorden kwamen zesmaal token voor token overeen. Bij vier van zes volstond minstens één bron zonder opvulling, bij vijf minstens één met neutrale opvulling tot de oorspronkelijke invoerlengte. Samen dekken die varianten alle zes. Dit is een zoekactie achteraf met meerdere kansen. Het maakt een sterke claim dat meerdere bronnen noodzakelijk waren onhoudbaar, maar identificeert het werkelijke interne proces niet. [Alle verwijderingsproeven](ablatie.md) staan apart van de toets.

## Vijf controleerbare voorbeelden

De ID's zijn nulgebaseerde rijen van GSM8K main test. De links openen de volledige invoer, tokens en uitkomsten. De voorbeelden illustreren verschillende verklaringen. De percentages hierboven gebruiken alle vragen.

| Vraag | Eindgetallen R1 / R2 / R3 | Synthese / Fresh | Controle |
|---|---|---|---|
| 168 · geld van Jimmy | 2 / 2 / 2 | **18** / 2 | De eerste bron vermeldde 2 × 8 + 2 = 18 al. Alleen die bron met opvulling gaf ook 18. |
| 365 · kinderen in het park | 18,25 / 6 / 24 | **18** / 6 | De eerste bron berekende 6 + 2 × 6 = 18 en gaf daarna een afwijkende FINAL. Eén bron volstond. |
| 225 · bus en auto | 1 / 4,5 / 5,5 | **9** / 12 | R2 gaf de complete som 6 + 3 = 9 en schreef vervolgens 4,5. Alleen R2 gaf ook 9. |
| 234 · tomaten | 7 / 24 / 14 | **21** / 3 | De correcte berekening is (6 + 3) × 7 / 3. Geen los voorstel vermeldde 21. Alleen R3 met opvulling gaf ook 21, met de onjuiste regels “1 = 7” en “2 = 14”. Juist getal, onbetrouwbare afleiding. |
| 190 · perziken | 120 / 120 / 180 | 120 / **360** | R2 vond 120 per uur en R3 vond 180 minuten. Synthese bleef bij het uurtotaal. Fresh vond 3 × 60 × 2 = 360. |

## Reikwijdte en beperkingen

Onderzoek op 24–25 december 2026 met één bevroren IBM Granite 3.1 1B-A400M Instruct. Lokale M1 Pro van 32 GiB, geen externe upload of betaalde infrastructuur. De cloudoptie kon binnen deze chat niet kosteloos worden bevestigd. Een FP32-proef werd na één technische vraag afgebroken wegens geheugendruk. Het vaste hoofdexperiment gebruikte 8-bit expertmatrices met FP16 voor de andere gewichten. De negen gecontroleerde top-1-tokenkeuzes kwamen overeen met FP32, de logits weken maximaal 0,79 af. Binnen de compacte variant was de nulcontrole exact. De toets vergde 8.400 aanroepen in 3 uur en 32 minuten, met 2,28 GB piek volgens MLX en 1,39 seconde laadtijd. De overige pilot-, controle- en ontwikkelmetingen komen daar bovenop. Het project nam circa 4 GB in beslag.

De synthetische proef, 60 pilotvragen, 150 ontwikkelvragen en 420 toetsvragen zijn apart gehouden. De beslisregel en keuze voor 420 zijn [vooraf vastgelegd](../research/besluit.md). De sturing behield vijf van acht experts en varieerde drie zonder teruglegging binnen 32, alleen na prefill op de eerste 96 gegenereerde invoerposities. Alle vierde aanroepen gebruikten de normale router, lege cache en dezelfde aparte seed. Van de 1.260 R-kandidaten waren er 1.232 geldig, 69 juist. Het afgedwongen schema met twee feiten en een numerieke FINAL kan een voorgenomen uitdrukking bij het eerste getal beëindigen. Dat verklaart mogelijk een deel van de lage accuratesse en het schijnherstel. De conclusie betreft precies deze backend, taak, seed en uitvoervorm. Geen uitspraak over grotere reasoning-MoE's, geen onafhankelijke replicatie, geen menselijke audit. Geen training of adaptieve vertakking uitgevoerd omdat de vereiste winst uitbleef.

## Kleinste zinvolle vervolg

Test eerst een **nieuwe mechanistische serie** met verschillende opgavesjablonen, ruimte voor een volledige berekening vóór FINAL en een afzonderlijk numeriek antwoordveld. Zoek op ontwikkeling een moeilijkheid waarbij de routes elk geregeld één deel goed hebben. Leg daarna een nieuwe onafhankelijke serie vast en vergelijk bij iedere vraag alle bronnen met afzonderlijke verwijdering, lengtecontrole, permutatie van de bronvolgorde en Fresh. Laat het model ook reageren op een gecontroleerde verandering van één deelwaarde. Een voorspelbare verandering van de uitkomst is sterker bewijs voor gebruik dan alleen een juiste eindscore.

Meer van dezelfde toets zou het mechanisme niet oplossen. Bij 16 discordante paren op 343 zijn circa 429 WWW-vragen nodig om er gemiddeld 20 te krijgen. Het rekenkundige tekort is circa 106 oorspronkelijke vragen of 54 minuten bij het gemeten tempo. Achteraf bijplussen zou de stopregel schenden. Een volledig nieuwe reeks met deze verwachte frequentie vergt circa 526 vragen en 4,4 uur om gemiddeld 20 discordanten te zien. Dat is geen powergarantie. Voor een winst van vijf procentpunt is de huidige conservatieve bovengrens al lager dan de doelwaarde.
