# SIAKAD-Mini: Proyek Riset Mini Pengujian Perangkat Lunak

Objek uji: modul KRS (Flask REST API) dengan 7 cacat tertanam (v1.0), regresi (v1.1-rc), dan build bersih (v1.2).

## Menjalankan
    pip install -r requirements.txt
    BUILD=v1.0 pytest -v            # atau v1.1-rc / v1.2
    pytest -m regression            # paket regresi otomatis
    python run_all.py               # semua build -> evidence/*.xml, *.log, summary.json
    python fault_localization.py    # eksperimen cacat tunggal + Tarantula
    python repro.py                 # bukti reproduksi bug (evidence/repro.json)
    python build_xlsx.py; python make_figs.py; python build_pdf.py   # artefak dan laporan

Struktur: siakad_mini/app.py (SUT), tests/ (29 kasus uji), evidence/ (log, JUnit, JSON).
