import json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from PIL import Image, ImageDraw, ImageFont
plt.rcParams["font.family"] = "DejaVu Sans"
S = json.load(open("evidence/summary.json"))

# 1. heatmap risiko
feat = {"R01":(5,5),"R02":(3,4),"R03":(4,4),"R04":(3,5),"R05":(4,4),"R06":(3,3),"R07":(2,5),"R08":(3,2),"R09":(3,3),"R10":(4,4),"R11":(2,3),"R12":(3,5)}
fig, ax = plt.subplots(figsize=(5.2, 4.2))
for L in range(1, 6):
    for I in range(1, 6):
        sc = L*I; col = "#F8CBAD" if sc >= 15 else ("#FFE699" if sc >= 8 else "#C6E0B4")
        ax.add_patch(plt.Rectangle((I-.5, L-.5), 1, 1, fc=col, ec="white"))
cells = {}
for k, (L, I) in feat.items(): cells.setdefault((L, I), []).append(k)
for (L, I), ks in cells.items():
    ax.text(I, L, "\n".join(ks) if len(ks) < 4 else " ".join(ks[:2])+"\n"+" ".join(ks[2:]), ha="center", va="center", fontsize=7.5, fontweight="bold")
ax.set_xlim(.5, 5.5); ax.set_ylim(.5, 5.5); ax.set_xticks(range(1, 6)); ax.set_yticks(range(1, 6))
ax.set_xlabel("Impact (I)"); ax.set_ylabel("Likelihood (L)"); ax.set_title("Matriks Risiko Fitur KRS (High / Medium / Low)", fontsize=10)
plt.tight_layout(); plt.savefig("fig/heatmap.png", dpi=170); plt.close()

# 2. hasil per build
fig, ax = plt.subplots(figsize=(5.6, 3.2))
b = ["v1.0", "v1.1-rc", "v1.2"]
p = [S[f"{x}_full"]["total"] - S[f"{x}_full"]["fail"] for x in b]; f = [S[f"{x}_full"]["fail"] for x in b]
ax.bar(b, p, color="#70AD47", label="PASS"); ax.bar(b, f, bottom=p, color="#C00000", label="FAIL")
for i, (pp, ff) in enumerate(zip(p, f)):
    ax.text(i, pp/2, str(pp), ha="center", color="white", fontweight="bold")
    if ff: ax.text(i, pp+ff/2, str(ff), ha="center", color="white", fontweight="bold")
ax.set_ylabel("Jumlah kasus uji"); ax.set_title("Hasil eksekusi 29 kasus uji per build", fontsize=10); ax.legend(loc="lower right")
plt.tight_layout(); plt.savefig("fig/hasil_build.png", dpi=170); plt.close()

# 3. pipeline
fig, ax = plt.subplots(figsize=(7.2, 1.9)); ax.axis("off")
steps = ["1. Analisis\nrisiko (RBT)", "2. Desain\ntest case", "3. Eksekusi\n(pytest)", "4. Fault\nlocalization", "5. Bug\nreport", "6. Regresi\notomatis", "7. Integrasi\n& E2E"]
for i, s in enumerate(steps):
    x = i * 1.02
    ax.add_patch(FancyBboxPatch((x, .2), .9, .6, boxstyle="round,pad=0.02", fc="#DEEAF6", ec="#1F3864"))
    ax.text(x+.45, .5, s, ha="center", va="center", fontsize=7.5)
    if i < len(steps)-1: ax.annotate("", xy=(x+1.0, .5), xytext=(x+.92, .5), arrowprops=dict(arrowstyle="->", color="#1F3864"))
ax.set_xlim(-.1, 7.2); ax.set_ylim(0, 1)
plt.tight_layout(); plt.savefig("fig/pipeline.png", dpi=170); plt.close()

# 4. bukti terminal (render log menjadi gambar)
def term(src, out, keep):
    lines = [l for l in open(src).read().splitlines() if keep(l)][:38]
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 13)
    w = 1000; h = 20 * len(lines) + 20
    im = Image.new("RGB", (w, h), (30, 30, 30)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        col = (255, 110, 110) if "FAILED" in l else ((120, 220, 120) if "PASSED" in l or "passed" in l else (220, 220, 220))
        d.text((10, 10 + 20*i), l[:125], font=f, fill=col)
    im.save(out)
term("evidence/v1.0_full.log", "fig/bukti_v10.png", lambda l: ("PASSED" in l or "FAILED" in l or "passed" in l) and "::" in l or "failed" in l and "passed" in l)
term("evidence/v1.1-rc_full.log", "fig/bukti_v11rc.png", lambda l: "FAILED" in l or " passed" in l or "failed" in l)
term("evidence/v1.2_full.log", "fig/bukti_v12.png", lambda l: "TOTAL" in l or " passed" in l or "Name " in l or "siakad_mini/app.py" in l)
print("ok")
