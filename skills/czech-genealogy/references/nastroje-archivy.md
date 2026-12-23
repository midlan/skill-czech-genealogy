# Strojový přístup k archivům (bez prohlížeče)

Kdy číst: před hledáním v digitalizovaných matrikách a před zadáním úlohy čtecímu agentovi.

Nástroje ve složce `scripts/archivy/` (převzaté z projektu sarsonj/rodokmen-skill, licence MIT) hledají knihy a stahují originály snímků přímo z portálů – **bez Chromu a bez přihlášení**. Spouštěj je z pracovní složky rodokmenu (tam vzniká mezipaměť `pracovni/.cache_*`): `python -I <cesta ke skillu>/scripts/archivy/<nástroj> …`, na Windows `python -I -X utf8 …`. Nápověda = nástroj bez parametrů. Náhled, výřez a slepení dlaždic potřebují **ImageMagick** (`magick`; Windows `winget install ImageMagick.ImageMagick`); **eBadatelna SOA Praha se nástrojem procházet nesmí** (viz tabulka).

| Archiv | Nástroj | Poznámky |
|---|---|---|
| SOA Praha – eBadatelna | **jen prohlížeč** – viz níže | Od 11/2026 robots.txt zakazuje roboty (cesty `/d/` a `/a/`, výslovně i agenty nástroje) a server nástroji vrací 403; upstream nástroj vypnul. `ebadatelna.py`, `curl` ani přímé adresy obrázků (`/wicket/resource/…`) nepoužívej. |
| SOA Třeboň – DigiArchiv | `trebon.py misto "Obec"` (**zkontroluj vypsaný název a okres**) → `svazky <id>` → `rejstrik <id_knihy> <písmeno>` (dobrovolnický jmenný rejstřík, ne u všech knih) → `snimek <id_knihy> <snímek> <soubor.jpg>` | Bez přihlášení; snímek slepí z dlaždic (ImageMagick). Prázdný rejstřík = rejstřík chybí, ne „osoba tam není“. |
| SOA Plzeň – Porta fontium | `portafontium.py fara <fara>` → `info <kniha>` (u knih po vesnicích folia obcí) → `snimek <kniha> <snímek> <soubor.jpg>` | Obec → fara nástroj nehledá (stránka `portafontium.eu/searching/register?search_api_views_fulltext_1=<obec>`). Snímek ≈ folio. |
| SOA Zámrsk – ARON | `aron_search.py "Obec[,Fara]"` → `aron_img.py <apu_id> info` → `aron_img.py <apu_id> <snímek> 0 <soubor.jpg>` (0 = plné rozlišení, 1 = poloviční na orientaci) | Stejnojmenné obce zužuj čárkou („Vinice,Hořice“). **Nástroj skládá dlaždice s novou kompresí – na čtení stačí, jako doklad ulož původní JPEG** tlačítkem „Stáhnout“ v prohlížeči ARONu (bývá i menší). |
| SOA Litoměřice | `soal_zoomify.py <cesta> 0 <soubor.jpg>` | Knihu a cestu k obrázkům najdi v prohlížeči, snímky pak jen nástrojem. **Po ~100 rychlých požadavcích na aplikaci blokace na 30 min.** |
| ZA Opava | **nástrojem ne** | Obrázkový server images.archives.cz vrací skriptům (curl, urllib) místo dlaždic zástupný obrázek „DOČASNĚ BLOKOVÁNO / TEMP BLOCKED“ s **HTTP 200** (ověřeno 30. 11. 2026) a `ImageProperties.xml` dává 404. Čtení jen v prohlížeči (Claude in Chrome), CAPTCHU řeší uživatel; denní limity. `zoomify_vyrez.py` (bezztrátový výřez z dlaždic přes jpegtran) má kontrolu na zástupný obrázek. Originální dlaždice bez dalšího dotazu na server: `chrome_cache_dlazdice.py` (viz níže). |
| AHMP Praha | `ahmp_search.sh "Farnost"` → `ahmp_scan.py <XID> <snímek> <soubor.jpg>` | Nový digi.ahmp.cz nepoužívat (ochrana proti robotům). |
| Pražské policejní přihlášky 1850–1914 | `policie_prihlasky.py <Příjmení> [Jméno] [od] [do]`, `karta …` | Nepokrývá předměstí samostatná do 1922 (Smíchov, Vinohrady, Žižkov, Karlín). |
| Noviny | `kramerius.py '<SOLR dotaz>'` (NK ČR), `anno.py '"Jméno"' od do` (rakouské noviny, jména německy), `anno_snap.py` | Jen vodítka, ztotožňuj podle více údajů. |
| Matricula (Rakousko, Bavorsko, Polsko) | `matricula_dl.sh`, `matricula_batch.sh` | Adresu obrázku (s csrf) je nutné vzít z prohlížeče. |

