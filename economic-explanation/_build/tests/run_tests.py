"""Run the retrieval test set for the economic-explanation skill.

Each test in test_set.json is a question with a known answer, run as a cheung.py command; the test passes when every
expected string is in the output (within the first N lines if the test says `within`) and no `absent` string is.
Run it after any rebuild of the page index, the case bank, the glossary, the crosswalk, the moves or cheung.py.

  run_tests.py              run all; prints failures and a count; exit code 1 if any fail
  run_tests.py --list       the questions
  run_tests.py --id D05     run one test and show its output
  run_tests.py --skill DIR  test another copy of the skill (default: ~/.claude/skills/economic-explanation)
"""
import importlib.util, io, json, os, sys
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))


def load(skill):
    spec = importlib.util.spec_from_file_location("cheung", os.path.join(skill, "scripts", "cheung.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def output(cheung, skill, t):
    if "file" in t:
        return open(os.path.join(skill, t["file"]), encoding="utf-8").read()
    buf = io.StringIO()
    with redirect_stdout(buf):
        cheung.run(*t["args"])
    return buf.getvalue()


def judge(t, out):
    head = "\n".join(out.splitlines()[:t["within"]]) if t.get("within") else out
    missing = [e for e in t.get("expect", []) if e not in head]
    present = [e for e in t.get("absent", []) if e in out]
    if t.get("max_description"):                       # the skill header: Claude Science caps the description and reads it as strict YAML
        d = next((l[len("description: "):] for l in out.splitlines() if l.startswith("description: ")), "")
        if not d or len(d) > t["max_description"]:
            missing.append("a description of at most %d characters (it is %d)" % (t["max_description"], len(d)))
        if ": " in d or " #" in d:
            present.append("a colon-space or space-hash in the description, which strict YAML rejects")
    return missing, present


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    skill = os.path.join(os.path.expanduser("~"), ".claude", "skills", "economic-explanation")
    if not os.path.exists(os.path.join(skill, "scripts", "cheung.py")):      # a clone not yet linked: use its own copy
        skill = os.path.normpath(os.path.join(HERE, "..", "..", "..", "skills", "economic-explanation"))
    if "--skill" in argv:
        skill = argv[argv.index("--skill") + 1]
    tests = json.load(open(os.path.join(HERE, "test_set.json"), encoding="utf-8"))["tests"]
    if "--list" in argv:
        for t in tests:
            print("%s  %-11s %-9s %s" % (t["id"], t["kind"], t["basis"], t["question"]))
        return 0
    cheung = load(skill)
    if "--id" in argv:
        t = next(x for x in tests if x["id"] == argv[argv.index("--id") + 1])
        out = output(cheung, skill, t)
        print(out)
        print("---- %s: %s" % (t["id"], "PASS" if judge(t, out) == ([], []) else "FAIL %s" % (judge(t, out),)))
        return 0
    failed = 0
    for t in tests:
        try:
            out = output(cheung, skill, t)
            missing, present = judge(t, out)
        except Exception as e:                                    # a crash is a failure, not a stop
            out, missing, present = "", ["(crashed: %s: %s)" % (type(e).__name__, e)], []
        if missing or present:
            failed += 1
            what = "cheung.py " + " ".join(t["args"]) if "args" in t else t["file"]
            print("FAIL %s  %s\n     %s" % (t["id"], t["question"], what))
            if missing:
                print("     not found%s: %s" % (" in the first %d lines" % t["within"] if t.get("within") else "", " | ".join(missing)))
            if present:
                print("     should not appear: %s" % " | ".join(present))
            first = out.strip().splitlines()[:1]
            print("     output began: %s" % (first[0][:110] if first else "(nothing)"))
    by = {}
    for t in tests:
        by[t["basis"]] = by.get(t["basis"], 0) + 1
    print("%d of %d tests passed (%s)" % (len(tests) - failed, len(tests), ", ".join("%d %s" % (n, b) for b, n in sorted(by.items()))))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
