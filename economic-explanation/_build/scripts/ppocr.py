"""Step 4: PP-OCRv5 (RapidOCR, onnxruntime) on every rendered page -> one JSON per page (boxes, text, scores).
Usage: ppocr.py [mobile|server] [first] [last]. Resumable: pages whose JSON exists are skipped."""
import json, os, sys, time
from multiprocessing import Pool
from common import *

MODEL = sys.argv[1] if len(sys.argv) > 1 else "mobile"
OUTDIR = os.path.join(CACHE, "pp_" + MODEL)
WORKERS, THREADS = (int(os.environ.get("PP_WORKERS", 4)), int(os.environ.get("PP_THREADS", 2)))
eng = None


def init():
    global eng
    import logging
    from rapidocr import RapidOCR, OCRVersion, ModelType
    logging.getLogger("RapidOCR").setLevel(logging.WARNING)
    mt = ModelType.SERVER if MODEL == "server" else ModelType.MOBILE
    eng = RapidOCR(params={"Det.ocr_version": OCRVersion.PPOCRV5, "Det.model_type": ModelType.MOBILE,
                           "Rec.ocr_version": OCRVersion.PPOCRV5, "Rec.model_type": mt, "Global.use_cls": False,
                           "Global.log_level": "warning",
                           "EngineConfig.onnxruntime.intra_op_num_threads": THREADS})


def work(p):
    out = os.path.join(OUTDIR, "p%04d.json" % p)
    if os.path.exists(out):
        return p, 0
    t = time.time()
    r = eng(img_path(p))
    lines = []
    if r.txts:
        for b, s, c in zip(r.boxes, r.txts, r.scores):
            lines.append({"box": [[round(float(x)), round(float(y))] for x, y in b], "text": s, "score": round(float(c), 4)})
    with open(out + ".tmp", "w", encoding="utf-8") as f:
        json.dump({"pdf_page": p, "model": "PP-OCRv5_%s_rec+PP-OCRv5_mobile_det" % MODEL, "lines": lines}, f, ensure_ascii=False)
    os.replace(out + ".tmp", out)
    return p, time.time() - t


if __name__ == "__main__":
    os.makedirs(OUTDIR, exist_ok=True)
    a = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    b = int(sys.argv[3]) if len(sys.argv) > 3 else N_PAGES
    pages = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else range(a, b + 1)
    t0 = time.time()
    with Pool(WORKERS, initializer=init) as pool:
        for i, (p, dt) in enumerate(pool.imap_unordered(work, pages)):
            if i % 50 == 0:
                print(i, p, round(dt, 1), round(time.time() - t0), flush=True)
    print("done", round(time.time() - t0))