Pravidla pro nástroje:
- **Ohled na server:** stahuj jen snímky, které čteš; žádné hromadné stahování knih; na orientaci (hledání roku/měsíce) používej `nahled` nebo nižší rozlišení, plné jen u nalezeného zápisu.
- Originál ukládej pod názvem podle pravidel médií (viz [gramps.md](gramps.md) → Média) rovnou do složky snímků; výřezy na čtení dávej do pracovní složky (`pracovni/`), originál neupravuj.
- Podpříkaz `svazek` zapisuje do `data/svazky.json` v pracovní složce (formát projektu rodokmen-skill) – v tomto workflow ho nepotřebuješ, citace patří do Gramps.
- Když nástroj selže kvůli změně portálu, popiš chybu, přepni na prohlížeč (viz [archive-reader.md](archive-reader.md)) a navrhni uživateli nahlásit problém v upstreamu.
- **Prohlížeč (Chrome)** je jen záložní cesta: Litoměřice/Opava (najít knihu), MZA Brno – Acta Publica, FamilySearch, MyHeritage a portály bez nástroje. **Výjimka: eBadatelna SOA Praha jde jen přes prohlížeč.**

## Doklad ke každému zápisu – pořadí
Co se přečte, to se uloží a připojí k citaci; „čteno, snímek neuložen“ nestačí. Vezmi první možnost, která jde:
1. **Původní JPEG beze změny:** nástroj pro daný portál, tlačítko stažení v prohlížeči archivu (ARON), nebo HAR (eBadatelna, viz níže).
2. **Dlaždice slepené bezztrátově do JPEG** (`jpegtran -drop`) – jen když hranice dlaždic sedí na bloky JPEG (Zoomify 256 px bez překryvu ano; DeepZoom s krokem 254 px a překryvem 1 px ne).
3. **Výřez zápisu jako PNG** (`…-vyrez-obrazovky.png`), když nejde ani jedno. Nikdy neukládej znovu zkomprimovaný JPEG.

Obrázky na portálech, které skripty blokují, **nestahuj přímým voláním** (skript, `curl`, `fetch` ve stránce) – vede to k dočasnému zablokování IP adresy. Ber jen to, co si načetl prohlížeč.

## Originály z prohlížeče přes HAR (eBadatelna a portály s `no-store`)
Export síťového provozu obsahuje přesně ty bajty, které server poslal Chromu, i když zakazuje ukládání do mezipaměti (ověřeno na eBadatelně 12/2026: 41 snímků; dva, které už byly stažené dřív, vyšly bajtově shodné).
1. Uživatel v záložce, se kterou agent pracuje, otevře **F12 → Network**, zapne **Preserve log** a nechá nástroje otevřené. Filtr není nutný; export se jím ale řídí, proto musí propustit hledané obrázky (eBadatelna: `scanImage`).
2. Agent otevírá jen potřebné snímky (`/d/<ID>/<snímek>`) s pauzou 8–10 s, po dávkách asi 13; při první známce blokace přestane.
3. Uživatel zvolí **Export HAR (sanitized)** (šipka dolů), počká na uložení a seznam vymaže. Exportovat po asi 30 snímcích: příliš dlouhý záznam (12/2026, předchozí export měl 354 MB a záznam dál rostl) Chrome uložil jako soubor s **0 B** – pak záznam vymazat a snímky otevřít znovu.
4. `python -I -X utf8 …/har_obrazky.py <soubor.har> <pracovní složka> [část adresy]`. Zkontroluj, že na snímku je citovaný zápis, a ulož ho do médií. HAR pak smaž.

