"""Run from the Godot project with Python and Pygame installed."""
import json
import math
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent))
from lintas.model import step
from lintas.voyage import ALL_PORTS

ports = json.loads((root/"ports.json").read_text(encoding="utf8"))
groups = ET.parse(root/"pelabuhan.kml").findall(".//{*}Folder")
assert len(ports) == len(groups) == 30
assert len({tuple(p["start"]) for p in ports}) == 30
for site, ref, group in zip(ports, ALL_PORTS, groups, strict=True):
    assert site["name"] == ref[0] == group.findtext("{*}name")
    assert site["wind"] == ref[5]
    assert len(site["heights"]) == len(site["cover"]) == 193**2
    assert 0 < site["cover"].count(80) < 193**2
    x, y = site["origin"]
    radius = math.ceil(83 / site["spacing"])
    for j in range(y-radius, y+radius+1):
        for i in range(x-radius, x+radius+1):
            assert site["cover"][j*193+i] == 80
    pins = group.findall(".//{*}coordinates")
    for pin, coords in zip(pins, [(site["lat"],site["lon"]),site["start"]], strict=True):
        lon, lat, _ = map(float, pin.text.split(","))
        assert (lat,lon) == tuple(coords)
print("30 kawasan, 60 pin, koridor air dan urutan kampanye sesuai")
engine = sys.argv[1] if len(sys.argv)>1 else "godot"
log = subprocess.run([engine,"--headless","--script","verify.gd","--quit-after","10"],
                     cwd=root, check=True, capture_output=True, text=True, timeout=90)
print(log.stdout, log.stderr)
assert "PASS" in log.stdout and "ERROR" not in log.stderr
rows = [line.split() for line in log.stdout.splitlines() if line.startswith("REF ")]
assert len(rows) == 4
for _, method, gx, gv in rows:
    x, v = 0, 10
    for _ in range(100):
        x, v = step(x, v, -3, .02, method)
    error = max(abs(x-float(gx)), abs(v-float(gv)))
    print(method, error)
    assert error < 1e-11
