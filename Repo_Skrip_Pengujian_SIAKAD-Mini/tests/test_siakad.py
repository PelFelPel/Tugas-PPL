"""Kasus uji SIAKAD-Mini. ID TC-xx dipetakan ke Matriks RBT (file xlsx)."""
import time
import pytest
from conftest import Api

F, I, E, R, P = (pytest.mark.functional, pytest.mark.integration, pytest.mark.e2e,
                 pytest.mark.regression, pytest.mark.perf)


# ---------- Fungsional: Autentikasi ----------
@F
def test_TC01_login_valid(app):
    r = Api(app).login("2021001", "pass1")
    assert r.status_code == 200 and "token" in r.get_json()


@F
def test_TC02_login_password_salah(app):
    assert Api(app).login("2021001", "salah").status_code == 401


@F
def test_TC03_enroll_tanpa_token(app):
    assert Api(app).enroll("IF101").status_code == 401


# ---------- Fungsional: KRS ----------
@F
@R
def test_TC04_enroll_berhasil(ani):
    r = ani.enroll("IF103")
    assert r.status_code == 201 and r.get_json()["total_sks"] == 3


@F
def test_TC05_kode_mk_tidak_ada(ani):
    assert ani.enroll("XX999").status_code == 404


@F
def test_TC06_body_kosong(ani):
    r = ani.c.post("/api/krs", json={}, headers=ani.h)
    assert r.status_code == 400


@F
@R
def test_TC07_duplikasi_mk(ani):
    assert ani.enroll("IF103").status_code == 201
    r = ani.enroll("IF103")
    # harus ditolak karena DUPLIKAT (bukan karena efek samping pengecekan lain)
    assert r.status_code == 409 and r.get_json()["error"] == "DUPLIKAT"


@F
def test_TC08_bentrok_jam_mulai_sama(ani):
    assert ani.enroll("IF105").status_code == 201
    assert ani.enroll("IF106").status_code == 409


@F
@R
def test_TC09_bentrok_irisan_sebagian(ani):
    assert ani.enroll("IF101").status_code == 201
    assert ani.enroll("IF102").status_code == 409  # 08:00-10:30 vs 09:00-11:30


@F
def test_TC10_jadwal_menempel_bukan_bentrok(ani):
    assert ani.enroll("IF103").status_code == 201
    assert ani.enroll("IF104").status_code == 201  # 10:30 = akhir IF103 = awal IF104


@F
def test_TC11_hari_berbeda_jam_sama(ani):
    assert ani.enroll("IF101").status_code == 201
    assert ani.enroll("IF103").status_code == 201


@F
@R
def test_TC12_kuota_penuh_ditolak(make_client):
    # IF101 kuota 3
    for nim in ("2021010", "2021011", "2021012"):
        assert make_client(nim, "pw").enroll("IF101").status_code == 201
    assert make_client("2021013", "pw").enroll("IF101").status_code == 409


@F
def test_TC13_kursi_terakhir_masih_bisa(make_client):
    for nim in ("2021010", "2021011"):
        assert make_client(nim, "pw").enroll("IF101").status_code == 201
    assert make_client("2021012", "pw").enroll("IF101").status_code == 201


@F
def test_TC14_batas_sks_ipk_350(ani):
    for code in ("MK201", "MK202", "MK203", "MK204"):  # 24 SKS
        assert ani.enroll(code).status_code == 201
    assert ani.enroll("MK205").status_code == 422


@F
@R
def test_TC15_batas_sks_ipk_tepat_300(budi):
    for code in ("MK201", "MK202", "MK203", "MK204"):  # 24 SKS
        assert budi.enroll(code).status_code == 201, code


@F
def test_TC16_batas_sks_ipk_275(eka):
    for code in ("MK201", "MK202", "MK203"):  # 18 SKS
        assert eka.enroll(code).status_code == 201
    assert eka.enroll("IF103").status_code == 201  # 21 SKS
    assert eka.enroll("MK204").status_code == 422


@F
def test_TC17_batas_sks_ipk_240(citra):
    for code in ("MK201", "MK202", "MK203"):  # 18 SKS
        assert citra.enroll(code).status_code == 201
    assert citra.enroll("IF103").status_code == 422


@F
@R
def test_TC18_ukt_belum_lunas_ditolak(dewi):
    assert dewi.enroll("IF103").status_code == 403


@F
def test_TC19_drop_berhasil(ani):
    ani.enroll("IF103")
    assert ani.drop("IF103").status_code == 200


@F
def test_TC20_drop_tidak_terdaftar(ani):
    assert ani.drop("IF103").status_code == 404


# ---------- Integrasi antar-modul ----------
@I
def test_TC21_katalog_jumlah_peserta_bertambah(ani):
    ani.enroll("IF103")
    assert ani.courses()["IF103"]["enrolled"] == 1


@I
@R
def test_TC22_drop_mengembalikan_kuota_katalog(ani):
    ani.enroll("IF103")
    ani.drop("IF103")
    assert ani.courses()["IF103"]["enrolled"] == 0


@I
def test_TC23_drop_memperbarui_total_sks(ani):
    ani.enroll("IF103")
    ani.enroll("IF104")
    ani.drop("IF103")
    assert ani.krs().get_json()["total_sks"] == 3


@I
@R
def test_TC24_ambil_ulang_setelah_drop(ani):
    ani.enroll("IF103")
    ani.drop("IF103")
    assert ani.enroll("IF103").status_code == 201


@I
def test_TC25_billing_dan_krs_konsisten(dewi):
    assert dewi.c.get("/api/billing/status", headers=dewi.h).get_json()["ukt"] == "BELUM_LUNAS"
    assert dewi.enroll("IF103").status_code == 403
    assert dewi.krs().get_json()["items"] == []


@I
@R
def test_TC26_kursi_dibebaskan_drop_dapat_dipakai_mhs_lain(make_client):
    a, b, c, d = (make_client(n, "pw") for n in ("2021010", "2021011", "2021012", "2021013"))
    for x in (a, b, c):
        assert x.enroll("IF101").status_code == 201
    assert d.enroll("IF101").status_code == 409
    assert a.drop("IF101").status_code == 200
    assert d.enroll("IF101").status_code == 201


# ---------- Sistem end-to-end ----------
@E
def test_TC27_e2e_alur_krs_normal(make_client):
    s = make_client("2021001", "pass1")
    assert len(s.courses()) == 11
    for code in ("IF101", "IF103", "IF105"):
        assert s.enroll(code).status_code == 201
    assert s.krs().get_json()["total_sks"] == 9
    assert s.drop("IF103").status_code == 200
    k = s.krs().get_json()
    assert k["total_sks"] == 6 and [i["code"] for i in k["items"]] == ["IF101", "IF105"]


@E
@R
def test_TC28_e2e_krs_war_10_mhs_3_kursi(make_client):
    ok = sum(make_client(f"20210{n}", "pw").enroll("IF101").status_code == 201 for n in range(10, 20))
    assert ok == 3
    assert make_client("2021001", "pass1").courses()["IF101"]["enrolled"] == 3


# ---------- Performa ringan ----------
@P
def test_TC29_waktu_respons_200_operasi(ani):
    t0 = time.perf_counter()
    for _ in range(100):
        ani.enroll("IF103")
        ani.drop("IF103")
    assert time.perf_counter() - t0 < 2.0
