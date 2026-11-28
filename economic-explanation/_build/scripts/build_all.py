"""Run build_pages.build on every page in parallel -> CACHE/built/pNNNN.json, then gather into BUILD/built.jsonl.
Page mode: index for 人名索引 pages, toc for 目錄 pages, else body. Resumable."""
import json, os, re, sys
from multiprocessing import Pool
from common import *
from structure import UNITS, VOLUMES
from lines import pp_lines
import assemble_page as A

OUTDIR = os.path.join(CACHE, "built")
# REUSE=1: rebuild from the readings in built_v1 (server votes reused, no server OCR)
REUSE = os.environ.get("REUSE") == "1"


def index_pages():
    out = set()
    starts = sorted([u[0] for u in UNITS] + [v[1] for v in VOLUMES] + [N_PAGES + 1])
    for u in UNITS:
        if u[1] == "index":
            nxt = min(s for s in starts if s > u[0])
            out.update(range(u[0], nxt))
    return out


def toc_pages(a=1, b=N_PAGES):
    out, prev = set(), False
    for p in range(a, b + 1):
        rows = [r["text"].strip() for r in A.rows(pp_lines(p)) if r["y0"] >= A.HDR_Y]
        if any(t in ("目錄", "目録") for t in rows):
            out.add(p); prev = True; continue
        if prev and rows and sum(1 for t in rows if re.search(r"\d+$", t)) >= 0.6 * len(rows):
            out.add(p); continue
        prev = False
    return out


def work(args):
    p, mode = args
    out = os.path.join(OUTDIR, "p%04d.json" % p)
    if os.path.exists(out):
        return p
    import build_pages as B
    prior = None
    if REUSE:
        with open(os.path.join(CACHE, "built_v1", "p%04d.json" % p), encoding="utf-8") as f:
            prior = json.load(f)
    r = B.build(p, mode=mode, prior=prior)
    r["mode"] = mode
    with open(out + ".tmp", "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False)
    os.replace(out + ".tmp", out)
    return p


if __name__ == "__main__":
    os.makedirs(OUTDIR, exist_ok=True)
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    a = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    b = int(sys.argv[3]) if len(sys.argv) > 3 else N_PAGES
    idx, toc = index_pages(), toc_pages(a, b)
    print("index pages", len(idx), "toc pages", sorted(toc), flush=True)
    jobs = [(p, "index" if p in idx else "toc" if p in toc else "body") for p in range(a, b + 1)]
    with Pool(workers) as pool:
        for i, p in enumerate(pool.imap_unordered(work, jobs)):
            if i % 50 == 0:
                print(i, p, flush=True)
    if len(os.listdir(OUTDIR)) < N_PAGES:
        print("partial run; built.jsonl not written"); sys.exit(0)
    with open(os.path.join(BUILD, "built.jsonl"), "w", encoding="utf-8") as f:
        for p in range(1, N_PAGES + 1):
            with open(os.path.join(OUTDIR, "p%04d.json" % p), encoding="utf-8") as g:
                f.write(g.read().strip() + "\n")
    print("done")
