import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.utils import get_column_letter

S = json.load(open("evidence/summary.json"))
FL = json.load(open("evidence/fault_localization.json"))
A = "Arial"
HDR = PatternFill("solid", fgColor="1F3864"); HF = Font(name=A, bold=True, color="FFFFFF", size=10)
BASE = Font(name=A, size=10); BLUE = Font(name=A, size=10, color="0000FF"); BOLD = Font(name=A, size=10, bold=True)
thin = Side(style="thin", color="BFBFBF"); BRD = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical="top")

wb = Workbook()

def sheet(ws, headers, rows, widths, blue_cols=()):
    ws.append(headers)
    for c in ws[1]:
        c.font, c.fill, c.alignment, c.border = HF, HDR, Alignment(wrap_text=True, vertical="center", horizontal="center"), BRD
    for r in rows:
        ws.append(r)
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font = BLUE if c.column in blue_cols else BASE
            c.alignment, c.border = WRAP, BRD
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"

# ---------------- Sheet 1: Matriks RBT ----------------
ws = wb.active; ws.title = "Matriks_RBT"
feat = [
 ("R01","Validasi kuota kelas","KRS + Katalog","Overbooking kelas; KRS-war memicu kuota terlewati",5,5,3),
 ("R02","Batas SKS berdasarkan IPK","KRS","Mahasiswa mendapat batas SKS salah (terutama nilai batas IPK)",3,4,4),
 ("R03","Deteksi bentrok jadwal","KRS","Dua kuliah beririsan waktu diterima",4,4,3),
 ("R04","Cek status UKT (Billing -> KRS)","Billing + KRS","Mahasiswa belum bayar tetap bisa mengisi KRS",3,5,4),
 ("R05","Drop MK & pemulihan kuota","KRS + Katalog","Kursi tidak kembali; data kuota tidak sinkron",4,4,4),
 ("R06","Pencegahan duplikasi MK","KRS","MK yang sama masuk dua kali ke KRS",3,3,3),
 ("R07","Autentikasi / sesi","Auth","Akses tanpa login atau login salah diterima",2,5,2),
 ("R08","Validasi input & penanganan error","KRS","Input tidak valid menyebabkan HTTP 500",3,2,2),
 ("R09","Ambil ulang MK setelah drop","KRS","Mahasiswa tidak bisa mengambil MK yang pernah di-drop",3,3,3),
 ("R10","Waktu respons saat beban","Seluruh sistem","Sistem melambat saat masa KRS",4,4,4),
 ("R11","Tampilan KRS & total SKS","KRS","Total SKS yang ditampilkan salah",2,3,2),
 ("R12","Pendaftaran MK (alur utama)","KRS","Alur utama pengisian KRS gagal",3,5,2),
]
ws.append(["Skala: L (Likelihood) 1-5, I (Impact) 1-5, D (Detectability) 1-5 dengan 5 = paling sulit terdeteksi. Skor Risiko = L x I. RPN = L x I x D. Level: High >= 15, Medium 8-14, Low < 8 (ambang pada sel J2:K2)."])
ws["A1"].font = Font(name=A, size=9, italic=True)
ws.append(["Ambang High / Medium ->", None, None, None, None, None, None, None, None, 15, 8])
ws["A2"].font = BOLD; ws["J2"].font = BLUE; ws["K2"].font = BLUE
hdr = ["ID","Fitur / Area Kritis","Modul","Skenario Kegagalan","L","I","D","Skor Risiko (LxI)","RPN (LxIxD)","Level Risiko","Peringkat RPN"]
ws.append(hdr)
for c in ws[3]:
    c.font, c.fill, c.alignment, c.border = HF, HDR, Alignment(wrap_text=True, horizontal="center", vertical="center"), BRD
for i, f in enumerate(feat):
    r = 4 + i
    ws.append(list(f) + [f"=E{r}*F{r}", f"=E{r}*F{r}*G{r}", f'=IF(H{r}>=$J$2,"High",IF(H{r}>=$K$2,"Medium","Low"))', f"=RANK(I{r},$I$4:$I${3+len(feat)})"])
for row in ws.iter_rows(min_row=4, max_row=3 + len(feat)):
    for c in row:
        c.font = BLUE if c.column in (5, 6, 7) else BASE
        c.alignment, c.border = WRAP, BRD
