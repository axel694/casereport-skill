# Lärdomar (problem → orsak → lösning)

Läs före varje körning (steg 0). Lägg till en rad direkt när något fastnar eller löses. Lärdomar som förekommit två gånger flyttas till `fallgropar.md` eller arbetsflödet. Håll listan kort och allmän (inga personuppgifter).

Format: **Problem** · orsak · lösning · status (införd i: skript / fallgropar / steg / bara anteckning).

## Hämtning och källor
- **Pressmeddelanden hittades inte** · bilagan hette `exhibit991…`, inte `ex99…` · regexen i `edgar_fetch.py` accepterar nu `ex(hibit)?[-_]?99` · införd i skript.
- **Pressmeddelanden saknas för senaste kvartalen** · bilagan hette `…xearningsre.htm` (varken ex99 eller exhibit99) · `edgar_fetch.py` provar nu 1) ex99-namn, 2) namn med earnings/press/release/results, 3) största övriga htm-filen · införd i skript (testad på ett bolag, 12 av 12 pr hittade).
- **Äldre 10-K saknas (bolaget bytt moderbolag/CIK)** · SEC lagrar föregångaren under annan CIK · `history_fetch.py --extra-cik CIK` hämtar dem som `10-K_cik…` · införd i skript.
- **Bara 5 av 10 årsrapporter finns** · bolaget nylistat · säg det i faktabasen och använd XBRL-serien för resten · anteckning.
- **Tidsserier i XBRL blandar total och fortsättande verksamhet** (efter avyttring/omklassning) · senaste 10-K omräknar bara jämförelseåren · använd segmentnoterna eller omräknade pressmeddelanden och märk basen per år · fallgropar #7.
- **Nettoresultat saknas i XBRL för enskilda år** · bolaget använder taggen `ProfitLoss` · prova flera taggar (`NetIncomeLoss`, `ProfitLoss`, `NetIncomeLossAvailableToCommonStockholdersBasic`) · anteckning.
- **Aktieantal före/efter split är inte jämförbara i XBRL** · split justeras inte bakåt i äldre rapporter · dividera inte serier över splitten utan justering · anteckning.
- **Bolaget slutar redovisa ett mått** (t.ex. justerad EBITDA i ett senare pressmeddelande) · byte av nyckeltal · använd bolagets senast guidade marginal som märkt uppskattning och skriv att måttet utgått · fallgropar.
- **Händelser efter senaste 10-Q** (emissioner, lån, avtal) missas · de ligger bara i 8-K · lista alla 8-K sedan 10-Q via `submissions`-JSON och läs punkterna 1.01, 2.03, 5.02 · steg 2.
- **Sekundär datafeed skiljer sig från bolagets siffror** (aktieantal, EV, EBITDA) · annan definition eller äldre datum · räkna själv ur bolagets filing och förklara skillnaden i faktabasen · fallgropar #2, #4.
- **Motsägelser mellan två års 10-K** (samma uppgift olika) · tryckfel eller omklassning · använd en konsekvent källa och flagga det · fallgropar #19.

## Läsa filings
- **Sökträffar i inline-XBRL-huvudet** (tusentals taggar) bråkar med textsökning · huvudet ligger före själva dokumentet; rubrikfraser varierar i versaler/format · `ctx.py` skär nu bort allt före "UNITED STATES SECURITIES AND EXCHANGE COMMISSION" (skiftlägesokänsligt) · införd i skript.
- **Tal i SEC-text har mellanslag** (`$ 3,053`, `$ 29 billion`, ord klyvs som `m illion`) · konverteringen från HTML · sök på kortare delsträngar eller normalisera blanksteg · anteckning.
- **Procentrader i 10-K har etiketter i annan ordning än tabellen** · textutdragets kolumnordning · räkna procent själv ur beloppen och jämför med meningen i texten · anteckning.
- **Viktigaste risker står i 10-Q:s "Recent developments" och noter, inte i 10-K** (t.ex. garantier, finansieringsplattformar, kundkonvertibler) · nya åtaganden dyker upp mellan årsrapporterna · läs 10-Q:s noter om åtaganden, garantier och kundkoncentration alltid · steg 2.
- **Orderåtaganden (RPO) kan hoppa** · ett enskilt långtidskontrakt · läs definition och hur stor del som intäktsförs inom 12 månader innan den används som "backlog" · fallgropar #17.

