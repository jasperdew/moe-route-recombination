# Kunnen drie foute antwoorden samen één goed antwoord opleveren?

**Soms verschijnt er een goed antwoord, maar we hebben geen overtuigend bewijs dat het model de twee benodigde delen betrouwbaar samenvoegt.** Bij deze kleine modellen verklaart de aanwezigheid van een volledig goed voorstel veel van het schijnbare voordeel.

We hebben 384 nieuwe opgaven gemaakt, gelijk verdeeld over logica, planning en het opzoeken van gegevens in twee registers. Elke oplossing bestaat uit twee cijfers. De modellen krijgen geen aanwijzing welke bron betrouwbaar is. Ze zien de oorspronkelijke vraag wel en kunnen dus ook opnieuw rekenen of opzoeken.

## Waar kwamen de acht extra goede antwoorden vandaan?

We lieten Granite drie antwoorden geven. Bij twee daarvan veranderden we welke interne experts de cijfers voorspelden. Daarna kreeg het model de voorstellen te zien of kreeg het op precies dezelfde plaatsen nullen te zien. In beide gevallen tellen alle vier de modelaanroepen mee.

| Wat stond er in de drie voorstellen? | Opgaven | Voorstellen zichtbaar | Afgeschermd | Verschil |
|---|---:|---:|---:|---:|
| De hele oplossing was al aanwezig | 54 | 21 | 9 | +12 |
| Beide juiste delen waren er, verdeeld over foute antwoorden | 30 | 3 | 0 | +3 |
| Minstens één juist deel ontbrak in zijn kolom | 300 | 3 | 10 | −7 |
| **Totaal** | **384** | **27** | **19** | **+8** |

Het verschil is 2,1 procentpunt. Het conservatieve 95%-interval loopt van −2,9 tot +7,0 procentpunt. Daarmee is er in deze proef geen overtuigend bewijs van verbetering. De vooraf gekozen winst van tien procentpunt valt buiten dit interval. Wanneer alle drie de antwoorden fout waren, gaf tonen zes goede antwoorden en afschermen tien.

De ingreep werkte technisch. Bij 36.698 van 36.864 gecontroleerde posities veranderde de groep experts die het werk uitvoerde. Met gewone routering lukten 23 opgaven, met gewijzigde routering 27 en met varianten in de presentatie van de vraag 29. De onzekerheid is te groot om hieruit een voordeel van routering af te leiden. Beide hoofdvarianten kostten ongeveer 350 seconden actief modelwerk en precies evenveel invoer- en uitvoerposities.

## Waarom drie treffers nog geen bewijs zijn

Neem de opgave over twee kamers. De drie antwoorden waren 12, 24 en 49. Het goede paar was 29. Het model gaf inderdaad 29. Liet je 24 of 49 weg, dan mislukte het. Liet je 12 weg, dan bleef het goed. Dat lijkt een sterk voorbeeld. Maar bij omgekeerde volgorde gaf het model 49. Ook bij twee wijzigingen in de vraag volgde het model de juiste nieuwe antwoorden niet.

Alle drie de treffers bij verspreide informatie verdwenen zodra we de volgorde omdraaiden. Twee van de drie zouden een test met alleen het weghalen van bronnen hebben doorstaan. Een aanvullende berekening achteraf laat zien dat willekeurig een cijfer uit elke kolom kiezen op deze 30 opgaven gemiddeld 4,4 treffers oplevert.

## Wat de andere modellen laten zien

Qwen gaf met eigen voorstellen 69 goede antwoorden tegen 46 met afgeschermde voorstellen. Bij alle 69 stond het hele antwoord al tussen de voorstellen. De netto vooruitgang kwam volledig uit het opzoeken van gegevens. Eenvoudig stemmen per onderdeel gaf 83 goede antwoorden met één modelaanroep minder. Kreeg Qwen de gestuurde voorstellen van Granite te zien, dan zakte de score naar 20. Dit zijn aanvullende vergelijkingen op dezelfde vragen.

Het tweede MoE-model, MiniMind, veranderde aantoonbaar van experts maar kon slechts 2 van 24 eenvoudige cijferparen goed kopiëren. De grens lag vooraf op 18. Deze meting telt alleen als technische controle. We hebben dus geen overtuigende herhaling met een tweede bekwaam MoE-model.

Ook de [heranalyse van 630 eerdere rekenvragen](../natural/README.md) maant tot voorzichtigheid. Bij 15 van de 17 geslaagde pogingen na drie fouten kwam het juiste getal al ergens in de notities voor. Dit is een controle achteraf. Een getal kan daar ook toevallig staan.

## Kunnen de modellen een aangewezen deel wel overnemen?

In een extra proef zonder rekenwerk kopieerden Granite en Qwen 24 van 24 losse cijferparen goed. Bij drie getallen per rij vroegen we bijvoorbeeld om het derde getal van A en het eerste van B. Daarna wisselden we die aanwijzingen om. Granite deed beide opdrachten goed bij 2 van 24 opgaven en Qwen bij geen enkele. Toen elk getal drie keer in zijn eigen rij stond, gaf Granite steeds het eerste cijfer tweemaal terug. Dit beperkt de conclusie. De manier waarop de modellen de invoer lezen kan de proef al doen mislukken.

Eén gewone, korte poging leverde Granite 26 en Qwen 71 goede antwoorden op. De eerste poging heeft een andere toevalsinstelling en minder tekst dan de vierde. Dit is een praktische vergelijking achteraf. Ze geeft geen reden om voor deze aanpak extra rekenkracht in te kopen.

## Publicatiewaarde

De interessante uitkomst is de manier waarop een positieve totaalscore kan verhullen dat het model na drie fouten juist minder goed presteert. De proef laat ook zien waarom je naast het weghalen van bronnen de volgorde en de vraag moet veranderen. Dit is een bruikbaar methodologisch werkdocument. Het bewijst geen algemene grens aan redeneren door AI. De taken zijn kort, de modellen klein en de 30 relevante gevallen laten ruimte voor zeldzame effecten.

[Artikel](Blind-recombination.pdf) · [Volledige tabellen](BLIND-TABLES.md) · [Onderzoeksopzet](../blind/PROTOCOL.md) · [Herhalen en controleren](REPRODUCE-BLIND.md) · [Literatuur](BLIND-LITERATURE.md)
