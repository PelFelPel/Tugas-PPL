import json
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether

S = json.load(open("evidence/summary.json")); FL = json.load(open("evidence/fault_localization.json")); RP = json.load(open("evidence/repro.json"))
ss = getSampleStyleSheet()
N = ParagraphStyle("N", parent=ss["Normal"], fontName="Helvetica", fontSize=10, leading=14, spaceAfter=5)
Ns = ParagraphStyle("Ns", parent=N, fontSize=8.6, leading=11, spaceAfter=0)
Cap = ParagraphStyle("Cap", parent=N, fontSize=8, textColor=colors.HexColor("#555555"), alignment=1)
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=13, textColor=colors.HexColor("#1F3864"), spaceBefore=8, spaceAfter=4)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=10.5, textColor=colors.HexColor("#2F5496"), spaceBefore=6, spaceAfter=3)
T = ParagraphStyle("T", parent=ss["Title"], fontName="Helvetica-Bold", fontSize=17, textColor=colors.HexColor("#1F3864"), spaceAfter=2)
Code = ParagraphStyle("Code", parent=N, fontName="Courier", fontSize=7.4, leading=9.4, backColor=colors.HexColor("#F2F2F2"), borderPadding=3, spaceAfter=5)
P = lambda t, s=N: Paragraph(t, s)
B = lambda items: [Paragraph("- " + i, ParagraphStyle("b", parent=N, leftIndent=12, firstLineIndent=-8, spaceAfter=2)) for i in items]

