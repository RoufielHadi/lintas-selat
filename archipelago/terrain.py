"""Bangun data lokal. Memerlukan Pillow dan NumPy saat regenerasi saja."""
import ast
import io
import json
import math
import tempfile
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import rasterio
from rasterio.windows import Window
from PIL import Image

ROOT = Path(__file__).resolve().parent
CACHE = Path(tempfile.gettempdir()) / "lintas-terrain12"
CACHE.mkdir(exist_ok=True)


def tile(x, y):
    path = CACHE / f"{x}-{y}.png"
    meta = path.with_suffix(".txt")
    if not path.exists() or not meta.exists():
        url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/12/{x}/{y}.png"
        with urllib.request.urlopen(url, timeout=35) as response:
            raw = response.read()
            Image.open(io.BytesIO(raw)).verify()
            path.write_bytes(raw)
            meta.write_text(response.headers.get("x-amz-meta-x-imagery-sources", url))
    rgb = np.asarray(Image.open(path).convert("RGB"), dtype=float)
    return rgb @ [256, 1, 1 / 256] - 32768, meta.read_text()


def cover(lat, lon, spacing):
    path = CACHE / f"cover-{lat}-{lon}.npy"
    if path.exists():
        return np.load(path)
    offset = np.arange(-96, 97) * spacing / 111319.49
    xs = lon + offset / math.cos(math.radians(lat))
    ys = lat - offset
    out = np.zeros((193, 193), dtype=np.uint8)
    for i in np.unique(ys // 3 * 3).astype(int):
        for j in np.unique(xs // 3 * 3).astype(int):
            code = f"{'N' if i>=0 else 'S'}{abs(i):02}{'E' if j>=0 else 'W'}{abs(j):03}"
            url = f"https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{code}_Map.tif"
            x = np.where(xs // 3 * 3 == j)[0]
            y = np.where(ys // 3 * 3 == i)[0]
            col = ((xs[x]-j)*12000).astype(int)
            row = ((i+3-ys[y])*12000).astype(int)
            window = Window(col.min(),row.min(),np.ptp(col)+1,np.ptp(row)+1)
            with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_MAX_RETRY="2"), rasterio.open(url) as dataset:
                patch = dataset.read(1, window=window)
            out[np.ix_(y,x)] = patch[np.ix_(row-row.min(),col-col.min())]
    np.save(path,out)
    return out


def launch(h, angle, spacing):
    """Pilih titik air dengan ruang manuver dan pantai di belakang."""
    theta = math.radians(angle)
    dx, dy = math.sin(theta), -math.cos(theta)
    radius = math.ceil(83 / spacing)
    water = h == 0
    windows = np.lib.stride_tricks.sliding_window_view(water, (2*radius+1,)*2)
    y, x = np.where(windows.all(axis=(-1,-2)))
    x, y = x+radius, y+radius
    cost = np.hypot(x-96, y-96)
    for d in range(radius+1, radius+10):
        back = h[np.clip(y-round(d*dy),0,192),np.clip(x-round(d*dx),0,192)]
        cost += (back==0)*3 + (back>35)*2
        if d == radius+1:
            cost += (back==0)*80
    i = cost.argmin()
    return [int(x[i]), int(y[i])]


def build(line):
    label, note = line.split(" | ")
    a, b, angle, name = label.split(" ", 3)
    lat, lon = float(a), float(b)
    phi = math.radians(lat)
    scale = 256 * 4096
    x = math.floor(scale * (0.5 + lon / 360))
    y = math.floor(scale * (1 - math.asinh(math.tan(phi)) / math.pi) / 2)
    grid = np.empty((193, 193))
    sources = []
    for u in range((x-96)//256, (x+96)//256+1):
        for v in range((y-96)//256, (y+96)//256+1):
            data, src = tile(u, v)
            sources.append(src)
            dx, dy = u*256-x+96, v*256-y+96
            left, top = max(0, dx), max(0, dy)
            right, bottom = min(193, dx+256), min(193, dy+256)
            grid[top:bottom,left:right] = data[top-dy:bottom-dy,left-dx:right-dx]
    spacing = 40075016.686*math.cos(phi)/scale
    def position(u, v):
        return (math.degrees(math.atan(math.sinh(math.pi*(1-2*(v+.5)/scale)))),
                (u+.5)/scale*360-180)

    land = cover(*position(x,y), spacing)
    # Koreksi offset lokal dan puncak tunggal sebelum membentuk garis pantai.
    grid -= np.median(grid[land == 80]).clip(0, 30)
    smoothed = np.median(np.lib.stride_tricks.sliding_window_view(
        np.pad(grid, 1, mode="edge"), (3,3)), axis=(-1,-2))
    grid = np.where(abs(grid-smoothed)>35, smoothed, grid)
    h = np.where(land==80, 0, np.maximum(2, np.rint(grid))).astype(int)
    assert h.max() > 0 and h.min() == 0, name
    origin = launch(h,int(angle),spacing)
    start = position(x+origin[0]-96,y+origin[1]-96)
    return dict(name=name, note=note, lat=lat, lon=lon, bearing=int(angle), origin=origin,
                start=start, distance=round(math.hypot(origin[0]-96, origin[1]-96)*spacing),
                spacing=spacing, sources=sources, cover=land.flatten().tolist(),
                url=f"https://earth.google.com/web/@{a},{b},0a,4800d,35y,0h,0t,0r",
                heights=h.flatten().tolist())


if __name__ == "__main__":
    with ThreadPoolExecutor(6) as pool:
        sites = list(pool.map(build, (ROOT/"sites.txt").read_text(encoding="utf8").splitlines()))
    kml = ET.Element("kml", xmlns="http://www.opengis.net/kml/2.2")
    doc = ET.SubElement(kml, "Document")
    voyage = ast.parse((ROOT.parent/"lintas/voyage.py").read_text(encoding="utf8"))
    groups = {node.targets[0].id: ast.literal_eval(node.value) for node in voyage.body
              if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
              and node.targets[0].id in ("PORTS", "ASIA", "GLOBAL")}
    campaign = groups["PORTS"] + groups["ASIA"] + groups["GLOBAL"]
    for s, port in zip(sites, campaign, strict=True):
        assert s["name"] == port[0]
        s["wind"] = port[5]
    atlas = ["# Atlas Lintas Selat", "", "Klik nama untuk membuka Google Earth. Sudut merupakan estimasi arah laut dari darat.", "", "| Kawasan | Lintang, bujur | Arah | Ciri |", "|---|---|---|---|"]
    for s in sites:
        folder = ET.SubElement(doc, "Folder")
        ET.SubElement(folder, "name").text = s["name"]
        p = ET.SubElement(folder, "Placemark")
        ET.SubElement(p,"name").text = s["name"]
        ET.SubElement(p,"description").text = s["note"]
        ET.SubElement(ET.SubElement(p,"Point"),"coordinates").text = f"{s['lon']},{s['lat']},0"
        start = ET.SubElement(folder, "Placemark")
        ET.SubElement(start, "name").text = "Misi • " + s["name"]
        ET.SubElement(ET.SubElement(start,"Point"),"coordinates").text = f"{s['start'][1]},{s['start'][0]},0"
        s["mission_url"] = "https://earth.google.com/web/@%.6f,%.6f,0a,3000d,35y,0h,0t,0r" % s["start"]
        s["note_link"] = s["note"] + " · [Misi ±{distance} m dari pusat]({mission_url})".format(**s)
        atlas.append("| [{name}]({url}) | {lat}, {lon} | {bearing}° | {note_link} |".format(**s))
        print(s["name"], max(s["heights"]), s["heights"].count(0))
    ET.ElementTree(kml).write(ROOT/"pelabuhan.kml", encoding="utf-8", xml_declaration=True)
    (ROOT/"ATLAS.md").write_text("\n".join(atlas)+"\n", encoding="utf8")
    (ROOT/"ports.json").write_text(json.dumps(sites, ensure_ascii=False, separators=(",",":")), encoding="utf8")