last = 3 + len(feat)
red, yel, grn = PatternFill("solid", bgColor="F8CBAD"), PatternFill("solid", bgColor="FFE699"), PatternFill("solid", bgColor="C6E0B4")
ws.conditional_formatting.add(f"J4:J{last}", CellIsRule(operator="equal", formula=['"High"'], fill=red))
ws.conditional_formatting.add(f"J4:J{last}", CellIsRule(operator="equal", formula=['"Medium"'], fill=yel))
ws.conditional_formatting.add(f"J4:J{last}", CellIsRule(operator="equal", formula=['"Low"'], fill=grn))
for i, w in enumerate([6, 30, 16, 48, 5, 5, 5, 12, 12, 12, 12], 1):
    ws.column_dimensions[get_column_letter(i)].width = w
ws.freeze_panes = "A4"
ws.append([]); ws.append(["Asumsi: nilai L, I, D adalah penilaian penguji berdasarkan konteks KRS (puncak beban saat awal semester); bukan data empiris institusi."])
ws.cell(ws.max_row, 1).font = Font(name=A, size=9, italic=True)

# ---------------- Sheet 2: Test Cases ----------------
tc = [
 ("TC01","R07","Login dengan kredensial valid","Fungsional","N","POST /api/login nim=2021001, pass1","200 + token"),
 ("TC02","R07","Login password salah","Fungsional","N","POST /api/login password salah","401"),
 ("TC03","R07","Isi KRS tanpa token","Fungsional","N","POST /api/krs tanpa header Authorization","401"),
 ("TC04","R12","Ambil MK valid (happy path)","Fungsional","Y","Login Ani; POST /api/krs IF103","201, total_sks=3"),
 ("TC05","R08","Kode MK tidak dikenal","Fungsional","N","POST /api/krs course_code=XX999","404 MK_TIDAK_DITEMUKAN (bukan 500)"),
 ("TC06","R08","Body kosong","Fungsional","N","POST /api/krs {}","400"),
 ("TC07","R06","Ambil MK yang sama dua kali","Fungsional","Y","POST IF103 dua kali","Kedua: 409 kode DUPLIKAT"),
 ("TC08","R03","Bentrok jam mulai identik","Fungsional","N","Ambil IF105 lalu IF106 (Rabu 08:00-10:30)","409"),
 ("TC09","R03","Bentrok irisan sebagian","Fungsional","Y","Ambil IF101 (08:00-10:30) lalu IF102 (09:00-11:30)","409"),
 ("TC10","R03","Jadwal menempel bukan bentrok (boundary)","Fungsional","N","IF103 (-10:30) lalu IF104 (10:30-)","Kedua 201"),
 ("TC11","R03","Hari berbeda jam sama","Fungsional","N","IF101 (Senin) dan IF103 (Selasa)","Kedua 201"),
 ("TC12","R01","Kuota penuh ditolak","Fungsional","Y","3 mhs mengambil IF101 (kuota 3), mhs ke-4 mencoba","Mhs ke-4: 409"),
 ("TC13","R01","Kursi terakhir masih bisa diambil (boundary)","Fungsional","N","2 mhs lalu mhs ke-3 pada kuota 3","201"),
 ("TC14","R02","Batas SKS IPK 3.50 = 24","Fungsional","N","Ani ambil 4 MK x 6 SKS lalu MK ke-5","4 pertama 201, ke-5 422"),
 ("TC15","R02","Batas SKS IPK tepat 3.00 = 24 (boundary)","Fungsional","Y","Budi (IPK 3.00) ambil 4 MK x 6 SKS","Semua 201"),
 ("TC16","R02","Batas SKS IPK 2.75 = 21","Fungsional","N","Eka ambil 18 SKS + 3 SKS, lalu +6 SKS","21 SKS 201; +6 SKS 422"),
 ("TC17","R02","Batas SKS IPK 2.40 = 18","Fungsional","N","Citra ambil 18 SKS lalu +3 SKS","+3 SKS 422"),
 ("TC18","R04","UKT belum lunas ditolak","Fungsional","Y","Dewi (BELUM_LUNAS) ambil IF103","403"),
 ("TC19","R05","Drop MK terdaftar","Fungsional","N","Ambil lalu DELETE /api/krs/IF103","200"),
 ("TC20","R05","Drop MK tidak terdaftar","Fungsional","N","DELETE /api/krs/IF103 tanpa mengambil","404"),
 ("TC21","R05","Jumlah peserta katalog bertambah","Integrasi","N","Ambil IF103; GET /api/courses","enrolled=1"),
 ("TC22","R05","Drop mengembalikan kuota katalog","Integrasi","Y","Ambil lalu drop; GET /api/courses","enrolled=0"),
 ("TC23","R11","Total SKS terbarui setelah drop","Integrasi","N","Ambil IF103, IF104; drop IF103; GET /api/krs","total_sks=3"),
 ("TC24","R09","Ambil ulang MK setelah drop","Integrasi","Y","Ambil, drop, ambil kembali IF103","201"),
 ("TC25","R04","Status Billing konsisten dengan KRS","Integrasi","N","GET billing Dewi; ambil MK; GET KRS","BELUM_LUNAS; 403; KRS kosong"),
 ("TC26","R05","Kursi hasil drop dapat dipakai mhs lain","Integrasi","Y","3 mhs penuh; mhs-4 ditolak; satu mhs drop; mhs-4 coba lagi","409 lalu 201"),
 ("TC27","R12","E2E alur KRS normal","Sistem (E2E)","N","Login, lihat katalog, ambil 3 MK, lihat KRS, drop 1","Total SKS 9 lalu 6; item IF101, IF105"),
 ("TC28","R01","E2E KRS-war 10 mhs, 3 kursi","Sistem (E2E)","Y","10 mhs berebut IF101 kuota 3","Tepat 3 berhasil; enrolled=3"),
 ("TC29","R10","Waktu respons 200 operasi","Performa","N","100x (ambil + drop)","Total < 2.0 detik"),
]
ws2 = wb.create_sheet("Test_Cases")
rows = []
for i, t in enumerate(tc):
    r = 2 + i
    rows.append([t[0], t[1], t[2], t[3],
                 f'=INDEX(Matriks_RBT!$J$4:$J${last},MATCH(B{r},Matriks_RBT!$A$4:$A${last},0))',
                 t[5], t[6], f'=IF(D{r}="Fungsional","pytest (API)",IF(D{r}="Integrasi","pytest (integrasi)",IF(D{r}="Performa","pytest (timing)","pytest (E2E)")))',
                 t[4], f"tests/test_siakad.py::test_{t[0]}_*"])
