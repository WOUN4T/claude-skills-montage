"""Telechargement par plages en parallele, reprenable. python dl_multi.py URL SORTIE [connexions=8] [bloc_Mo=32]"""
import sys, os, urllib.request as U, concurrent.futures as cf, time
u, out = sys.argv[1:3]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 8; B = (int(sys.argv[4]) if len(sys.argv) > 4 else 32) << 20
H = {"User-Agent": "Mozilla/5.0"}
r = U.urlopen(U.Request(u, headers={**H, "Range": "bytes=0-0"}), timeout=60); size = int(r.headers["Content-Range"].split("/")[1]); real = r.geturl()
d = out + ".parts"; os.makedirs(d, exist_ok=True)
def g(k):
    p = f"{d}/{k}"; a, b = k * B, min(size, (k + 1) * B) - 1
    for e in range(12):
        have = os.path.getsize(p) if os.path.exists(p) else 0
        if have >= b - a + 1: return
        try:
            with U.urlopen(U.Request(real if e % 2 == 0 else u, headers={**H, "Range": f"bytes={a + have}-{b}"}), timeout=60) as q, open(p, "ab") as f:
                while c := q.read(1 << 20): f.write(c)
        except Exception: time.sleep(2 * e + 1)
    raise SystemExit(f"bloc {k} manquant")
K = range((size + B - 1) // B)
with cf.ThreadPoolExecutor(n) as ex: list(ex.map(g, K))
with open(out + ".tmp", "wb") as f:
    for k in K:
        with open(f"{d}/{k}", "rb") as q:
            while c := q.read(1 << 24): f.write(c)
        os.remove(f"{d}/{k}")
assert os.path.getsize(out + ".tmp") == size; os.replace(out + ".tmp", out); os.rmdir(d); print("ok", size)
