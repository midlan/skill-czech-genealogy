#!/usr/bin/env python3
"""Výřez snímku Zoomify (ZA Opava, SOA Litoměřice) v plném rozlišení BEZ rekomprese.

Stáhne jen dlaždice nejvyšší úrovně, které pokrývají zadanou oblast, a slepí je
nástrojem jpegtran (libjpeg-turbo ≥ 2.1, přepínač -drop) – JPEG data dlaždic se
nemění, jen se poskládají do jednoho souboru. Výsledek je zarovnaný na hranice
dlaždic (obvykle 256 px), takže je o něco větší než zadaná oblast.

Použití:
  zoomify_vyrez.py <adresa obrázku> <x,y,š,v | cele> <vystup.jpg> [--dlazdice <složka>]
    adresa  = https://images.archives.cz/…/<uuid>.jpg (s /ImageProperties.xml i bez), jen obrázkové servery archivů
    oblast  = obdélník v pixelech plného rozlišení (x,y = levý horní roh), nebo „cele“ pro celý snímek
    --rozmer ŠxV = rozměr snímku, když server nevydá ImageProperties.xml (ZA Opava; v prohlížeči Z.imageW, Z.imageH), dlaždice 256 px
    --dlazdice = uschovat i původní dlaždice (bitově tak, jak je server vydal)
Vypíše rozměry snímku, stažené dlaždice a polohu výřezu v souřadnicích snímku.
jpegtran: JPEGTRAN=<cesta>, jinak PATH nebo C:\\libjpeg-turbo64\\bin\\jpegtran.exe
(Windows: winget install libjpeg-turbo.libjpeg-turbo.VC).
Ohled na server: dlaždice se stahují po jedné s krátkou pauzou; nestahuj celé knihy.
"""
import math, os, re, shutil, subprocess, sys, tempfile, time, urllib.parse, urllib.request

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

HOSTS = ("images.soalitomerice.cz", "images.archives.cz")


def jpegtran():
    j = os.environ.get("JPEGTRAN") or shutil.which("jpegtran") or next(
        (p for p in (r"C:\libjpeg-turbo64\bin\jpegtran.exe", r"C:\libjpeg-turbo\bin\jpegtran.exe") if os.path.exists(p)), None)
    if not j:
        sys.exit("Chybí jpegtran (libjpeg-turbo). Windows: winget install libjpeg-turbo.libjpeg-turbo.VC")
    if "-drop" not in subprocess.run([j, "-help"], capture_output=True, text=True).stderr:
        sys.exit(f"{j} neumí -drop (potřeba libjpeg-turbo ≥ 2.1 nebo IJG libjpeg 9)")
    return j


def get(url):
    err = None
    for _ in range(3):
        try:
            return urllib.request.urlopen(url, timeout=30).read()
        except Exception as e:
            err = e
            time.sleep(2)
    raise err