sheet(ws2, ["ID TC","Fitur (RBT)","Judul Kasus Uji","Jenis","Prioritas (dari RBT)","Langkah","Hasil Diharapkan","Tools","Masuk Paket Regresi (Y/N)","Skrip"], rows,
      [8, 10, 40, 14, 14, 50, 36, 18, 14, 42], blue_cols=(1, 2, 3, 4, 6, 7, 9))
ws2.append([]); ws2.append(["Kriteria paket regresi: kasus uji area High-risk, serta kasus uji yang memverifikasi perbaikan bug (mis. TC07, TC15, TC24)."])
ws2.cell(ws2.max_row, 1).font = Font(name=A, size=9, italic=True)
tcl = 1 + len(tc)
ws2.conditional_formatting.add(f"E2:E{tcl}", CellIsRule(operator="equal", formula=['"High"'], fill=red))
ws2.conditional_formatting.add(f"E2:E{tcl}", CellIsRule(operator="equal", formula=['"Medium"'], fill=yel))
ws2.conditional_formatting.add(f"E2:E{tcl}", CellIsRule(operator="equal", formula=['"Low"'], fill=grn))

# ---------------- Sheet 3: Hasil Eksekusi ----------------
ws3 = wb.create_sheet("Hasil_Eksekusi")
rows = []
for t in tc:
    k = t[0]
    rows.append([k, S["v1.0_full"]["cases"][k]["status"], S["v1.1-rc_full"]["cases"][k]["status"], S["v1.2_full"]["cases"][k]["status"],
                 round(S["v1.0_full"]["cases"][k]["time"], 4), t[4]])
sheet(ws3, ["ID TC","v1.0","v1.1-rc","v1.2","Waktu eksekusi v1.0 (detik)","Paket Regresi"], rows, [10, 10, 10, 10, 22, 14], blue_cols=(2, 3, 4, 5, 6))
for col in "BCD":
    ws3.conditional_formatting.add(f"{col}2:{col}{tcl}", CellIsRule(operator="equal", formula=['"FAIL"'], fill=red))
    ws3.conditional_formatting.add(f"{col}2:{col}{tcl}", CellIsRule(operator="equal", formula=['"PASS"'], fill=grn))
ws3.append([]); ws3.append(["Sumber: evidence/*.xml (JUnit) hasil `python run_all.py`; waktu per TC dari atribut `time`."])
ws3.cell(ws3.max_row, 1).font = Font(name=A, size=9, italic=True)

