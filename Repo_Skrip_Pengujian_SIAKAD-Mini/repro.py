"""Mereproduksi tiap bug pada build yang relevan dan menyimpan respons nyata sebagai bukti (evidence/repro.json)."""
import json
from siakad_mini.app import create_app, ALL_V10_BUGS

USERS = {"Ani": ("2021001", "pass1"), "Budi": ("2021002", "pass2"), "Citra": ("2021003", "pass3"), "Dewi": ("2021004", "pass4"),
         "M10": ("2021010", "pw"), "M11": ("2021011", "pw"), "M12": ("2021012", "pw"), "M13": ("2021013", "pw")}

def run(bugs, steps):
    app = create_app(bugs); cl = app.test_client(); hdr = {}; out = []
    def tok(u):
        if u not in hdr:
            r = cl.post("/api/login", json=dict(zip(("nim", "password"), USERS[u]))); hdr[u] = {"Authorization": "Bearer " + r.get_json()["token"]}
        return hdr[u]
    for who, m, path, body in steps:
        h = tok(who) if who else {}
        r = cl.open(path, method=m, json=body, headers=h)
        j = r.get_json(silent=True)
        out.append({"user": who, "req": f"{m} {path}" + (f" {json.dumps(body)}" if body else ""), "status": r.status_code, "body": j if j is not None else r.get_data(as_text=True)[:60]})
    return out

E = lambda c: ("POST", "/api/krs", {"course_code": c})
CASES = {
 "BUG-01": ("v1.0", [("M10",*E("IF101")),("M11",*E("IF101")),("M12",*E("IF101")),("M13",*E("IF101")),(None,"GET","/api/courses",None)]),
 "BUG-02": ("v1.0", [("Budi",*E("MK201")),("Budi",*E("MK202")),("Budi",*E("MK203")),("Budi",*E("MK204"))]),
 "BUG-03": ("v1.0", [("Ani",*E("IF101")),("Ani",*E("IF102"))]),
 "BUG-04": ("v1.0", [("Ani",*E("IF103")),("Ani",*E("IF103"))]),
 "BUG-05": ("v1.0", [("Dewi","GET","/api/billing/status",None),("Dewi",*E("IF103"))]),
 "BUG-06": ("v1.0", [("Ani",*E("IF103")),("Ani","DELETE","/api/krs/IF103",None),(None,"GET","/api/courses",None)]),
 "BUG-07": ("v1.0", [("Ani",*E("XX999"))]),
 "REG-01": ("v1.1-rc", [("Ani",*E("IF103")),("Ani","DELETE","/api/krs/IF103",None),("Ani",*E("IF103"))]),
}
B = {"v1.0": ALL_V10_BUGS, "v1.1-rc": frozenset({"REG-01"}), "v1.2": frozenset()}
res = {}
for k, (build, steps) in CASES.items():
    only = frozenset({k}) if k != "REG-01" else B["v1.1-rc"]
    res[k] = {"build": build, "actual": run(only, steps), "fixed": run(B["v1.2"], steps)}
    for s in res[k]["actual"]:
        if s["req"] == "GET /api/courses":
            s["body"] = {x["code"]: f'{x["enrolled"]}/{x["quota"]}' for x in s["body"] if x["code"] in ("IF101", "IF103")}
    for s in res[k]["fixed"]:
        if s["req"] == "GET /api/courses":
            s["body"] = {x["code"]: f'{x["enrolled"]}/{x["quota"]}' for x in s["body"] if x["code"] in ("IF101", "IF103")}
json.dump(res, open("evidence/repro.json", "w"), indent=1, ensure_ascii=False)
for k, v in res.items():
    print(k, [(s["status"]) for s in v["actual"]], "| fixed:", [s["status"] for s in v["fixed"]])