def main():
    a = sys.argv[1:]
    keep = rozmer = None
    if "--rozmer" in a:
        i = a.index("--rozmer"); rozmer = a[i + 1]; del a[i:i + 2]
    if "--dlazdice" in a:
        i = a.index("--dlazdice"); keep = a[i + 1]; del a[i:i + 2]
    if len(a) != 3:
        sys.exit(__doc__)
    base = a[0].strip().removesuffix("/ImageProperties.xml").strip("/")
    u = urllib.parse.urlsplit(base)
    if u.scheme != "https" or u.hostname not in HOSTS:
        sys.exit(f"Adresa musí být https:// na serveru archivu ({', '.join(HOSTS)})")
    out = os.path.abspath(a[2])
    J = jpegtran()
    if rozmer:   # ZA Opava ImageProperties.xml nevydává (404) – rozměr z prohlížeče: Z.imageW x Z.imageH
        W, H = (int(v) for v in rozmer.lower().split("x")); T = 256
    else:
        x = get(base + "/ImageProperties.xml").decode()
        W, H, T = (int(re.search(fr'{k}="(\d+)"', x).group(1)) for k in ("WIDTH", "HEIGHT", "TILESIZE"))
    dims, w, h = [], W, H
    while True:
        dims.append((w, h))
        if w <= T and h <= T:
            break
        w, h = (w + 1) // 2, (h + 1) // 2
    dims = dims[::-1]
    counts = [math.ceil(p / T) * math.ceil(q / T) for p, q in dims]
    L = len(dims) - 1
    nx = math.ceil(W / T)
    start = sum(counts[:L])
    if a[1] == "cele":
        rx, ry, rw, rh = 0, 0, W, H
    else:
        rx, ry, rw, rh = (int(v) for v in a[1].split(","))
    x0, y0 = max(rx, 0) // T, max(ry, 0) // T
    x1, y1 = min(math.ceil((rx + rw) / T), nx), min(math.ceil((ry + rh) / T), math.ceil(H / T))
    ow = min(x1 * T, W) - x0 * T
    oh = min(y1 * T, H) - y0 * T
    d = tempfile.mkdtemp(dir=os.path.dirname(out))
    try:
        tiles = []
        for ty in range(y0, y1):
            for tx in range(x0, x1):
                g = (start + ty * nx + tx) // 256
                f = os.path.join(d, f"{L}-{tx}-{ty}.jpg")
                with open(f, "wb") as fh:
                    fh.write(get(f"{base}/TileGroup{g}/{L}-{tx}-{ty}.jpg"))
                tiles.append((tx, ty, f))
                time.sleep(0.3)
        import hashlib
        if len(tiles) > 2 and len({hashlib.sha256(open(f, "rb").read()).hexdigest() for _, _, f in tiles}) == 1:
            sys.exit("Všechny dlaždice jsou totožné – server vrací zástupný obrázek (ZA Opava: „DOČASNĚ BLOKOVÁNO / TEMP "
                     "BLOCKED“ s HTTP 200 pro neprohlížečové klienty). Nástroj tu nepoužívej, nic neobcházej.")
        cur = os.path.join(d, "out.jpg")
        # plátno na celé dlaždice, vkládání ostatních (-drop) beze změny DCT dat, nakonec bezztrátový ořez
        # od levého horního rohu na rozměr snímku. Okrajové dlaždice bývají menší než T (ZA Opava): -drop by z nich
        # vynechal neúplný blok 8 px, proto je nejdřív bezztrátově rozšířit na T × T (-crop za okraj data zachová).
        nxt = os.path.join(d, "next.jpg")
        pad = os.path.join(d, "pad.jpg")
        subprocess.run([J, "-copy", "none", "-crop", f"{(x1 - x0) * T}x{(y1 - y0) * T}+0+0", "-outfile", cur, tiles[0][2]],
                       check=True)
        for tx, ty, f in tiles[1:]:
            if (tx + 1) * T > W or (ty + 1) * T > H:
                subprocess.run([J, "-copy", "none", "-crop", f"{T}x{T}+0+0", "-outfile", pad, f], check=True)
                f = pad
            subprocess.run([J, "-copy", "none", "-drop", f"+{(tx - x0) * T}+{(ty - y0) * T}", f, "-outfile", nxt, cur],
                           check=True)
            os.replace(nxt, cur)
        subprocess.run([J, "-copy", "none", "-crop", f"{ow}x{oh}+0+0", "-outfile", out, cur], check=True)
        if keep:
            os.makedirs(keep, exist_ok=True)
            for _, _, f in tiles:
                shutil.copy2(f, keep)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    print(f"snímek {W}x{H}, dlaždice {T} px, úroveň {L}: {len(tiles)} dlaždic")
    print(f"{out}: {ow}x{oh} px, v souřadnicích snímku x={x0 * T}..{x0 * T + ow}, y={y0 * T}..{y0 * T + oh}")


if __name__ == "__main__":
    main()