## Modell och värdering
- **Reverse DCF löser inte ut någon CAGR** (kapitalintensivt/vinstlöst bolag, hög EV mot låg EBITDA) · sökgränsen nås · skriptet säger nu "ovan sökgränsen"; komplettera med IRR-tabell (`kansl_irr_cagr`) och tillväxtcapex (`capex_pct_tillvaxt`), marginalramp (`ar_marginal`) · införd i skript och referens.
- **Trailing EV/EBITDA meningslös** (EBITDA ≈ 0) · värdera på uppskattad framtida EBITDA och visa EV/intäkt · fallgropar #8.
- **Egna räknefel i texten** (jämförde 7,5 % med statsräntan åt fel håll, fel år-5-intäkt, fel tabellvärde) · värden skrevs för hand · hämta alla tal i text ur modellen/JSON via kod och kontrollräkna jämförelser ("högre/lägre än") · steg 9.
- **Slutsatser skrevs före beräkningen** · mönstertexten hann före reverse DCF · skriv slutsatser först efter att modellen körts; uppdatera `monster.md` i efterhand · steg 10.
- **Scenarier utan finansieringsbehov blir missvisande för kapitalintensiva bolag** · kassaunderskott ger utspädning · täck underskott med nya aktier till dagens kurs så att utspädningen syns · fallgropar #24.
- **Backstops, garantier och kundkonvertibler** ingår inte i nettoskulden · villkorliga åtaganden · redovisa som egen riskpost och i pre-mortem, och jämför beloppet med nettoskuld och börsvärde · fallgropar.

## Bygge och granskning
- **Tabeller flöt ut över varandra** · tomma celler får standardstorlek 18 pt · ersätt tom cell med ett hårt blanksteg (finns i `pptlib.py`) · införd i bibliotek.
- **Tjocka tabellramar i pptx** · tabellstilen · stil-id `{2D5ABB26-0587-4C30-8999-92F81FD0307C}` (ingen stil/inga linjer) · införd i bibliotek.
- **Kan inte rendera hela decket** (inget LibreOffice, PowerPoint-export hänger) · Quick Look visar bara första sliden · `scripts/rendera.py` gör en kopia per slide och tar miniatyr med `qlmanage -t` · införd i verktyg.
- **Text passar inte i rutor** · ingen rendering i förväg · `pptlib.py` har en enkel passningskontroll (uppskattad höjd mot ruta) som körs vid bygget · införd i bibliotek.
- **Fel i diagramtext/etiketter syns inte i förhandsvisning** · Quick Look ritar diagram ofullständigt · kontrollera diagramdata via koden, inte bilden · anteckning.
- **Faktagranskning gjordes för sent** · siffror skrevs in innan de verifierats · skripta kontrollen: lista alla nyckeltal som söksträngar mot källfilerna (`granska.py`-mönster: 40–65 kontroller) plus omräkning av summor och framåtkörning av modellen · steg 9.
- **Samma sak sägs i flera filer** (slides, rapport, notering) · manuell kopiering · allt som är ett tal kommer ur en gemensam `modell.py` · steg 6.

## Miljö och verktyg (macOS)
- **`timeout` finns inte** i zsh på macOS · använd `perl -e 'alarm N; exec @ARGV'` eller kör i bakgrunden · anteckning.
- **`sed -i` kräver `-i ''`** på macOS · använd `python3 -c`/Edit-verktyget för ersättningar · anteckning.
- **zsh tolkar `=====` i `echo`** som kommando · citera strängen · anteckning.
- **`/tmp` rensas mellan sessioner** (venv och hjälpfiler försvinner) · återskapa venv enligt steg 0, och lägg återanvändbara hjälpfiler i skillets `scripts/` i stället för i scratch · införd (hjälpbibliotek i `scripts/`).
- **Rtk/bash-wrappers ger tom utskrift för vissa sökningar** · använd Python för mönstersökning i filer · anteckning.
- **Sökning i stora eller molnsynkade mappar tar lång tid** · sök bara i angivna mappar, aldrig rekursivt över hela användarmappen · anteckning.

