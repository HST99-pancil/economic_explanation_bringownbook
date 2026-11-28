"""Join a chapter that was read in parts (_build/cases/parts/raw_<ch>_part<N>.json) into raw_<ch>.json, and shift the
part checkers' verdicts (parts/verify_<ch>_part<N><x>.json, indices local to that part) onto the joined list as
verify_<ch><letter>.json. A part with a verify file directly in _build/cases (verify_<ch>a.json for part 1) is left as
it is when its indices already match the joined list. Usage: join_parts.py 5.2"""
import glob, json, os, re, sys

CASES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cases")
PARTS = os.path.join(CASES, "parts")


def load(p):
    return json.load(open(p, encoding="utf-8"))


def main(ch):
    parts = sorted(glob.glob(os.path.join(PARTS, "raw_%s_part*.json" % ch)),
                   key=lambda p: int(re.search(r"part(\d+)", p).group(1)))
    joined, offset = [], {}
    for p in parts:
        n = int(re.search(r"part(\d+)", p).group(1))
        offset[n] = len(joined)
        joined += load(p)
    json.dump(joined, open(os.path.join(CASES, "raw_%s.json" % ch), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    letters = iter("bcdefgh")
    for v in sorted(glob.glob(os.path.join(PARTS, "verify_%s_part*.json" % ch))):
        n = int(re.search(r"part(\d+)", v).group(1))
        d = load(v)
        for x in d.get("entries", []):
            x["index"] += offset[n]
        out = os.path.join(CASES, "verify_%s%s.json" % (ch, next(letters)))
        json.dump(d, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("%s -> %s (offset %d, %d verdicts)" % (os.path.basename(v), os.path.basename(out), offset[n], len(d.get("entries", []))))
    print("raw_%s.json: %d entries from %d parts" % (ch, len(joined), len(parts)))


if __name__ == "__main__":
    main(sys.argv[1])