## Dlaždice z mezipaměti Chrome (Zoomify, hlavně ZA Opava)
Mezipaměť je první volba, uživatel při ní nemusí nic exportovat; vyber dlaždice hned po projití snímku, než je Chrome vytlačí. Záloha je export HAR (`har_obrazky.py … <uuid>.jpg/TileGroup`, uloží `<úroveň>-<x>-<y>.jpg`; bez části adresy s uuid by se smíchaly dlaždice různých snímků).
Když portál vydává snímek jen prohlížeči, dostaneš originální data z toho, co si uživatelův Chrome **už sám načetl**: `chrome_cache_dlazdice.py` čte diskovou mezipaměť (jen Windows, formát blockfile, i za běhu Chrome) a neposílá žádný požadavek na server. Ověřeno 12/2026 na ZA Opava: 128 dlaždic bajtově shodných s exportem HAR.
1. V prohlížeči otevři snímek a projdi oblast zápisu v plném přiblížení (`Z.Viewport.zoomAndPanToView(x, y, 1)` po krocích `Z.viewerW` × `Z.viewerH`, pauza aspoň 3 s). Platí denní limity portálu; objeví-li se cedule o blokaci, přestaň.
2. `Z.imagePath` končí na `<uuid>.jpg`; spusť `python -I -X utf8 …/chrome_cache_dlazdice.py "<User Data>\<profil>\Cache\Cache_Data" <uuid>.jpg <složka>`. Uloží `<úroveň>-<x>-<y>.jpg`, vypíše chybějící dlaždice a upozorní na zástupný obrázek.
3. Slepení bez rekomprese (`jpegtran` z libjpeg-turbo 3, dlaždice 256 px): `jpegtran -copy none -crop <šířka>x<výška>+0+0 -outfile out.jpg <levá horní dlaždice>` vytvoří plátno, každou další dlaždici přidej `jpegtran -copy none -drop +<dx>+<dy> <dlaždice> -outfile next.jpg out.jpg`, kde dx/dy = (x − x0) · 256 / (y − y0) · 256. **Okrajová dlaždice menší než 256 px** (pravý a dolní okraj snímku) se musí nejdřív rozšířit: `jpegtran -copy none -crop 256x256+0+0 -outfile pad.jpg <dlaždice>`, a teprve pak vložit; jinak `-drop` vynechá její poslední neúplný blok 8 px. Nakonec ořízni plátno od levého horního rohu na skutečný rozměr. **Kontrola:** každá dlaždice (její viditelná část) musí být pixelově shodná s odpovídajícím místem výsledku. Výsledek si prohlédni. Ověřeno 12/2026 na dlaždicích ZA Opava z exportu HAR.
4. Když skript nic nenajde, server nejspíš ukládání zakazuje (`no-store`): použij HAR (viz výše), jinak výřez obrazovky. Nic neobcházej (žádné podvržené hlavičky, cookies ve skriptu ani vlastní `fetch` ze stránky).
5. ZA Opava před otevřením svazku ukazuje kontrolu „Ověřujeme, že jste člověk“. Tu nechá agent na uživateli: snímky otevře a projde uživatel, agent zpracuje export.