## Process
- **Samma uppställning byggdes om från noll för varje bolag** · hjälpkod låg i förra bolagets mapp · `pptlib.py`, `docxlib.py`, `rendera.py` ligger nu i `scripts/`; bygg bolagets `bygg_pptx.py`/`bygg_docx.py`/`modell.py` ovanpå dem · införd.
- **Bolag som inte passar mallen** (förlustbolag, kapitalintensiva, förvärvsdrivna, konglomerat) · mallen antar lönsamhet och EBITDA · se referensen "Kapitalintensiva bolag och bolag utan vinst"; för förvärvsdrivna bolag: redovisa alla affärer med pris, finansiering, intäktsbidrag och avyttringar (`rapportstruktur.md`, avsnitt 7) · införd.
- **Kontraktsdatum och leveransplan skrevs från minnet/fel pressmeddelande** (ett avtal daterades fel och en anläggning fick fel etikett) · ta datum, MW och leveransplan ur senaste 10-Q/10-K (avsnitt om avtal), inte ur ett äldre pr; granska.py ska söka datumsträngen i just den filen · införd som kontroll i granska-mönstret.
- **Bolag med orealiserade hedgar (kraft, råvaror)** · GAAP-intäkt och nettoresultat svänger av mark-to-market · använd bolagets justerade EBITDA och kontraktsintäkt, räkna preferensaktier och forward-åtaganden som skuld i EV, och visa båda måtten · anteckning.
- **Bolag yngre än tio år** · history_fetch ger färre år · skriv "åtta år" i rubrik och text i stället för att fylla med tomma år · anteckning.


## FICO (2026-10)
- **Quick Look hänger** (rendera.py) · qlmanage ger inget svar · kontrollera layout med `kontrollera_leverans.py` (bounding boxes, fit-check) och öppna filen i PowerPoint · införd i skript.
- **Punktdecimaler i svensk text** (21.367) · f-strängar med `:.3f` · använd `fmt(v, d)` överallt; `kontrollera_leverans.py` söker efter dem · införd i skript.
- **Egna räknefel i mönstertext** (3-års-CAGR, återköpssumma, tillväxtår) · skrevs för hand före modellen · hämta alla tal ur modellen; skriv mönster efter modellkörning · steg 10 (upprepning, nu regel).
- **Diagramunderlag saknas i rapporten** · slides hade diagram vars värden inte stod i texten · lägg bilaga med diagramunderlag (bilaga F) · införd i steg 9g.
- **Stackade diagram** saknades i pptlib · lagt till `kind="stack"` · införd.
- **TradingView-appen gavs bara läsbehörighet** (computer use tier read) · går inte att klicka eller skrolla · be användaren visa Forecast-sidan eller använd hens skärmbild; `app_screenshot` visar bara bilden, så spara filen från användarens bild · anteckning (steg 2c).

## Utländsk emittent (Grab, 2026-10)
- **Bolag med 20-F/6-K i stället för 10-K/10-Q/8-K** (andra gången: Borr 2026-11) · edgar_fetch.py/history_fetch.py stöder inte formen · `scripts/fpi_fetch.py TICKER källor --years 9 --sixk 140` hämtar 20-F och alla ex99-bilagor ur 6-K (hoppar över XBRL-visarsidor R*.htm och avtal); årsserier via companyfacts (US GAAP-bolag har us-gaap-taggar) · införd i skript.
- **Justerad FCF definierades om mellan rapporter** (Q3 2024: 138 mot 149 ett år senare) · jämför alltid jämförelsetal i senaste rapporten, inte den ursprungliga · fallgrop.
- **Kundinlåning i digitalbanker** ligger i bolagets 'net cash liquidity' · visa EV både på bolagets mått och med inlåningen avdragen från nettokassan (märk som min uppskattning).

