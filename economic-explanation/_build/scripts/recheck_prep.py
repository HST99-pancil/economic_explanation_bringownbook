"""Re-check after the proofread fixes: 30 random body pages whose text the fixes changed, in 3 batches of 10.
New text + the same page-image crops go to CACHE/recheck. Usage: recheck_prep.py <seed>"""
import json, os, random, shutil, sys
import pandas as pd
from common import *

PR, RC = os.path.join(CACHE, "proofread"), os.path.join(CACHE, "recheck")


def main():
    os.makedirs(RC, exist_ok=True)
    old = pd.read_parquet(os.environ["PATCH_BASE"]).set_index("pdf_page")
    new = pd.read_parquet(os.path.join(OUT, BOOK + "_pages.parquet")).set_index("pdf_page")
    changed = [p for p in new.index if new.page_type[p] == "body" and (old.text_final[p] or "") != (new.text_final[p] or "")]
    random.seed(int(sys.argv[1]))
    pick = sorted(random.sample(changed, 30))
    for p in pick:
        for k in ("top", "bottom"):
            shutil.copy(os.path.join(PR, "p%04d_%s.png" % (p, k)), RC)
        open(os.path.join(RC, "p%04d.txt" % p), "w", encoding="utf-8").write(new.text_final[p])
    ins = open(os.path.join(PR, "INSTRUCTIONS.md"), encoding="utf-8").read().replace(PR, RC)
    open(os.path.join(RC, "INSTRUCTIONS.md"), "w", encoding="utf-8").write(ins)
    batches = [pick[i::3] for i in range(3)]
    json.dump({"pick": pick, "batches": batches, "changed_pool": len(changed)}, open(os.path.join(RC, "pick.json"), "w"))
    print("pool", len(changed)); [print(b) for b in batches]


if __name__ == "__main__":
    main()
