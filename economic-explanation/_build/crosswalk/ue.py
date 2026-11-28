"""Command-line access to Alchian & Allen, Universal Economics (2018), through the universal-economics skill's kernel.

  ue.py toc                      the 42 chapters
  ue.py summary N                chapter N's summary (a finding aid, not the text)
  ue.py find TERMS... [--chapter N] [--k 8]   passages, best first, with anchors
  ue.py kb TERMS... [--k 8]      knowledge-base entries (definitions, propositions) with anchors
  ue.py read ANCHOR              the text of a paragraph or section anchor
  ue.py cite ANCHOR              the citation: Alchian & Allen, Universal Economics, ch. N §Section, p. X
"""
import glob, json, os, runpy, sys

sys.stdout.reconfigure(encoding="utf-8")
UE = os.environ.get("UE_DIR") or os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "universal-economics"))
for k, f in (("UE_CORPUS_PATH", "ue_corpus.json"), ("UE_KB_PATH", "universal_economics_kb.json"),
             ("UE_APPARATUS_PATH", "ue_apparatus_inventory.json")):
    os.environ.setdefault(k, os.path.join(UE, f))
pat = os.path.join(os.environ.get("APPDATA", ""), "Claude", "local-agent-mode-sessions", "skills-plugin", "*", "*",
                   "skills", "universal-economics", "kernel.py")
hits = sorted(glob.glob(pat), key=os.path.getmtime, reverse=True)
if not hits:
    sys.exit("universal-economics kernel.py not found")
g = runpy.run_path(hits[0])


def show(x):
    if isinstance(x, str):
        print(x)
    else:
        print(json.dumps(x, ensure_ascii=False, indent=1, default=str))


a = sys.argv[1:]
if not a:
    sys.exit(__doc__)
cmd, rest = a[0], a[1:]
opt = {}
for key in ("--chapter", "--k"):
    if key in rest:
        i = rest.index(key)
        opt[key] = int(rest[i + 1])
        del rest[i:i + 2]
q = " ".join(rest)
if cmd == "toc":
    for c in g["ue_toc"]():
        if q and str(c["chapter"]) != q:
            continue
        print("ch%d p.%s %s | %s" % (c["chapter"], c["page"], c["title"], "; ".join(
            "%s %s (p.%s)" % (s["anchor"], s["title"].title(), s["page"]) for s in c["sections"] if s["level"] == 1 or q)))
elif cmd == "summary":
    show(g["ue_chapter_summary"](int(q)))
elif cmd == "find":
    show(g["ue_find"](q, k=opt.get("--k", 8), chapter=opt.get("--chapter")))
elif cmd == "kb":
    show(g["ue_kb_find"](q, k=opt.get("--k", 8)))
elif cmd == "read":
    show(g["ue_read"](q))
elif cmd == "cite":
    show(g["ue_cite"](q))
else:
    sys.exit(__doc__)
