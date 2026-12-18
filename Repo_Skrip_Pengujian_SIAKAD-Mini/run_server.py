import sys
from siakad_mini.app import create_app, ALL_V10_BUGS

BUILDS = {"v1.0": ALL_V10_BUGS, "v1.1-rc": {"REG-01"}, "v1.2": set()}
build = sys.argv[1] if len(sys.argv) > 1 else "v1.0"
print("Menjalankan build", build)
create_app(BUILDS[build]).run(port=5000)