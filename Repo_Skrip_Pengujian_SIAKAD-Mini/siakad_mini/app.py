"""SIAKAD-Mini: simulasi modul KRS (Kartu Rencana Studi) sebuah sistem informasi akademik.

Modul: Auth, Katalog Mata Kuliah, KRS, Billing (status pembayaran UKT).
Aplikasi ini dipakai sebagai objek uji (SUT). Build yang diuji dikontrol lewat
parameter `bugs` agar tiga versi dapat diuji ulang secara deterministik:
  v1.0     -> memuat 7 cacat asli (BUG-01..BUG-07)
  v1.1-rc  -> 7 cacat diperbaiki, tetapi perbaikan BUG-04 memunculkan regresi REG-01
  v1.2     -> semua diperbaiki
Penanda komentar "# <ID>" menunjukkan lokasi kode yang terkait cacat.
"""
import secrets
from flask import Flask, request, jsonify

ALL_V10_BUGS = frozenset({f"BUG-0{i}" for i in range(1, 8)})


def _minutes(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def sks_limit(ipk, bugs=frozenset()):
    """Batas maksimum SKS per semester berdasarkan IPK."""
    if "BUG-02" in bugs:
        if ipk > 3.0:  # BUG-02: seharusnya >= 3.0
            return 24
    elif ipk >= 3.0:
        return 24
    if ipk >= 2.5:
        return 21
    return 18


def _seed():
    students = {
        "2021001": {"nama": "Ani", "ipk": 3.50, "password": "pass1", "ukt": "LUNAS"},
        "2021002": {"nama": "Budi", "ipk": 3.00, "password": "pass2", "ukt": "LUNAS"},
        "2021003": {"nama": "Citra", "ipk": 2.40, "password": "pass3", "ukt": "LUNAS"},
        "2021004": {"nama": "Dewi", "ipk": 3.20, "password": "pass4", "ukt": "BELUM_LUNAS"},
        "2021005": {"nama": "Eka", "ipk": 2.75, "password": "pass5", "ukt": "LUNAS"},
    }
    for i in range(10, 20):  # mahasiswa tambahan untuk skenario KRS-war
        students[f"20210{i}"] = {"nama": f"Mhs{i}", "ipk": 3.2, "password": "pw", "ukt": "LUNAS"}

    def c(code, nama, sks, quota, day, start, end):
        return {"code": code, "nama": nama, "sks": sks, "quota": quota,
                "enrolled": 0, "day": day, "start": start, "end": end}

    courses = [
        c("IF101", "Algoritma", 3, 3, "Senin", "08:00", "10:30"),
        c("IF102", "Basis Data", 3, 40, "Senin", "09:00", "11:30"),   # beririsan dengan IF101
        c("IF103", "Pemrograman Berorientasi Objek", 3, 40, "Selasa", "08:00", "10:30"),
        c("IF104", "Jaringan Komputer", 3, 40, "Selasa", "10:30", "13:00"),  # menempel IF103
        c("IF105", "Pengujian Perangkat Lunak", 3, 40, "Rabu", "08:00", "10:30"),
        c("IF106", "Sistem Operasi", 3, 40, "Rabu", "08:00", "10:30"),  # bentrok identik IF105
        c("MK201", "Blok Proyek A", 6, 40, "Sabtu", "07:00", "09:00"),
        c("MK202", "Blok Proyek B", 6, 40, "Sabtu", "09:00", "11:00"),
        c("MK203", "Blok Proyek C", 6, 40, "Sabtu", "11:00", "13:00"),
        c("MK204", "Blok Proyek D", 6, 40, "Sabtu", "13:00", "15:00"),
        c("MK205", "Blok Proyek E", 6, 40, "Sabtu", "15:00", "17:00"),
    ]
    return students, {x["code"]: x for x in courses}


def create_app(bugs=frozenset()):
    bugs = frozenset(bugs)
    app = Flask(__name__)
    students, courses = _seed()
    krs = {nim: [] for nim in students}
    dropped = {nim: set() for nim in students}
    tokens = {}

    def err(status, code, msg):
        return jsonify({"error": code, "message": msg}), status

    def current_nim():
        auth = request.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            return None
        return tokens.get(auth[7:])

    # ---------------- Auth ----------------
    @app.post("/api/login")
    def login():
        body = request.get_json(silent=True) or {}
        s = students.get(body.get("nim"))
        if not s or s["password"] != body.get("password"):
            return err(401, "KREDENSIAL_SALAH", "NIM atau password salah")
        tok = secrets.token_hex(8)
        tokens[tok] = body["nim"]
        return jsonify({"token": tok, "nama": s["nama"]}), 200

    # ---------------- Billing ----------------
    @app.get("/api/billing/status")
    def billing_status():
        nim = current_nim()
        if nim is None:
            return err(401, "TIDAK_TERAUTENTIKASI", "Login diperlukan")
        return jsonify({"nim": nim, "ukt": students[nim]["ukt"]}), 200

    # ---------------- Katalog ----------------
    @app.get("/api/courses")
    def list_courses():
        return jsonify(list(courses.values())), 200

    # ---------------- KRS ----------------
    @app.get("/api/krs")
    def view_krs():
        nim = current_nim()
        if nim is None:
            return err(401, "TIDAK_TERAUTENTIKASI", "Login diperlukan")
        items = [courses[x] for x in krs[nim]]
        return jsonify({"items": items, "total_sks": sum(i["sks"] for i in items),
                        "limit_sks": sks_limit(students[nim]["ipk"], bugs)}), 200

    @app.post("/api/krs")
    def enroll():
        nim = current_nim()
        if nim is None:
            return err(401, "TIDAK_TERAUTENTIKASI", "Login diperlukan")
        code = (request.get_json(silent=True) or {}).get("course_code")
        if not code:
            return err(400, "INPUT_TIDAK_VALID", "course_code wajib diisi")

        if "BUG-07" in bugs:
            course = courses[code]  # BUG-07: KeyError -> HTTP 500 untuk kode tidak dikenal
        else:
            course = courses.get(code)
            if course is None:
                return err(404, "MK_TIDAK_DITEMUKAN", f"Mata kuliah {code} tidak ada")

        # Integrasi Billing -> KRS
        if "BUG-05" not in bugs:  # BUG-05: pengecekan status UKT dilewati
            if students[nim]["ukt"] != "LUNAS":
                return err(403, "UKT_BELUM_LUNAS", "Pembayaran UKT belum lunas")

        # Duplikasi
        if "BUG-04" not in bugs:  # BUG-04: tidak ada pengecekan duplikasi
            if code in krs[nim]:
                return err(409, "DUPLIKAT", "Mata kuliah sudah diambil")
        if "REG-01" in bugs and code in dropped[nim]:  # REG-01: efek samping perbaikan BUG-04
            return err(409, "DUPLIKAT", "Mata kuliah sudah diambil")

        # Bentrok jadwal
        for other_code in krs[nim]:
            o = courses[other_code]
            if o["day"] != course["day"]:
                continue
            if "BUG-03" in bugs:
                overlap = o["start"] == course["start"]  # BUG-03: hanya jam mulai identik
            else:
                overlap = (_minutes(o["start"]) < _minutes(course["end"])
                           and _minutes(course["start"]) < _minutes(o["end"]))
            if overlap:
                return err(409, "JADWAL_BENTROK", f"Bentrok dengan {other_code}")

        # Kuota
        if "BUG-01" in bugs:
            full = course["enrolled"] > course["quota"]  # BUG-01: seharusnya >=
        else:
            full = course["enrolled"] >= course["quota"]
        if full:
            return err(409, "KUOTA_PENUH", "Kuota kelas penuh")

        # Batas SKS
        total = sum(courses[x]["sks"] for x in krs[nim])
        limit = sks_limit(students[nim]["ipk"], bugs)
        if total + course["sks"] > limit:
            return err(422, "SKS_MELEBIHI_BATAS", f"Batas SKS {limit}, total menjadi {total + course['sks']}")

        krs[nim].append(code)
        course["enrolled"] += 1
        return jsonify({"message": "Berhasil", "total_sks": total + course["sks"]}), 201

    @app.delete("/api/krs/<code>")
    def drop(code):
        nim = current_nim()
        if nim is None:
            return err(401, "TIDAK_TERAUTENTIKASI", "Login diperlukan")
        if code not in krs[nim]:
            return err(404, "TIDAK_TERDAFTAR", "Mata kuliah tidak ada di KRS")
        krs[nim].remove(code)
        dropped[nim].add(code)
        if "BUG-06" not in bugs:  # BUG-06: jumlah peserta tidak dikurangi saat drop
            courses[code]["enrolled"] -= 1
        return jsonify({"message": "Dibatalkan"}), 200

    return app
