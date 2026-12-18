"""Eksperimen isolasi cacat tunggal + Spectrum-Based Fault Localization (Tarantula)."""
import json, os, subprocess, sys, xml.etree.ElementTree as ET

SEED = {"BUG-01": 159, "BUG-02": 25, "BUG-03": 150, "BUG-04": 138, "BUG-05": 133,
        "BUG-06": 184, "BUG-07": 126, "REG-01": 141}
res = {}
for bug, line in SEED.items():
    env = dict(os.environ, BUGS=bug)
    subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--junitxml=evidence/_t.xml",
                    "--cov=siakad_mini", "--cov-report=json:evidence/_cov.json"], env=env, capture_output=True)
    ts = ET.parse("evidence/_t.xml").getroot()
    ts = ts if ts.tag == "testsuite" else ts.find("testsuite")
    status = {}
    for tc in ts.iter("testcase"):
        status[tc.get("name")] = tc.find("failure") is not None or tc.find("error") is not None
    failing = sorted(n.split("_")[1] for n, f in status.items() if f)
    cov = json.load(open("evidence/_cov.json"))
    f_tot = sum(status.values()); p_tot = len(status) - f_tot
    lines = {}
    for fn, data in cov["files"].items():
        if not fn.endswith("app.py"):
            continue
        for ln, ctxs in data["contexts"].items():
            f = p = 0
            for c in set(ctxs):
                name = c.split("|")[0].split(".")[-1]
                if name in status:
                    f += status[name]; p += (not status[name])
            lines[int(ln)] = (f, p)
    def tarantula(f, p):
        a = f / f_tot if f_tot else 0
        b = p / p_tot if p_tot else 0
        return a / (a + b) if (a + b) else 0
    score = {ln: tarantula(*fp) for ln, fp in lines.items() if fp != (0, 0)}
    s = score.get(line, 0)
    higher = sum(1 for v in score.values() if v > s)
    ties = sum(1 for v in score.values() if v == s)
    res[bug] = {"failing": failing, "seed_line": line, "score": round(s, 3), "n_lines": len(score),
                "rank_best": higher + 1, "rank_worst": higher + ties,
                "exam_worst_pct": round(100 * (higher + ties) / len(score), 1)}
    print(bug, res[bug])
json.dump(res, open("evidence/fault_localization.json", "w"), indent=1)
