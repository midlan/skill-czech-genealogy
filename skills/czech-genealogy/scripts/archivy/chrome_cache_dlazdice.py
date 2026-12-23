#!/usr/bin/env python3
"""Vytáhne dlaždice Zoomify z diskové mezipaměti Chrome (Windows, formát „blockfile“) – bez jediného dotazu na server.

Použití:
  chrome_cache_dlazdice.py <cache_dir> <část adresy obrázku> <cílová složka> [--uroven N]
    cache_dir  = …\\Google\\Chrome\\User Data\\<profil>\\Cache\\Cache_Data (soubory index, data_0..3, f_*)
    část adresy = např. uuid snímku „<uuid>.jpg“ (Z.imagePath v prohlížeči)
    --uroven N = jen dlaždice úrovně N (výchozí: nejvyšší nalezená = plné rozlišení)
Uloží <úroveň>-<x>-<y>.jpg (bajty přesně tak, jak je server vydal) a vypíše počet a rozsah dlaždic.
Slepení dlaždic bez rekomprese: references/nastroje-archivy.md, oddíl „Dlaždice z mezipaměti Chrome“.
Upozornění: dlaždice „DOČASNĚ BLOKOVÁNO“ (zástupný obrázek) se poznají tak, že mají všechny stejný obsah – skript na to upozorní.
Formát blockfile: disk_cache/blockfile/disk_format.h (EntryStore 256 B v data_1, adresy Addr, hlavička bloků 8192 B).
"""
import hashlib, os, re, struct, sys

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

BLOCK = {1: 36, 2: 256, 3: 1024, 4: 4096}   # typ souboru → velikost bloku
HDR = 8192


def read_shared(path):
    """Přečte soubor, který má Chrome otevřený: na Windows open() Pythonu selže (sdílení), proto CreateFileW se
    FILE_SHARE_READ|WRITE|DELETE – jen čtení, soubor se nemění."""
    if os.name != "nt":
        with open(path, "rb") as f:
            return f.read()
    import ctypes, ctypes.wintypes as wt, msvcrt
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateFileW.restype = wt.HANDLE
    k.CreateFileW.argtypes = [wt.LPCWSTR, wt.DWORD, wt.DWORD, wt.LPVOID, wt.DWORD, wt.DWORD, wt.HANDLE]
    h = k.CreateFileW(path, 0x80000000, 7, None, 3, 0x80, None)   # GENERIC_READ, share R|W|D, OPEN_EXISTING
    if h in (None, wt.HANDLE(-1).value):
        e = ctypes.get_last_error()
        raise FileNotFoundError(path) if e in (2, 3) else OSError(e, "CreateFileW", path)
    fd = msvcrt.open_osfhandle(h, os.O_RDONLY)
    with os.fdopen(fd, "rb") as f:
        return f.read()


class Cache:
    def __init__(s, d):
        s.d = d
        s.files = {}

    def raw(s, name):
        if name not in s.files:
            s.files[name] = read_shared(os.path.join(s.d, name))
        return s.files[name]

    def read(s, addr, size):
        if not addr & 0x80000000:
            return None
        typ = (addr >> 28) & 7
        if typ == 0:   # samostatný soubor f_XXXXXX
            try:
                return s.raw("f_%06x" % (addr & 0x0FFFFFFF))[:size]
            except FileNotFoundError:
                return None
        n = ((addr >> 24) & 3) + 1
        fnum = (addr >> 16) & 0xFF
        start = addr & 0xFFFF
        bs = BLOCK[typ]
        try:
            data = s.raw("data_%d" % fnum)
        except FileNotFoundError:   # neplatný záznam (zbytek po smazaném) ukazuje na neexistující soubor
            return None
        off = HDR + start * bs
        return data[off:off + min(size, n * bs)]


def main():
    a = sys.argv[1:]
    lvl = None
    if "--uroven" in a:
        i = a.index("--uroven"); lvl = int(a[i + 1]); del a[i:i + 2]
    if len(a) != 3:
        sys.exit(__doc__)
    cdir, needle, out = a
    c = Cache(cdir)
    d1 = c.raw("data_1")   # EntryStore záznamy (bloky 256 B)
    found = {}
    pat = re.compile(re.escape(needle) + r"/TileGroup\d+/(\d+)-(\d+)-(\d+)\.jpg")
    for off in range(HDR, len(d1) - 255, 256):
        e = d1[off:off + 256]
        key_len, long_key = struct.unpack_from("<iI", e, 32)
        if key_len <= 0 or key_len > 4096:
            continue
        if long_key & 0x80000000:
            key = c.read(long_key, key_len)
        else:
            key = d1[off + 96:off + 96 + key_len]   # klíč delší než 160 B pokračuje v dalších blocích záznamu
        if not key:
            continue
        key = key.decode("latin-1")
        m = pat.search(key)
        if not m:
            continue
        sizes = struct.unpack_from("<4i", e, 40)
        addrs = struct.unpack_from("<4I", e, 56)
        body = c.read(addrs[1], sizes[1])
        if not body or body[:2] != b"\xff\xd8":
            continue
        L, x, y = (int(v) for v in m.groups())
        found[(L, x, y)] = body
    if not found:
        sys.exit("V mezipaměti nic – snímek nejdřív projdi v prohlížeči v plném přiblížení (Z.Viewport.zoomAndPanToView(x, y, 1)).")
    L = lvl if lvl is not None else max(k[0] for k in found)
    sel = {k: v for k, v in found.items() if k[0] == L}
    os.makedirs(out, exist_ok=True)
    for (l, x, y), b in sel.items():
        with open(os.path.join(out, f"{l}-{x}-{y}.jpg"), "wb") as f:
            f.write(b)
    xs = sorted({k[1] for k in sel}); ys = sorted({k[2] for k in sel})
    print(f"úroveň {L}: {len(sel)} dlaždic, x {xs[0]}..{xs[-1]}, y {ys[0]}..{ys[-1]} → {out}")
    if len(sel) > 2 and len({hashlib.sha256(b).hexdigest() for b in sel.values()}) == 1:
        print("POZOR: všechny dlaždice jsou totožné – nejspíš zástupný obrázek „DOČASNĚ BLOKOVÁNO“, ne snímek!")
    chyby = [(x, y) for x in range(xs[0], xs[-1] + 1) for y in range(ys[0], ys[-1] + 1) if (L, x, y) not in sel]
    if chyby:
        print(f"chybí {len(chyby)} dlaždic v obdélníku (projdi ta místa v prohlížeči znovu): {chyby[:20]}")


if __name__ == "__main__":
    main()
