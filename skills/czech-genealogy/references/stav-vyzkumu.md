# Stav výzkumu a výzkumný deník

Kdy číst: na začátku každé konverzace o rodokmenu a po každém kole hledání. Cíl: nová session naváže bez opakování už prohledaného (postup převzat z projektu sarsonj/rodokmen-skill).

Ve složce (repozitáři) rodokmenu, vedle souboru `.gramps`, vedeme tři soubory. Když chybí, založ je podle šablon níže.

| Soubor | K čemu |
|---|---|
| `STAV.md` | Vstupní bod: kde co je, pravidla, **„Rozpracováno“** (otevřené stopy: co chybí, co už je prohledané, další krok) a hypotézy k ověření. Průběžně se přepisuje. |
| `research_log.md` | Deník **všech** hledání, i neúspěšných. Jen přidávat řádky na konec, nic nepřepisovat. |
| `CLAUDE.md` | Krátký pokyn: na začátku konverzace načíst skill, přečíst `STAV.md` a konec deníku. Claude Code ho načte sám – funguje na každém počítači bez paměti. |

## Pravidla
- **Na začátku:** přečti `STAV.md` a konec `research_log.md`, uživateli krátce shrň, kde se skončilo, pokračuj podle „Rozpracováno“.
- **Před hledáním / před ohlášením nálezu:** prohledej deník a poznámky osoby („Hledání …“ v Gramps) – co je prohledané, neopakuj.
- **Po každém hledání** (i neúspěšném, i u čtecích agentů) přidej řádek do deníku: přesný **rozsah** (kniha, snímky, roky) a zda bylo čteno celé, nebo jen **orientačně** (hlavičky, nízké rozlišení – takové „nenalezeno“ neplatí jako negativní nález). Zjevně související výskyt po cestě (stejný dům, vzácné příjmení) zapiš jako stopu – při zaseknutí se k nim vrať.
- **Po každém kole** aktualizuj „Rozpracováno“ v `STAV.md` (vyřešené pryč, nové stopy a „Nečteno“ dovnitř) a ulož/commitni spolu s novou verzí stromu.
- Podrobný rozsah u konkrétní osoby piš i do poznámky „Hledání <datum>: …“ v Gramps (viz gramps.md); deník je chronologický přehled napříč osobami.

## Šablona `research_log.md`
```
# Výzkumný deník

Všechna hledání, i neúspěšná. Nové řádky jen na konec. „Rozsah“ = co bylo skutečně přečteno.

| # | datum | zdroj | rozsah | hledáno | výsledek | citace |
|---|---|---|---|---|---|---|
| 1 | 2026-01-01 | ARON 5806 (N Turnov, Nudvojovice) | snímky 4–22 celé | narození Václava Brunce | NENALEZENO (kniha začíná 2/1814) | — |
| 2 | 2026-01-01 | eB Městec Králové 13, ID 8482 | snímek 225 | sňatek Řehák × Říbková | nalezeno 22. 2. 1830 | eB 8482/225 |
```
Citace = název souboru skenu, u nálezu bez dokladu archiv + ID knihy/snímek a důvod, proč obrázek chybí (doplnit).

## Šablona `STAV.md`
```
# Stav rodokmenu a pravidla výzkumu

Vstupní bod. Po každém restartu se čte jako první, pak konec research_log.md a sekce „Rozpracováno“.

## Kde co je
(strom, složka skenů, research_log.md, odchylky od skillu v tomto projektu)

## Pravidla
1. Před hledáním prohledám research_log.md a poznámky osoby – prohledané neopakuji.
2. Negativní nález platí jen pro přečtený rozsah.
3. Každé hledání zapíšu na konec research_log.md.
4. Po kole aktualizuji „Rozpracováno“ a uložím spolu se stromem.

## Rozpracováno (podle nadějnosti)
| Osoba (ID) | Co chybí | Už prohledáno | Další krok |
|---|---|---|---|

## Hypotézy k ověření
```

## Šablona `CLAUDE.md`
```
# Rodokmen

Na začátku každé konverzace o výzkumu:
1. Načti skill czech-genealogy.
2. Přečti STAV.md a konec research_log.md (co už je prohledané – neopakuj).
3. Pokračuj podle „Rozpracováno“ a krátce shrň, kde se skončilo.
```
