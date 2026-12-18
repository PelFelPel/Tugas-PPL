"""Menjalankan seluruh suite + paket regresi pada tiap build; menyimpan JUnit XML, log, coverage, dan ringkasan JSON."""
import json, os, subprocess, sys, xml.etree.ElementTree as ET

BUILDS = ["v1.0", "v1.1-rc", "v1.2"]
os.makedirs("evidence", exist_ok=True)
summary = {}
for b in BUILDS:
    env = dict(os.environ, BUILD=b)
    for suite, extra in (("full", []), ("regression", ["-m", "regression"])):
        tag = f"{b}_{suite}"
        xml = f"evidence/{tag}.xml"
        cmd = [sys.executable, "-m", "pytest", "-v", "-p", "no:cacheprovider", f"--junitxml={xml}",
               "--cov=siakad_mini", "--cov-branch", "--cov-report=term-missing"] + extra
        out = subprocess.run(cmd, env=env, capture_output=True, text=True).stdout
        open(f"evidence/{tag}.log", "w").write(out)
        root = ET.parse(xml).getroot()
        ts = root if root.tag == "testsuite" else root.find("testsuite")
        cases = {}
        for tc in ts.iter("testcase"):
            tcid = tc.get("name").split("_")[1]
            status = "FAIL" if tc.find("failure") is not None or tc.find("error") is not None else "PASS"
            cases[tcid] = {"status": status, "time": float(tc.get("time"))}
        cov = [l for l in out.splitlines() if l.startswith("TOTAL")]
        summary[tag] = {"total": len(cases), "fail": sum(c["status"] == "FAIL" for c in cases.values()),
                        "duration": float(ts.get("time")), "cov_line": cov[0] if cov else "", "cases": cases}
json.dump(summary, open("evidence/summary.json", "w"), indent=1)
for k, v in summary.items():
    print(k, v["total"], "fail", v["fail"], round(v["duration"], 2), v["cov_line"])
