#!/usr/bin/env python3
"""Vytáhne z HAR (export z vývojářských nástrojů Chromu) původní obrázky, které prohlížeč načetl – bajt po bajtu,
bez dalšího dotazu na server. Funguje i tam, kde server zakazuje ukládání do mezipaměti (Cache-Control: no-store).

Použití:
  har_obrazky.py <soubor.har> <cílová složka> [část adresy]
    část adresy = vzít jen odpovědi, jejichž adresa ji obsahuje (např. „soapraha.cz/d/8482/“ nebo „<uuid>.jpg/TileGroup“;
                  nezačínej lomítkem – Git Bash by z něj udělal cestu na disku)
Názvy: eBadatelna SOA Praha <ID knihy>-<snímek>.jpg, dlaždice Zoomify <úroveň>-<x>-<y>.jpg, jinak poslední část adresy.
Existující soubor se nepřepíše; opakovaně načtený obrázek se uloží jednou. Hlavičky ani cookies se nevypisují.
"""
import base64, hashlib, json, os, re, sys, urllib.parse

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")


def nazev(url):
    u = urllib.parse.urlsplit(url)
    m = re.fullmatch(r"/d/(\d+)/(\d+)", u.path)
    if m:
        return f"{m[1]}-{m[2]}.jpg"
    n = re.sub(r"[^\w.-]", "_", os.path.basename(u.path)) or "obrazek"
    return n if n.lower().endswith((".jpg", ".jpeg")) else n + ".jpg"


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    har, out = sys.argv[1:3]
    cast = sys.argv[3] if len(sys.argv) == 4 else ""
    with open(har, encoding="utf-8") as f:
        entries = json.load(f)["log"]["entries"]
    if any(h["name"].lower() in ("cookie", "set-cookie") for e in entries for h in e["request"]["headers"] + e["response"]["headers"]):
        print("POZOR: HAR obsahuje cookies (přihlášení) – po vytažení ho smaž a příště exportuj variantu „sanitized“.")
    os.makedirs(out, exist_ok=True)
    otisky, chybi, neuplne = {}, set(), set()
    for e in entries:
        url = e["request"]["url"]
        if cast not in url:
            continue
        c = e["response"]["content"]
        n = nazev(url)
        if not c.get("text"):
            if "image" in (c.get("mimeType") or ""):
                chybi.add(n)
            continue
        if c.get("encoding") != "base64":
            continue
        b = base64.b64decode(c["text"])
        if b[:2] != b"\xff\xd8":
            continue
        if b.rstrip(b"\0")[-2:] != b"\xff\xd9":
            neuplne.add(n)
            continue
        h = hashlib.sha256(b).hexdigest()
        cil = os.path.join(out, n)
        if n in otisky:
            if otisky[n] != h:
                print(f"POZOR: {n} přišel ve dvou různých podobách, ponechána první")
            continue
        otisky[n] = h
        if os.path.exists(cil):
            with open(cil, "rb") as f:
                print(f"{n}: už existuje, " + ("shodný" if f.read() == b else "JINÝ obsah – nepřepsáno"))
            continue
        with open(cil, "wb") as f:
            f.write(b)
        print(f"{n}: {len(b)} B")
    print(f"obrázků {len(otisky)} → {out}")
    if len(otisky) > 2 and len(set(otisky.values())) == 1:
        print("POZOR: všechny obrázky jsou totožné – nejspíš zástupný obrázek (např. „DOČASNĚ BLOKOVÁNO“).")
    for popis, x in (("bez obsahu (Chrome ho už zahodil, načti znovu v menší dávce)", chybi - set(otisky)), ("neúplné", neuplne - set(otisky))):
        if x:
            print(f"{popis}: {sorted(x)}")


if __name__ == "__main__":
    main()
