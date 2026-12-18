"""Demo bug untuk tangkapan layar. Pemakaian:  py demo_bug.py BUG-01 v1.0
Menjalankan server Flask sungguhan (HTTP asli), memainkan skenario bug, lalu mencetak tiap request dan respons."""
import json, sys, threading, time, urllib.request, urllib.error, platform
from werkzeug.serving import make_server
from siakad_mini.app import create_app, ALL_V10_BUGS

BUILDS = {"v1.0": ALL_V10_BUGS, "v1.1-rc": frozenset({"REG-01"}), "v1.2": frozenset()}
USERS = {"Ani": ("2021001", "pass1"), "Budi": ("2021002", "pass2"), "Dewi": ("2021004", "pass4"),
         "M10": ("2021010", "pw"), "M11": ("2021011", "pw"), "M12": ("2021012", "pw"), "M13": ("2021013", "pw")}
E = lambda c: ("POST", "/api/krs", {"course_code": c})
D = lambda c: ("DELETE", f"/api/krs/{c}", None)
G = lambda p: ("GET", p, None)
SCEN = {
 "BUG-01": [("M10", *E("IF101")), ("M11", *E("IF101")), ("M12", *E("IF101")), ("M13", *E("IF101")), (None, *G("/api/courses"))],
 "BUG-02": [("Budi", *E("MK201")), ("Budi", *E("MK202")), ("Budi", *E("MK203")), ("Budi", *E("MK204"))],
 "BUG-03": [("Ani", *E("IF101")), ("Ani", *E("IF102")), ("Ani", *G("/api/krs"))],
 "BUG-04": [("Ani", *E("IF103")), ("Ani", *E("IF103"))],
 "BUG-05": [("Dewi", *G("/api/billing/status")), ("Dewi", *E("IF103"))],
 "BUG-06": [("Ani", *E("IF103")), ("Ani", *D("IF103")), (None, *G("/api/courses"))],
 "BUG-07": [("Ani", *E("XX999"))],
 "REG-01": [("Ani", *E("IF103")), ("Ani", *D("IF103")), ("Ani", *E("IF103"))],
}
if len(sys.argv) != 3 or sys.argv[1] not in SCEN or sys.argv[2] not in BUILDS:
    sys.exit("Pemakaian: py demo_bug.py <BUG-01..BUG-07|REG-01> <v1.0|v1.1-rc|v1.2>")
bug, build = sys.argv[1:]
srv = make_server("127.0.0.1", 5000, create_app(BUILDS[build])); threading.Thread(target=srv.serve_forever, daemon=True).start()
base = "http://127.0.0.1:5000"
def call(m, p, body, tok=None):
    h = {"Content-Type": "application/json"}
    if tok: h["Authorization"] = "Bearer " + tok
    rq = urllib.request.Request(base + p, data=json.dumps(body).encode() if body else None, headers=h, method=m)
    try:
        r = urllib.request.urlopen(rq); return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:80]
print("=" * 78); print(f" {bug} | build {build} | {platform.system()} {platform.release()} | Python {platform.python_version()}"); print("=" * 78)
toks = {}
for i, (who, m, p, body) in enumerate(SCEN[bug], 1):
    if who and who not in toks:
        toks[who] = json.loads(call("POST", "/api/login", dict(zip(("nim", "password"), USERS[who])))[1])["token"]
    st, out = call(m, p, body, toks.get(who))
    if p == "/api/courses":
        out = json.dumps({c["code"]: f'{c["enrolled"]}/{c["quota"]}' for c in json.loads(out) if c["code"] in ("IF101", "IF103")})
    print(f"\n[{i}] user: {who or '-'}\n    {m} {p} {json.dumps(body) if body else ''}\n    STATUS : {st}\n    RESPONS: {out}")
time.sleep(0.3); print("\n" + "=" * 78)