## Borr Drilling (2026-11)
- **6-K-tabeller spricker över rader** (varje cell på egen rad, minus som "(x | )") · HTML-konvertering · normalisera: slå ihop rader och kollapsa "|" innan regex; MD&A-tabellen ger kvartal + föregående kvartal · anteckning.
- **EV per rigg högre än affärspriser** · kapitalintensiva bolag med tillgångar som byter ägare · jämför alltid EV per tillgång med årets transaktioner, inte bara med nybyggnadspris · anteckning (kandidat till fallgrop).
- **Låg historisk beta för högt belånat bolag** (1,05 vid 70 % skuld) · kort/volatil serie · visa reverse DCF även vid WACC nära obligationsräntan + premie och skriv reservationen · anteckning.
- **TradingView-skärmbild ej tagen** när användaren bad om bara dokumentet · tidsprioritering · använd daterade sekundära kursmål i 10a och skriv att bilden saknas · anteckning.

## Paketeringsbolag i investeringsvåg (2026-11)
- **Reverse DCF skrev "ovan sökgränsen" fast kursen var rimlig** · `capex_pct_tillvaxt` sattes så högt att varje ny intäktsdollar förstörde värde, och lösaren antar att värdet stiger med tillväxten · kör grundfallet med historisk capex i procent av omsättningen och lägg nuvärdet av ett beslutat investeringsprogram (utöver normal nivå, efter stöd) till EV i en andra körning · anteckning (kandidat till skriptändring: varna när värdet faller med tillväxten).
- **Kundförskott (kontraktsskulder) utanför nettoskulden** · kunder betalar i förväg för kapacitet och intäkten bokas senare utan kassa · visa EV och scenariovärden både med och utan avdrag för återstående förskott, och läs noten om hur de intäktsförs · fallgropar #41.
- **Kvartalsutdrag föll på fjärdekvartalsrapporterna** · tabellen har andra kolumner (helår) · ankra regex på första raden med fyrsiffrig omsättning i stället för rubriken · anteckning.
- **Insynsförsäljning dubbelräknades** · samma blockaffär anmäls av två personer i Form 4 · summera per affär (datum, antal, kurs), inte per anmälan · anteckning.
- **Långsiktiga mål låg i en 8-K punkt 7.01 från en kapitalmarknadsdag, sju månader gammal** · steg 2 läser bara 8-K efter senaste 10-Q · lista alla 8-K de senaste tolv månaderna och läs bilagor till 7.01 · steg 2 (tillagt).
- **Uppgifter om grundår och notering skrevs ur minnet** · stod inte i hämtade rapporter · fångat i egen kontroll: sök varje historikuppgift i 10-K innan den skrivs, annars skriv att den inte hämtats · anteckning.

## Utrustningsbolag nära toppvinst, bara chattsvar (2026-11)
- **Användaren ville bara ha svar i chatten** · svaret på steg 0-frågan var "inga dokument" · kör steg 1–6 och 9 som vanligt (källor, modell i `bygg/modell.py`, skriptad faktakontroll, faktabas), hoppa över 2c, 7 och 8, och skriv svaret i chatten i rapportens ordning · anteckning.
- **Kommando i en zsh-variabel körs inte** (`C="python3 ctx.py"; $C fil`) · zsh delar inte upp variabler i ord · definiera en funktion `c(){ python3 …/ctx.py "$@"; }` · anteckning.
- **Guidningen såg ut som tillväxt men var platt per vecka** · nästa räkenskapsår har 53 veckor och extraveckan ligger i första kvartalet; pressmeddelandet säger det inte · räkna dagar mellan räkenskapsårens slutdatum och sök "14 weeks" i 10-K för förra 53-veckorsåret · fallgropar #43.
- **Trailing-multipeln hög och forward-multipeln låg samtidigt** · cykliskt bolag nära toppvinst · visa börsvärde/EBITDA vid varje räkenskapsårs slut i tio år (median och intervall) och äldre cykler ur XBRL (`SalesRevenueNet` före 2018) som bas för bear · anteckning.
- **Tioårsserien blandade USD och MUSD** (CAGR blev -99 %) · XBRL ger hela dollar, pressmeddelandet miljoner · normalisera enheten vid inläsning och rimlighetskolla CAGR mot årstillväxten · anteckning.