## FamilySearch v prohlížeči
- Uživatel musí být přihlášen ve svém Chromu; nikdy se nepřihlašuj. Slovenské matriky: kolekce 1554443 (Slovakia, Church and Synagogue Books).
- **Vyhledávání v indexu:** místo zadávej v podobě, kterou používá index (stará maďarská/latinská, např. „Ljethava“, ne „Lietava“) – s dnešním názvem hledání často nevrátí nic. Uveď i rozmezí let a filtr kolekce `f.collectionId=1554443`.
- **Vyhledávání je neúplné:** část zápisů najde jen tabulka indexu přímo pod snímkem („Indexované údaje ze snímku“). Negativní výsledek hledání proto nic neznamená; projdi tabulky snímek po snímku a filtruj příjmení. Čtení tabulky skriptem ve stránce jde po dávkách asi 7–9 snímků (limit 45 s). Snímky bez tabulky se musí přečíst vizuálně.
- Index je jen vodítko (chybná příjmení, rodiče zaměnění s kmotry): každý nález přečti na originálu.
- Číslo snímku lze přepsat v poli vlevo nahoře a potvrdit Enterem; tlačítko „Stáhnout“ uloží originál do Downloads jako `<ID snímku>.jpg`. Do citace dej číslo DGS, snímek, číslo zápisu a načtenou adresu `ark:`.
- Jeden film obsahuje víc knih (položky): nejdřív si zapiš, na kterých snímcích začínají krsty, sobáše a úmrtia a které roky pokrývají.

## eBadatelna SOA Praha v prohlížeči
- Uživatel je přihlášen ve svém Chromu (`claude --chrome` / `/chrome`); nikdy se nepřihlašuj a neměň účet. Čtecí agent (Sonnet) pracuje ve vlastní záložce, paralelně nanejvýš 1–2 (sdílený prohlížeč). Jednu záložku nech vždy otevřenou: zavření původní záložky může zrušit celou skupinu záložek.
- Vyhledávací stránka: napiš „<obec> - obec“ a klikni na jediný návrh až po otevření nabídky (dřívější klik trefí starou tabulku výsledků a otevře nechtěné knihy v nových záložkách). Text výsledků (`get_page_text`) se může o jedno hledání opožďovat – po ~2 s ho přečti znovu. Filtr let platí, ale hodnoty v polích zůstávají z minula – při každém hledání zadej znovu oba roky. ID knihy je u většiny knih `matrikaId` z odkazu, ne vždy – ověř ho v adrese otevřené záložky.
- Druhy matrik v eBadatelně: římskokatolické, evangelické, československé, okresní úřad, JB a Standesamt; pravoslavné matriky tu nejsou.
- Hledání: `https://ebadatelna.soapraha.cz/pages/SearchMatrikaPage?121`, režim „v lokalitách“ → napsat obec → kliknout na návrh → Vyhledat; tabulku číst textem stránky. ID knihy z odkazu `/pages/MatrikaPage/matrikaId/<ID>`; popis knihy uvádí lokality a u knih po vesnicích i oddíly.
- Snímek: `/d/<ID>/<snímek>`, po načtení počkat 2–3 s. Zoom tlačítky −/+ ve spodní liště (po 5 %), „Držet přiblížení / pozici“ přenáší nastavení mezi snímky, posun tažením (kolečko mění zoom). Orientace (hlavičky, rok, měsíc) při 25–40 %, jména čitelná od ~70 % a teprve pak výřez (zoom akce) – výřez obrazovky originál nezvětší.
- **Originál se ukládá přes HAR** (viz „Originály z prohlížeče přes HAR“): celá dvoustrana je jeden JPEG, žádné dlaždice; v mezipaměti Chromu není (`no-store`). Tlačítko stažení ani přímé adresy nepoužívej. Výřezy obrazovky (`save_to_disk`) slouží ke čtení a **hlavní agent je vždy přečte sám**; dokladem jsou jen tehdy, když HAR nejde.
- Úskalí: záložka občas zamrzne (timeout screenshotu) – zavřít a otevřít novou; když timeoutují všechny záložky (např. po pádu CLI), je okno Chromu minimalizované/skryté – požádej uživatele, ať ho přenese do popředí. Stránku „Náhledy“ neotvírej (zamrzá). Rejstříky bývají společné N/O/Z s vlastním foliováním a mohou mít chybný rok – vždy dohledat zápis v knize.