def tbl(data, widths, hdr=True, fs=8.2, zebra=True):
    rows = [[Paragraph(str(c), ParagraphStyle("c", parent=Ns, fontSize=fs, leading=fs + 2.2,
            textColor=colors.white if (hdr and i == 0) else colors.black, fontName="Helvetica-Bold" if (hdr and i == 0) else "Helvetica")) for c in r] for i, r in enumerate(data)]
    t = Table(rows, colWidths=[w * cm for w in widths], repeatRows=1 if hdr else 0)
    st = [("GRID", (0, 0), (-1, -1), .4, colors.HexColor("#BFBFBF")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]
    if hdr: st.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F3864")))
    if zebra:
        for i in range(1, len(data)):
            if i % 2 == 0: st.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F5F8FC")))
    t.setStyle(TableStyle(st)); return t

def img(path, w):
    from PIL import Image as PI
    iw, ih = PI.open(path).size
    return Image(path, width=w * cm, height=w * cm * ih / iw)

def footer(c, d):
    c.saveState(); c.setFont("Helvetica", 7.5); c.setFillColor(colors.grey)
    c.drawString(2 * cm, 1.1 * cm, d.title_footer); c.drawRightString(A4[0] - 2 * cm, 1.1 * cm, f"Halaman {d.page}"); c.restoreState()

def make(path, title, story):
    d = SimpleDocTemplate(path, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.7 * cm, bottomMargin=1.8 * cm, title=title, author="[Nama Mahasiswa]")
    d.title_footer = title
    d.build(story, onFirstPage=footer, onLaterPages=footer)

# ====================== LAPORAN UTAMA ======================
f10, f11, f12 = S["v1.0_full"], S["v1.1-rc_full"], S["v1.2_full"]
r10, r11, r12 = S["v1.0_regression"], S["v1.1-rc_regression"], S["v1.2_regression"]
st = []
st += [P("Desain Pembelajaran &amp; Laporan Riset Mini Pengujian Perangkat Lunak", T),
       P("<b>Pengujian Berbasis Risiko, Fault Localization, dan Regresi Otomatis pada Modul KRS SIAKAD-Mini</b>", ParagraphStyle("s", parent=N, fontSize=10.5, leading=14)),
       P("Mata Kuliah: Pengujian Perangkat Lunak | Pertemuan 7-11 | Pendekatan: Heutagogi (Self-Determined Learning)<br/>Nama / NIM: [isi nama dan NIM] | Kelompok: [individu / nama anggota] | Repositori: [tautan GitHub]", Ns), Spacer(1, 6)]

st += [P("A. Identifikasi Masalah &amp; Pemilihan Objek Sistem", H1),
 P("Objek yang dipilih adalah <b>modul Kartu Rencana Studi (KRS)</b> pada sistem informasi akademik, yang saya modelkan sebagai aplikasi proyek mandiri bernama <b>SIAKAD-Mini</b> (Python/Flask, REST API). Pengisian KRS saya pilih karena pola kegagalannya sangat dikenal mahasiswa: puncak beban di awal semester (&quot;KRS-war&quot;), kuota kelas terlampaui, bentrok jadwal yang lolos, dan mahasiswa yang belum membayar UKT tetap dapat mendaftar. Keputusan memakai aplikasi buatan sendiri diambil secara sadar (kategori <i>perangkat lunak proyek pengembangan mandiri</i> pada panduan) karena SIAKAD produksi tidak boleh diuji tanpa izin dan data produksi tidak boleh dimodifikasi. Seluruh cacat di aplikasi ini ditanam sendiri berdasarkan pola cacat yang lazim pada sistem pendaftaran; implikasinya pada validitas hasil dibahas di Bagian E.")]

st += [P("Desain Pembelajaran Mandiri (Heutagogi)", H2),
 P("Sebagai pembelajar mandiri saya menetapkan sendiri tujuan, strategi, dan indikator kemajuan untuk tiap pertemuan, lalu mengevaluasinya pada akhir proyek."),
 tbl([["Pertemuan", "Tujuan yang saya tetapkan", "Strategi belajar mandiri", "Indikator keberhasilan (mandiri)"],
  ["7 Tools", "Mampu menyiapkan lingkungan uji yang dapat diulang", "Membaca dokumentasi pytest/coverage, mencoba konfigurasi marker dan fixture, membuat smoke test", "Satu perintah menjalankan seluruh suite pada tiga build"],
  ["8 RBT", "Memprioritaskan pengujian secara terukur, bukan intuitif", "Menyusun skala L/I/D, menghitung skor dan RPN pada spreadsheet berformula", "Setiap kasus uji terhubung ke satu fitur beserta level risikonya"],
  ["9 Debugging", "Melokalisasi cacat dengan dua teknik dan membandingkannya", "Penelusuran manual dari gejala; eksperimen cacat tunggal dan Tarantula", "Setiap cacat memiliki lokasi baris, akar masalah, dan laporan yang dapat direproduksi"],
  ["10 Regresi", "Mengonversi kasus uji prioritas menjadi regresi otomatis", "Memilih subset berbasis risiko, memberi marker, membandingkan tiga build", "Paket regresi mendeteksi efek samping perbaikan"],
  ["11 Sistem &amp; Integrasi", "Menguji alur lintas-modul dan E2E", "Mendesain kasus yang melintasi dua endpoint dan skenario KRS-war", "Status kesiapan integrasi per build dapat dinyatakan secara terukur"]],
  [2.2, 4.3, 5.6, 4.9], fs=8)]

st += [P("B. Deskripsi Masalah", H1),
 P("<b>Latar belakang dan dampak.</b> KRS adalah gerbang administrasi akademik. Cacat pada kuota menimbulkan kelas melebihi kapasitas ruang; cacat pada status UKT merugikan institusi secara finansial; cacat pada batas SKS atau bentrok jadwal menghasilkan KRS yang harus dikoreksi manual oleh bagian akademik di masa sibuk. Dampaknya berlipat karena ribuan pengguna mengakses fitur yang sama dalam jendela waktu sempit."),
 P("<b>Ruang lingkup dan lingkungan.</b> Platform: layanan web (REST API, JSON). Modul: <i>Auth</i> (login dan token), <i>Katalog</i> (11 mata kuliah dengan kuota, SKS, jadwal), <i>KRS</i> (ambil/drop/lihat), <i>Billing</i> (status UKT). Penyimpanan: dalam memori per instans aplikasi, sehingga setiap kasus uji berjalan pada keadaan bersih. Aturan bisnis yang diuji: (1) kuota kelas; (2) batas SKS: IPK >= 3,00 maks. 24; 2,50-2,99 maks. 21; di bawah 2,50 maks. 18; (3) tidak boleh bentrok jadwal (jadwal yang hanya menempel bukan bentrok); (4) UKT harus lunas; (5) tidak boleh duplikat; (6) drop mengembalikan kursi. Lingkungan eksekusi: Python 3.12, Flask 3.1, pytest 9, pytest-cov."),
 P("<b>Pertanyaan penelitian.</b>"),
 *B(["<b>RQ1:</b> Apakah kasus uji berprioritas tinggi hasil Risk-Based Testing mendeteksi cacat berkeparahan tertinggi lebih awal dibanding kasus uji berprioritas rendah, dan seberapa efisien paket regresi (subset) dibanding suite penuh?",
     "<b>RQ2:</b> Apakah pengujian regresi otomatis dan pengujian integrasi antar-modul (Billing-KRS, KRS-Katalog) mampu memverifikasi perbaikan sekaligus mendeteksi efek samping perbaikan tersebut?"])]

st += [P("C. Rancangan Penelitian &amp; Strategi Pengujian", H1),
 P("<b>Pendekatan kuantitatif.</b> Metrik yang dikumpulkan otomatis dari keluaran JUnit XML dan pytest-cov: pass/fail rate per build, waktu eksekusi suite dan paket regresi, cakupan (line+branch), kepadatan cacat (cacat per KLOC), skor risiko L x I, dan Risk Priority Number (RPN = L x I x D). Untuk fault localization digunakan skor <i>Tarantula</i> dan ukuran EXAM (persentase baris yang harus diperiksa)."),
 P("<b>Pendekatan kualitatif.</b> Analisis akar masalah tiap cacat (dari gejala, ke endpoint, ke baris kode), evaluasi kejelasan laporan bug (langkah reproduksi dapat dijalankan ulang oleh pihak lain), serta analisis keandalan alur integrasi (apakah modul menghormati kontrak data satu sama lain)."),
 P("<b>Pemilihan tools dan alasan teknis.</b>")]
st += [tbl([["Tools", "Fungsi dalam proyek", "Alasan kesesuaian dengan objek uji"],
 ["pytest 9 + Flask test client", "Eksekusi kasus uji API, fixture, marker (functional / integration / e2e / regression)", "Objek uji berupa REST API tanpa UI; test client memanggil WSGI langsung sehingga cepat dan deterministik; marker memudahkan pemilihan paket regresi."],
  ["pytest-cov (coverage.py)", "Cakupan line+branch dan konteks per-tes untuk Tarantula", "Dynamic context memberi data baris yang dieksekusi tiap tes, bahan baku fault localization berbasis spektrum."],
  ["JUnit XML", "Rekam hasil dan durasi tiap kasus uji", "Format standar yang dapat dipasang pada CI (mis. GitHub Actions) tanpa perubahan."],
  ["Tidak dipakai: Selenium/Playwright, JMeter", "-", "Tidak ada UI; uji beban konkuren dicatat sebagai keterbatasan dan pekerjaan lanjutan (Bagian E)."]],
 [3.6, 5.4, 8], fs=7.6), Spacer(1, 5)]
st += [P("<b>Alur kerja pengujian (testing pipeline).</b>"), img("fig/pipeline.png", 16.8), P("Gambar 1. Alur pengujian: setiap iterasi build kembali ke langkah 3 sampai paket regresi bersih.", Cap)]

st += [PageBreak(), P("D. Eksekusi Bertahap Sesuai Materi Pertemuan 7-11", H1)]
st += [P("D.1 Instalasi &amp; Konfigurasi Tools (Pertemuan 7)", H2),
 P("Lingkungan disiapkan dengan <font face='Courier'>pip install flask pytest pytest-cov</font>, struktur proyek <font face='Courier'>siakad_mini/</font> (SUT), <font face='Courier'>tests/</font>, <font face='Courier'>run_all.py</font>, dan konfigurasi <font face='Courier'>pytest.ini</font> (daftar marker, <i>pythonpath</i>) serta <font face='Courier'>.coveragerc</font> (<i>branch</i>, <i>dynamic_context</i>). Untuk menguji tiga versi aplikasi secara berulang, <font face='Courier'>conftest.py</font> membaca variabel lingkungan <font face='Courier'>BUILD</font> sehingga build yang diuji dapat diganti tanpa mengubah skrip uji. <b>Smoke test</b> awal (TC01 login dan TC04 ambil MK valid) lulus pada ketiga build, menandakan environment dan fixture bekerja. Seluruh 29 kasus uji kemudian dibangun dan dijalankan dengan satu perintah (<font face='Courier'>python run_all.py</font>)."),
 P("D.2 Pengujian Berbasis Risiko (Pertemuan 8)", H2),
 P("Dua belas area fitur dinilai dengan Likelihood (L), Impact (I), dan Detectability (D) skala 1-5. Skor risiko = L x I (High >= 15, Medium 8-14, Low < 8); RPN = L x I x D. Peringkat RPN tertinggi: kuota kelas R01 (75), integrasi drop-kuota R05 dan performa R10 (64), status UKT R04 (60), bentrok jadwal R03 dan batas SKS R02 (48). Dari 29 kasus uji, 17 berprioritas High, 9 Medium, 3 Low. Penilaian L/I/D adalah penilaian penguji, bukan data empiris institusi (asumsi tercatat pada berkas xlsx).")]
st += [Table([[img("fig/heatmap.png", 7.6), tbl([["Fitur", "L", "I", "Skor", "RPN", "Level"],
  ["R01 Kuota kelas", 5, 5, 25, 75, "High"], ["R05 Drop &amp; kuota", 4, 4, 16, 64, "High"], ["R10 Performa", 4, 4, 16, 64, "High"],
  ["R03 Bentrok jadwal", 4, 4, 16, 48, "High"], ["R04 Status UKT", 3, 5, 15, 60, "High"], ["R12 Alur utama", 3, 5, 15, 30, "High"],
  ["R02 Batas SKS", 3, 4, 12, 48, "Med"], ["R07 Autentikasi", 2, 5, 10, 20, "Med"], ["R06 Duplikasi", 3, 3, 9, 27, "Med"],
  ["R09 Ambil ulang", 3, 3, 9, 27, "Med"], ["R08 Validasi input", 3, 2, 6, 12, "Low"], ["R11 Total SKS", 2, 3, 6, 12, "Low"]],
  [3.1, .6, .6, .9, .9, 1.1], fs=7)]], colWidths=[8 * cm, 9 * cm], style=TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")])),
 P("Gambar 2 dan tabel: matriks risiko dan peringkat fitur. Matriks lengkap dan pemetaan 29 kasus uji ke fitur ada pada berkas xlsx.", Cap)]

st += [P("Katalog kasus uji (29 kasus; skrip lengkap pada repositori dan xlsx)", H2),
 tbl([["Kelompok", "Kasus uji", "Jumlah", "Prioritas dominan"],
  ["Autentikasi dan input", "TC01-TC03, TC05-TC06", "5", "Medium / Low"],
  ["Alur utama dan duplikasi", "TC04, TC07", "2", "High / Medium"],
  ["Bentrok jadwal (termasuk boundary menempel)", "TC08-TC11", "4", "High"],
  ["Kuota kelas (termasuk kursi terakhir)", "TC12-TC13", "2", "High"],
  ["Batas SKS per rentang IPK (boundary 3,00)", "TC14-TC17", "4", "Medium"],
  ["Status UKT", "TC18", "1", "High"],
  ["Drop dan sinkronisasi Katalog", "TC19-TC23", "5", "High / Low"],
  ["Integrasi lintas-modul dan ambil ulang", "TC24-TC26", "3", "High / Medium"],
  ["Sistem end-to-end dan performa", "TC27-TC29", "3", "High"]], [6.4, 4.2, 1.8, 4.6], fs=8),
 Spacer(1, 4)]

st += [P("D.3 Uji Coba, Fault Localization &amp; Bug Reporting (Pertemuan 9)", H2),
 P(f"Eksekusi build <b>v1.0</b> menghasilkan <b>{f10['fail']} dari {f10['total']}</b> kasus uji gagal (pass rate {100*(f10['total']-f10['fail'])/f10['total']:.1f}%). Sepuluh kegagalan itu berakar pada <b>7 cacat</b> (BUG-01 sampai BUG-07). Bukti log eksekusi ada pada Gambar 3.")]
st += [img("fig/bukti_v10.png", 14.5), P("Gambar 3. Bukti eksekusi build v1.0 (keluaran pytest -v).", Cap),
 P("<b>Teknik fault localization.</b> (1) <i>Manual</i>: gejala pada tes yang gagal dipetakan ke endpoint, lalu aturan bisnis, lalu baris kode; contoh BUG-07, <i>stack trace</i> pada log menunjuk langsung <font face='Courier'>KeyError: 'XX999'</font> di <font face='Courier'>app.py:126</font>. (2) <i>Spectrum-based (Tarantula)</i>: untuk tiap cacat dibuat build cacat tunggal, kemudian tiap baris diberi skor berdasarkan proporsi tes gagal dan lulus yang mengeksekusinya."),
 tbl([["Cacat", "TC gagal (cacat tunggal)", "Baris cacat", "Skor", "Peringkat (terbaik-terburuk)", "EXAM terburuk"]] +
     [[k, ", ".join(v["failing"]), v["seed_line"], v["score"], f"{v['rank_best']} - {v['rank_worst']} dari {v['n_lines']}", f"{v['exam_worst_pct']}%"] for k, v in FL.items()],
     [1.8, 3.6, 1.8, 1.4, 4.6, 2.2], fs=7.6), Spacer(1, 3),
 P("<b>Temuan.</b> Tarantula efektif ketika kode cacat memicu jalur eksekusi yang khas pada tes gagal (BUG-07: peringkat 1-2; BUG-03: 1-3; BUG-06: 1-4; EXAM di bawah 6%). Teknik ini lemah untuk <i>cacat omisi</i> dan kondisi yang dilalui semua tes (BUG-02, BUG-04, BUG-05, REG-01 dengan EXAM 27-36%), karena baris yang salah tidak membedakan tes lulus dan gagal; pada kasus ini penelusuran manual dari aturan bisnis tetap diperlukan. Dua fenomena penting: <b>(a) fault masking BUG-04</b>: pada v1.0, tes duplikasi awal saya (hanya memeriksa status 409) lulus karena cek bentrok jadwal menolak MK duplikat dengan alasan keliru; cacat baru terdeteksi setelah asersi diperketat ke kode galat <font face='Courier'>DUPLIKAT</font>; <b>(b) masking BUG-06 oleh BUG-01</b> pada TC26 di build penuh; perilaku BUG-06 hanya terisolasi pada eksperimen cacat tunggal."),
 P("<b>Bug report terstandar.</b> Delapan laporan bug lengkap (langkah reproduksi, expected vs actual, severity/priority, lokasi kode, bukti respons API nyata) ada pada dokumen terpisah <i>Laporan_Bug.pdf</i>. Ringkasan:"),
 tbl([["ID", "Ringkasan", "Severity / Prioritas", "Ditemukan oleh"],
  ["BUG-01", "Overbooking: kuota dapat terlampaui satu kursi", "Critical / P1", "TC12, TC28"],
  ["BUG-05", "UKT belum lunas tetap bisa mengisi KRS", "Critical / P1", "TC18, TC25"],
  ["BUG-06", "Drop tidak mengembalikan kursi (kuota bocor)", "Major / P1", "TC22"],
  ["BUG-02", "IPK tepat 3,00 mendapat batas 21 SKS", "Major / P2", "TC15"],
  ["BUG-03", "Bentrok jadwal hanya jika jam mulai identik", "Major / P2", "TC09"],
  ["BUG-04", "Duplikasi tidak dicegah (ditolak dengan alasan keliru)", "Minor / P3", "TC07"],
  ["BUG-07", "Kode MK tidak dikenal menghasilkan HTTP 500", "Minor / P3", "TC05"],
  ["REG-01", "Regresi: MK yang pernah di-drop tidak bisa diambil lagi", "Major / P2", "TC24 (v1.1-rc)"]], [1.6, 8.4, 3.3, 3.7], fs=7.6)]

st += [P("D.4 Pengujian Regresi Otomatis (Pertemuan 10)", H2),
 P("Paket regresi terdiri atas 10 kasus uji (34% dari suite) yang diberi marker <font face='Courier'>regression</font>: kasus uji area High-risk dan kasus uji yang memverifikasi perbaikan bug (TC04, 07, 09, 12, 15, 18, 22, 24, 26, 28). Setelah simulasi perbaikan <b>v1.1-rc</b> (ketujuh cacat diperbaiki) paket dijalankan ulang secara otomatis."),
 tbl([["Metrik", "v1.0", "v1.1-rc", "v1.2"],
  ["Suite penuh: gagal / total", f"{f10['fail']} / {f10['total']}", f"{f11['fail']} / {f11['total']}", f"{f12['fail']} / {f12['total']}"],
  ["Pass rate suite penuh", f"{100*(f10['total']-f10['fail'])/f10['total']:.1f}%", f"{100*(f11['total']-f11['fail'])/f11['total']:.1f}%", "100%"],
  ["Paket regresi: gagal / total", f"{r10['fail']} / {r10['total']}", f"{r11['fail']} / {r11['total']}", f"{r12['fail']} / {r12['total']}"],
  ["Pass rate paket regresi", f"{100*(r10['total']-r10['fail'])/r10['total']:.0f}%", f"{100*(r11['total']-r11['fail'])/r11['total']:.0f}%", "100%"],
  ["Waktu suite penuh / regresi (detik)", f"{f10['duration']:.2f} / {r10['duration']:.2f}", f"{f11['duration']:.2f} / {r11['duration']:.2f}", f"{f12['duration']:.2f} / {r12['duration']:.2f}"],
  ["Cakupan line+branch (suite penuh)", "79%", "88%", "87%"],
  ["Cacat terbuka / kepadatan cacat", "7 / 37,2 per KLOC", "1 / 5,3 per KLOC", "0 / 0"]], [6, 3.7, 3.7, 3.6], fs=7.8),
 Spacer(1, 3), img("fig/hasil_build.png", 10), P("Gambar 4. Hasil 29 kasus uji pada tiga build (LOC fisik aplikasi: 188).", Cap),
 P("Pada v1.1-rc perbaikan BUG-04 memperkenalkan <b>REG-01</b>: pemeriksaan duplikasi memakai riwayat drop, bukan KRS aktif, sehingga MK yang pernah di-drop ditolak. Paket regresi menangkapnya lewat TC24 (satu-satunya kegagalan; 9 dari 10 kasus regresi lulus), sedangkan tujuh perbaikan lain terverifikasi bersih. Build <b>v1.2</b> memperbaiki REG-01 dan lulus penuh. Catatan: persentase cakupan tidak sebanding antar build karena cabang kode cacat tidak tereksekusi pada build yang sudah diperbaiki.")]

REGTC = [("TC04","R12","Ambil MK valid"),("TC07","R06","Duplikasi MK"),("TC09","R03","Bentrok irisan sebagian"),("TC12","R01","Kuota penuh ditolak"),("TC15","R02","Batas SKS IPK tepat 3,00"),("TC18","R04","UKT belum lunas ditolak"),("TC22","R05","Drop mengembalikan kuota"),("TC24","R09","Ambil ulang setelah drop"),("TC26","R05","Kursi hasil drop dipakai mhs lain"),("TC28","R01","E2E KRS-war 10 mhs, 3 kursi")]
rg = [["Kasus uji regresi", "Fitur", "v1.0", "v1.1-rc", "v1.2"]] + [[f"{a} {c}", b] + [S[f"{v}_regression"]["cases"][a]["status"] for v in ("v1.0", "v1.1-rc", "v1.2")] for a, b, c in REGTC]
st += [P("Hasil per kasus uji pada paket regresi (JUnit XML, dijalankan ulang otomatis pada tiap build):"), tbl(rg, [7.2, 1.8, 2.6, 2.6, 2.6], fs=8.4), Spacer(1, 5)]

st += [P("D.5 Pengujian Sistem &amp; Integrasi (Pertemuan 11)", H2),
 P("<b>Integrasi antar-modul.</b> Tiga antarmuka diuji: <i>Auth-KRS</i> (token pada setiap panggilan; TC03), <i>Billing-KRS</i> (status UKT menentukan boleh tidaknya mengambil MK; TC18, TC25), dan <i>KRS-Katalog</i> (jumlah peserta mengikuti ambil/drop; TC21, TC22, TC26). Dua cacat bersifat murni integrasi: BUG-05 (modul KRS tidak memanggil pemeriksaan Billing) dan BUG-06 (KRS tidak memperbarui Katalog saat drop). Keduanya lolos dari uji fungsional satu-modul, tetapi terlihat pada uji yang melintasi dua endpoint."),
 P("<b>End-to-end.</b> TC27 menjalankan alur mahasiswa lengkap (login, lihat 11 mata kuliah, ambil 3 MK, lihat KRS dengan total 9 SKS, drop satu MK, total menjadi 6 SKS) dan lulus pada ketiga build. TC28 mensimulasikan KRS-war: 10 mahasiswa berurutan memperebutkan kelas berkuota 3. Pada v1.0, <b>4 mahasiswa berhasil</b> (kuota terlampaui); pada v1.1-rc dan v1.2 tepat 3. Status kesiapan integrasi: v1.0 tidak siap (3 dari 6 kasus integrasi gagal: TC22, TC25, TC26); v1.1-rc hampir siap (1 dari 6 gagal: TC24); v1.2 siap (6 dari 6 lulus). Pengujian performa ringan (TC29: 200 operasi dalam &lt; 2 detik) lulus, namun bersifat sekuensial.")]

st += [tbl([["Antarmuka", "Kontrak yang diuji", "Kasus uji", "v1.0", "v1.1-rc", "v1.2"],
  ["Auth -> KRS", "Setiap panggilan KRS memerlukan token valid", "TC01-TC03", "Lulus", "Lulus", "Lulus"],
  ["Billing -> KRS", "UKT BELUM_LUNAS menolak pendaftaran (403) dan KRS tetap kosong", "TC18, TC25", "Gagal (BUG-05)", "Lulus", "Lulus"],
  ["KRS -> Katalog (ambil)", "Jumlah peserta bertambah satu per pendaftaran", "TC21", "Lulus", "Lulus", "Lulus"],
  ["KRS -> Katalog (drop)", "Jumlah peserta berkurang; kursi dapat dipakai mahasiswa lain", "TC22, TC26", "Gagal (BUG-06)", "Lulus", "Lulus"],
  ["KRS (riwayat)", "MK yang di-drop dapat diambil kembali", "TC24", "Lulus", "Gagal (REG-01)", "Lulus"],
  ["E2E", "Alur penuh dan KRS-war 10 mhs / 3 kursi", "TC27, TC28", "Gagal (TC28)", "Lulus", "Lulus"]], [3.0, 6.0, 2.2, 2.3, 2.1, 1.4], fs=8),
 P("Tabel: matriks integrasi antar-modul. TC26 pada build v1.0 penuh tersamar BUG-01 (lihat D.3).", Cap), Spacer(1, 4)]

st += [PageBreak(), P("E. Hasil, Rekomendasi, dan Refleksi", H1),
 P("E.1 Ringkasan temuan dan jawaban pertanyaan penelitian", H2),
 P("<b>RQ1.</b> Dari 10 kegagalan pada v1.0, 7 berasal dari 17 kasus uji High-risk (41% dari kasus High gagal, dibanding 2 dari 9 Medium (22%) dan 1 dari 3 Low (33%)). Yang lebih penting, <b>kedua cacat Critical (BUG-01, BUG-05) dan cacat P1 BUG-06 ditemukan oleh kasus High-risk</b>. Paket regresi 10 kasus (34% suite) menangkap 6 dari 7 cacat v1.0 (hanya BUG-07 yang tak tercakup) dalam sekitar 0,28 detik berbanding 0,60 detik suite penuh; selisih waktu kecil karena suite sangat kecil, sehingga manfaat utamanya adalah cakupan risiko per kasus, bukan penghematan waktu. <b>RQ2.</b> Ya: REG-01 adalah efek samping nyata dari perbaikan BUG-04 dan hanya terdeteksi oleh kasus integrasi/regresi (TC24); seluruh tujuh perbaikan terverifikasi otomatis dalam sekali jalan."),
 P("E.2 Rencana perbaikan (remediation plan) untuk pengembang", H2),
 tbl([["Cacat", "Perbaikan teknis", "Pencegahan"],
  ["BUG-01", "Ganti <font face='Courier'>enrolled &gt; quota</font> dengan <font face='Courier'>&gt;=</font>; pada produksi bungkus cek-dan-tambah dalam satu transaksi atau kunci baris (race condition).", "Uji boundary kuota (TC13) dan uji konkurensi."],
  ["BUG-02", "Gunakan <font face='Courier'>ipk &gt;= 3.0</font>; simpan ambang pada konfigurasi.", "Boundary Value Analysis pada setiap ambang IPK."],
  ["BUG-03", "Uji irisan interval: <font face='Courier'>mulai_a &lt; selesai_b dan mulai_b &lt; selesai_a</font>.", "Uji parametrik: irisan, menempel, hari berbeda."],
  ["BUG-04 / REG-01", "Cek duplikasi terhadap KRS aktif (bukan riwayat); hapus kode riwayat.", "Asersi pada kode galat, bukan hanya status HTTP."],
  ["BUG-05", "Panggil layanan Billing sebelum mendaftar; tolak dengan 403.", "Kontrak/integrasi antar-modul pada CI."],
  ["BUG-06", "Dekremen <font face='Courier'>enrolled</font> saat drop dalam satu unit kerja dengan penghapusan KRS.", "Invarian: jumlah peserta = jumlah baris KRS."],
  ["BUG-07", "Gunakan <font face='Courier'>.get()</font> dan kembalikan 404; tambahkan penangan galat global.", "Uji input tidak valid / fuzzing ringan."]], [2.3, 9.2, 5.5], fs=7.6),
 P("<b>Strategi penjaminan mutu.</b> (1) Jalankan paket regresi pada setiap <i>pull request</i> via CI dan suite penuh tiap malam. (2) Wajibkan satu kasus uji boundary untuk setiap aturan bisnis bernilai ambang. (3) Tambahkan uji beban konkuren (mis. JMeter atau Locust) sebelum masa KRS karena skenario KRS-war nyata bersifat paralel. (4) Pakai <i>mutation testing</i> untuk memastikan asersi cukup tajam (pelajaran dari BUG-04). (5) Catat metrik defect density per rilis untuk tren mutu.", N),
 P("E.3 Keterbatasan dan ancaman terhadap validitas", H2),
 *B(["Cacat ditanam oleh penguji sendiri, jadi angka deteksi (mis. 7 dari 7 cacat) menunjukkan kemampuan tes memetakan aturan bisnis yang diketahui, bukan kemampuan menemukan cacat tak terduga. Hasil tidak digeneralisasi ke SIAKAD produksi.",
     "Satu penguji menilai L/I/D; sebaiknya divalidasi oleh pemangku kepentingan.",
     "Seluruh uji sekuensial pada API; tidak ada uji UI, uji beban konkuren, atau uji keamanan mendalam.",
     "Metrik waktu sangat kecil (ratusan milidetik) sehingga rentan derau pengukuran; hanya indikatif."]),
 P("E.4 Refleksi metakognitif", H2),
 P("<b>Perencanaan.</b> Awalnya saya ingin menguji SIAKAD kampus. Saya menyadari bahwa tanpa izin, data uji, dan lingkungan non-produksi, rencana itu tidak aman dan tidak dapat direproduksi, sehingga strategi saya ubah: membangun SIAKAD-Mini dengan aturan bisnis yang saya kenal dari pengalaman mengisi KRS, lalu memperlakukannya sebagai sistem milik pihak lain dengan menulis tes hanya dari spesifikasi aturan, bukan dari kode."),
 P("<b>Kendala dan solusi.</b> (1) Tes duplikasi pertama saya lulus pada build berisi cacat. Saya memantau penyebabnya dengan menelusuri respons, menemukan bahwa penolakan terjadi karena alasan lain, dan memperbaikinya dengan asersi pada kode galat; dari sini saya belajar bahwa tes lulus tidak selalu berarti fitur benar. (2) Pada build penuh TC26 gagal bukan karena BUG-06 melainkan BUG-01. Untuk memisahkan keduanya saya merancang eksperimen cacat tunggal, yang sekaligus menjadi bahan pengukuran Tarantula. (3) Hasil Tarantula tidak seragam; daripada memilih contoh yang bagus saja, saya melaporkan seluruhnya dan menarik kesimpulan bahwa teknik otomatis harus dipadukan dengan penalaran manual. (4) Konfigurasi dynamic context pada coverage memerlukan beberapa kali percobaan sampai nama konteks tes cocok dengan nama kasus pada JUnit."),
 P("<b>Evaluasi.</b> Hal yang akan saya lakukan berbeda: menulis asersi pada kode galat sejak awal, menambah uji konkuren, dan mengujikan metodologi yang sama pada aplikasi open-source nyata agar temuan tidak bergantung pada cacat buatan sendiri."),
 P("Referensi: Jones, J. A. &amp; Harrold, M. J. (2005). Empirical evaluation of the Tarantula automatic fault-localization technique. <i>Proc. 20th IEEE/ACM ASE</i>. Dokumentasi pytest (docs.pytest.org) dan coverage.py (coverage.readthedocs.io).", Ns)]
make("Laporan_Riset_Mini_Pengujian.pdf", "Laporan Riset Mini Pengujian Perangkat Lunak - SIAKAD-Mini (Modul KRS)", st)

# ====================== LAPORAN BUG ======================
META = {
 "BUG-01": ("Overbooking: kuota kelas dapat terlampaui satu kursi", "KRS", "Critical", "P1", "TC12, TC28 (TC26)", "siakad_mini/app.py:158-159 (enroll)",
   "Pengecekan kuota memakai <font face='Courier'>enrolled &gt; quota</font>. Saat enrolled = quota (kelas penuh), kondisi bernilai salah sehingga mahasiswa tambahan diterima.",
   "-  full = course[\"enrolled\"] &gt; course[\"quota\"]<br/>+  full = course[\"enrolled\"] &gt;= course[\"quota\"]",
   "Empat mahasiswa berurutan mengambil IF101 (kuota 3).", "Tiga pertama 201; mahasiswa keempat 409 KUOTA_PENUH; enrolled = 3/3.", "Keempat bernilai 201; GET /api/courses menunjukkan IF101 enrolled 4/3 (lihat bukti)."),
 "BUG-02": ("Mahasiswa IPK tepat 3,00 mendapat batas 21 SKS", "KRS", "Major", "P2", "TC15", "siakad_mini/app.py:24-25 (sks_limit)",
   "Kondisi batas atas memakai <font face='Courier'>ipk &gt; 3.0</font>, padahal aturan: IPK >= 3,00 berhak 24 SKS. Kasus nilai batas tidak tercakup.",
   "-  if ipk &gt; 3.0:<br/>+  if ipk &gt;= 3.0:", "Login Budi (IPK 3,00). Ambil MK201, MK202, MK203, MK204 (masing-masing 6 SKS, total 24).", "Keempat permintaan 201 (total 24 SKS).", "Permintaan keempat ditolak 422 SKS_MELEBIHI_BATAS (batas 21)."),
 "BUG-03": ("Bentrok jadwal hanya terdeteksi bila jam mulai identik", "KRS", "Major", "P2", "TC09", "siakad_mini/app.py:148-150 (enroll)",
   "Deteksi bentrok membandingkan kesamaan jam mulai, bukan irisan interval waktu.",
   "-  overlap = o[\"start\"] == course[\"start\"]<br/>+  overlap = start_o &lt; end_c and start_c &lt; end_o", "Login Ani. Ambil IF101 (Senin 08:00-10:30) lalu IF102 (Senin 09:00-11:30).", "IF102 ditolak 409 JADWAL_BENTROK.", "IF102 diterima 201; KRS memuat dua kuliah beririsan 90 menit."),
 "BUG-04": ("Duplikasi MK tidak dicegah (ditolak dengan alasan keliru)", "KRS", "Minor", "P3", "TC07 (setelah asersi diperketat)", "siakad_mini/app.py:138-140 (enroll)",
   "Pengecekan <font face='Courier'>code in krs[nim]</font> tidak ada. Penolakan hanya terjadi karena cek bentrok menemukan jadwal yang sama (fault masking), sehingga pesan galat menyesatkan dan perilaku akan salah bila MK duplikat tidak sempat bentrok.",
   "+  if code in krs[nim]:<br/>+      return err(409, \"DUPLIKAT\", ...)", "Login Ani. Ambil IF103 dua kali.", "Permintaan kedua 409 dengan error DUPLIKAT.", "Permintaan kedua 409 tetapi error JADWAL_BENTROK, pesan 'Bentrok dengan IF103'."),
 "BUG-05": ("Mahasiswa UKT belum lunas dapat mengisi KRS", "Billing -> KRS", "Critical", "P1", "TC18, TC25", "siakad_mini/app.py:133-136 (enroll)",
   "Alur pendaftaran tidak memanggil pemeriksaan status UKT dari modul Billing; kedua modul konsisten secara terpisah (billing menyatakan BELUM_LUNAS) tetapi KRS mengabaikannya.",
   "+  if students[nim][\"ukt\"] != \"LUNAS\":<br/>+      return err(403, \"UKT_BELUM_LUNAS\", ...)", "Login Dewi (UKT BELUM_LUNAS). GET /api/billing/status lalu ambil IF103.", "Billing: BELUM_LUNAS; pendaftaran 403 UKT_BELUM_LUNAS.", "Billing: BELUM_LUNAS; pendaftaran 201 Berhasil."),
 "BUG-06": ("Drop MK tidak mengembalikan kursi (kuota bocor)", "KRS -> Katalog", "Major", "P1", "TC22 (TC26 tersamar BUG-01)", "siakad_mini/app.py:184-185 (drop)",
   "Fungsi drop menghapus MK dari KRS tetapi tidak mengurangi <font face='Courier'>enrolled</font> pada Katalog; data kedua modul tidak sinkron dan kursi hilang permanen.",
   "+  courses[code][\"enrolled\"] -= 1", "Login Ani. Ambil IF103, drop IF103, lalu GET /api/courses.", "IF103 enrolled 0/40.", "IF103 enrolled 1/40 meski KRS kosong."),
 "BUG-07": ("Kode MK tidak dikenal menyebabkan HTTP 500", "KRS", "Minor", "P3", "TC05", "siakad_mini/app.py:126 (enroll)",
   "Akses langsung <font face='Courier'>courses[code]</font> memunculkan KeyError tidak tertangani; klien menerima 500 alih-alih 404.",
   "-  course = courses[code]<br/>+  course = courses.get(code)  # lalu 404 jika None", "Login Ani. POST /api/krs dengan course_code XX999.", "404 MK_TIDAK_DITEMUKAN.", "500 Internal Server Error; log server: KeyError: 'XX999' (app.py baris 126)."),
 "REG-01": ("Regresi: MK yang pernah di-drop tidak dapat diambil kembali", "KRS", "Major", "P2", "TC24 (paket regresi)", "siakad_mini/app.py:141-142 (enroll), build v1.1-rc",
   "Perbaikan BUG-04 menambah pengecekan terhadap riwayat drop (<font face='Courier'>dropped[nim]</font>) di samping KRS aktif sehingga MK yang sah diambil ulang ditolak.",
   "-  if code in dropped[nim]: return err(409, ...)  # hapus", "Login Ani. Ambil IF103, drop IF103, ambil IF103 kembali (build v1.1-rc).", "Pengambilan ulang 201.", "Pengambilan ulang 409 DUPLIKAT."),
}
def steps_txt(lst):
    out = []
    for s in lst:
        b = json.dumps(s["body"], ensure_ascii=False) if not isinstance(s["body"], str) else s["body"]
        import html
        out.append(f"[{s['user'] or 'anon'}] {html.escape(s['req'])}<br/>&nbsp;&nbsp;-&gt; {s['status']} {html.escape(b[:170])}")
    return "<br/>".join(out).replace("{", "{").replace("}", "}")

bs = [P("Laporan Bug (Bug Reports) - SIAKAD-Mini, Modul KRS", T),
      P("Format: ID, severity/priority, lingkungan, langkah reproduksi, expected vs actual, lokasi dan akar masalah (fault localization), usulan perbaikan, dan bukti (respons API yang dicatat otomatis oleh <font face='Courier'>repro.py</font>). Severity: Critical = merusak integritas bisnis/finansial; Major = aturan bisnis penting salah; Minor = dampak terbatas. Lingkungan: Python 3.12, Flask 3.1, build v1.0 kecuali dinyatakan lain (setiap bug direproduksi pada build yang hanya memuat bug tersebut).", N), Spacer(1, 4)]
tot = {k: v for k, v in META.items()}
rows = [["ID", "Ringkasan", "Severity", "Prior.", "Build"]] + [[k, v[0], v[2], v[3], "v1.1-rc" if k == "REG-01" else "v1.0"] for k, v in META.items()]
bs += [tbl(rows, [1.7, 9.2, 2.0, 1.4, 2.0], fs=7.8), PageBreak()]
for i, (k, m) in enumerate(META.items()):
    title, mod, sev, pri, found, loc, cause, diff, steps, exp, act = m
    blk = [P(f"{k}: {title}", H1),
        tbl([["Modul", mod, "Severity / Prioritas", f"{sev} / {pri}"], ["Ditemukan oleh", found, "Lokasi kode", loc]], [2.6, 5.6, 3.2, 5.6], hdr=False, fs=7.8, zebra=False),
        Spacer(1, 3), P(f"<b>Langkah reproduksi:</b> {steps}"), P(f"<b>Expected result:</b> {exp}"), P(f"<b>Actual result:</b> {act}"),
        P(f"<b>Akar masalah:</b> {cause}"), P("<b>Usulan perbaikan (diff):</b>"), P(diff, Code),
        P("<b>Bukti (respons API nyata, build bermasalah):</b>"), P(steps_txt(RP[k]["actual"]), Code),
        P("<b>Verifikasi setelah perbaikan (v1.2):</b>"), P(steps_txt(RP[k]["fixed"]), Code)]
    bs += [KeepTogether(blk[:4])] + blk[4:]
    if i % 2 == 1: bs.append(PageBreak())
make("Laporan_Bug.pdf", "Laporan Bug - SIAKAD-Mini (Modul KRS)", bs)
