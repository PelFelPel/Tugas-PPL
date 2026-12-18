"""Konfigurasi pytest. Build yang diuji dipilih lewat variabel lingkungan BUILD."""
import os
import pytest
from siakad_mini.app import create_app, ALL_V10_BUGS

BUILDS = {
    "v1.0": ALL_V10_BUGS,           # 7 cacat asli
    "v1.1-rc": frozenset({"REG-01"}),  # cacat diperbaiki, tetapi muncul regresi
    "v1.2": frozenset(),            # semua diperbaiki
}
BUILD = os.environ.get("BUILD", "v1.2")
# BUGS="BUG-01,BUG-03" menimpa BUILD (dipakai untuk eksperimen isolasi cacat tunggal)
if os.environ.get("BUGS"):
    BUILDS["custom"] = frozenset(os.environ["BUGS"].split(","))
    BUILD = "custom"


class Api:
    def __init__(self, app):
        self.c = app.test_client()
        self.h = {}

    def login(self, nim, pw):
        r = self.c.post("/api/login", json={"nim": nim, "password": pw})
        if r.status_code == 200:
            self.h = {"Authorization": "Bearer " + r.get_json()["token"]}
        return r

    def enroll(self, code):
        return self.c.post("/api/krs", json={"course_code": code}, headers=self.h)

    def drop(self, code):
        return self.c.delete(f"/api/krs/{code}", headers=self.h)

    def krs(self):
        return self.c.get("/api/krs", headers=self.h)

    def courses(self):
        return {x["code"]: x for x in self.c.get("/api/courses").get_json()}


@pytest.fixture
def app():
    return create_app(BUILDS[BUILD])


@pytest.fixture
def make_client(app):
    def _make(nim, pw):
        a = Api(app)
        assert a.login(nim, pw).status_code == 200
        return a
    return _make


@pytest.fixture
def ani(make_client):    # IPK 3.50, lunas
    return make_client("2021001", "pass1")


@pytest.fixture
def budi(make_client):   # IPK 3.00 (nilai batas)
    return make_client("2021002", "pass2")


@pytest.fixture
def citra(make_client):  # IPK 2.40
    return make_client("2021003", "pass3")


@pytest.fixture
def dewi(make_client):   # UKT belum lunas
    return make_client("2021004", "pass4")


@pytest.fixture
def eka(make_client):    # IPK 2.75
    return make_client("2021005", "pass5")