# ---------------- Sheet 4: Bug Register ----------------
ws4 = wb.create_sheet("Bug_Register")
bugs = [
 ("BUG-01","Kuota kelas dapat terlampaui satu kursi (overbooking)","KRS","Critical","P1","TC12, TC26, TC28","v1.0","v1.1-rc","siakad_mini/app.py:159","Operator > seharusnya >= pada pengecekan kuota"),
 ("BUG-02","Mahasiswa IPK tepat 3.00 mendapat batas 21 SKS (seharusnya 24)","KRS","Major","P2","TC15","v1.0","v1.1-rc","siakad_mini/app.py:25","Kondisi batas ipk > 3.0, seharusnya >="),
 ("BUG-03","Bentrok jadwal hanya terdeteksi bila jam mulai identik","KRS","Major","P2","TC09","v1.0","v1.1-rc","siakad_mini/app.py:150","Uji kesamaan jam mulai menggantikan uji irisan interval"),
 ("BUG-04","MK duplikat tidak dicegah; ditolak dengan alasan keliru (JADWAL_BENTROK)","KRS","Minor","P3","TC07","v1.0","v1.1-rc","siakad_mini/app.py:138-140","Pengecekan duplikasi tidak ada; tertutup (masked) oleh cek bentrok"),
 ("BUG-05","Mahasiswa UKT belum lunas dapat mengisi KRS","Billing -> KRS","Critical","P1","TC18, TC25","v1.0","v1.1-rc","siakad_mini/app.py:133-136","Integrasi status UKT tidak dipanggil pada alur enroll"),
 ("BUG-06","Drop MK tidak mengurangi jumlah peserta (kursi bocor)","KRS -> Katalog","Major","P1","TC22, TC26*","v1.0","v1.1-rc","siakad_mini/app.py:184-185","enrolled tidak didekremen saat drop"),
 ("BUG-07","Kode MK tidak dikenal menyebabkan HTTP 500","KRS","Minor","P3","TC05","v1.0","v1.1-rc","siakad_mini/app.py:126","Akses dict langsung (KeyError), tanpa validasi"),
 ("REG-01","Regresi: MK yang pernah di-drop tidak bisa diambil lagi","KRS","Major","P2","TC24","v1.1-rc","v1.2","siakad_mini/app.py:141-142","Perbaikan BUG-04 memeriksa riwayat drop, bukan KRS aktif"),
]
sheet(ws4, ["ID","Ringkasan","Modul","Severity","Prioritas","Ditemukan oleh","Build ditemukan","Diperbaiki di","Lokasi kode","Akar masalah"], [list(b) for b in bugs],
      [9, 52, 14, 10, 10, 18, 14, 14, 24, 52], blue_cols=tuple(range(1, 11)))
ws4.append([]); ws4.append(["* Pada build v1.0 penuh, TC26 gagal lebih dulu karena BUG-01 (fault masking); perilaku BUG-06 terisolasi pada eksperimen cacat tunggal."])
ws4.cell(ws4.max_row, 1).font = Font(name=A, size=9, italic=True)

# ---------------- Sheet 5: Fault Localization ----------------
ws5 = wb.create_sheet("Fault_Localization")
rows = []
for k, v in FL.items():
    rows.append([k, ", ".join(v["failing"]), v["seed_line"], v["score"], v["n_lines"], v["rank_best"], v["rank_worst"], f"=G{len(rows)+2}/E{len(rows)+2}"])
sheet(ws5, ["Cacat (build cacat tunggal)","TC yang gagal","Baris cacat (app.py)","Skor Tarantula","Baris tereksekusi","Peringkat terbaik","Peringkat terburuk","EXAM terburuk (peringkat/jumlah baris)"], rows,
      [22, 22, 16, 14, 16, 14, 14, 20], blue_cols=tuple(range(1, 8)))
for r in range(2, 2 + len(rows)):
    ws5.cell(r, 8).number_format = "0.0%"
ws5.append([]); ws5.append(["Tarantula = (f/F) / ((f/F) + (p/P)); f,p = TC gagal/lulus yang mengeksekusi baris; F,P = total TC gagal/lulus. Ties dihitung pada kasus terburuk."])
ws5.cell(ws5.max_row, 1).font = Font(name=A, size=9, italic=True)

# ---------------- Sheet 6: Ringkasan ----------------
ws6 = wb.create_sheet("Ringkasan")
ws6.append(["Metrik","v1.0","v1.1-rc","v1.2","Keterangan"])
for c in ws6[1]:
    c.font, c.fill, c.border, c.alignment = HF, HDR, BRD, Alignment(horizontal="center")
n = tcl
def col(c): return f"Hasil_Eksekusi!${c}$2:${c}${n}"
rr = [
 ("Jumlah kasus uji (full)", f"=COUNTA({col('B')})", f"=COUNTA({col('C')})", f"=COUNTA({col('D')})", "Seluruh suite"),
 ("Lulus", f'=COUNTIF({col("B")},"PASS")', f'=COUNTIF({col("C")},"PASS")', f'=COUNTIF({col("D")},"PASS")', ""),
 ("Gagal", f'=COUNTIF({col("B")},"FAIL")', f'=COUNTIF({col("C")},"FAIL")', f'=COUNTIF({col("D")},"FAIL")', ""),
 ("Pass rate (full)", "=B3/B2", "=C3/C2", "=D3/D2", "Lulus / total"),
 ("Kasus uji paket regresi", f'=COUNTIF(Hasil_Eksekusi!$F$2:$F${n},"Y")', "=B6", "=B6", "Subset prioritas risiko"),
 ("Regresi: gagal", f'=COUNTIFS({col("B")},"FAIL",Hasil_Eksekusi!$F$2:$F${n},"Y")', f'=COUNTIFS({col("C")},"FAIL",Hasil_Eksekusi!$F$2:$F${n},"Y")', f'=COUNTIFS({col("D")},"FAIL",Hasil_Eksekusi!$F$2:$F${n},"Y")', ""),
 ("Pass rate regresi", "=(B6-B7)/B6", "=(C6-C7)/C6", "=(D6-D7)/D6", ""),
 ("Waktu eksekusi suite penuh (detik)", S["v1.0_full"]["duration"], S["v1.1-rc_full"]["duration"], S["v1.2_full"]["duration"], "Dari JUnit XML (nilai input)"),
 ("Waktu eksekusi paket regresi (detik)", S["v1.0_regression"]["duration"], S["v1.1-rc_regression"]["duration"], S["v1.2_regression"]["duration"], "Dari JUnit XML (nilai input)"),
 ("Cakupan (line+branch, %)", None, None, None, "Diisi di bawah"),
 ("Cacat terbuka pada build", '=COUNTIFS(Bug_Register!$G$2:$G$9,"v1.0")', '=COUNTIFS(Bug_Register!$H$2:$H$9,"v1.1-rc")+COUNTIFS(Bug_Register!$G$2:$G$9,"v1.1-rc")', 0, "Ditemukan pada build ini yang belum tertutup (v1.1-rc: BUG-01..07 diperbaiki, REG-01 baru)"),
 ("Ukuran kode (LOC fisik)", 188, 188, 188, "wc -l siakad_mini/app.py (input)"),
 ("Defect density (cacat/KLOC)", "=B12/(B13/1000)", "=C12/(C13/1000)", "=D12/(D13/1000)", "Cacat terbuka / KLOC"),
]
for r in rr:
    ws6.append(list(r))
cov = {b: float(S[f"{b}_full"]["cov_line"].split()[-1].rstrip("%")) for b in ("v1.0", "v1.1-rc", "v1.2")}
ws6["B11"], ws6["C11"], ws6["D11"] = cov["v1.0"], cov["v1.1-rc"], cov["v1.2"]
# Cacat terbuka: v1.1-rc hanya REG-01 (1), v1.0 tujuh (BUG-01..07)
ws6["B12"], ws6["C12"], ws6["D12"] = 7, 1, 0
ws6["E12"] = "v1.0: BUG-01..07 terdeteksi; v1.1-rc: hanya REG-01; v1.2: 0 (input dari Bug_Register)"
for row in ws6.iter_rows(min_row=2, max_row=len(rr) + 1):
    for c in row:
        c.font = BASE; c.border = BRD; c.alignment = WRAP
    for c in row[1:4]:
        if isinstance(c.value, (int, float)) and not isinstance(c.value, bool):
            c.font = BLUE
for r in (5, 8):
    for c in "BCD":
        ws6[f"{c}{r}"].number_format = "0.0%"
for r in (9, 10):
    for c in "BCD":
        ws6[f"{c}{r}"].number_format = "0.00"
for c in "BCD":
    ws6[f"{c}11"].number_format = "0.0"; ws6[f"{c}14"].number_format = "0.0"
for i, w in enumerate([40, 12, 12, 12, 70], 1):
    ws6.column_dimensions[get_column_letter(i)].width = w
ws6.append([]); ws6.append(["Cakupan: nilai TOTAL pytest-cov pada app.py. Cabang kode cacat tidak tereksekusi pada v1.2, sehingga persentase tidak sebanding antar-build."])
ws6.cell(ws6.max_row, 1).font = Font(name=A, size=9, italic=True)
wb.move_sheet("Ringkasan", offset=-5)
wb.save("Portofolio_RBT_TestCases.xlsx")
