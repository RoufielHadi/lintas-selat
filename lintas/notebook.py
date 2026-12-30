"""Arsip pengguna terpisah dari penyimpanan kampanye."""

import json
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from .art import GOLD, MINT, WHITE, panel, txt
from .experiment import Settings


def directory():
    return Path.home() / "LintasSelat" / "Lab"


def save(lab):
    folder = directory()
    folder.mkdir(parents=True, exist_ok=True)
    file = folder / datetime.now().strftime("LS17_%Y%m%d_%H%M%S_%f.json")
    label, done = lab.goal()
    with file.open("x", encoding="utf8") as stream:
        json.dump(
            dict(
                version="17.0",
                settings=asdict(lab.e.settings),
                page=lab.page,
                mission=label,
                passed=done,
            ),
            stream,
            indent=2,
        )


def history(fields):
    records = []
    try:
        files = sorted(directory().glob("LS17_*.json"), reverse=True)
    except OSError:
        return []
    for file in files:
        try:
            if file.stat().st_size > 8192:
                continue
            doc = json.loads(file.read_text("utf8"))
            values = doc["settings"]
            if doc["version"] != "17.0" or set(values) != set(fields):
                continue
            if not all(
                type(v) in (float, int) and (0 <= v <= 8 if k == "release" else v in fields[k][1])
                for k, v in values.items()
            ):
                continue
            if type(doc["page"]) is not int or not 0 <= doc["page"] < 10:
                continue
            cfg = Settings(**{k: type(getattr(Settings(), k))(v) for k, v in values.items()})
            records.append((file.stem[5:20], cfg, doc["page"], doc.get("passed") is True))
        except (OSError, ValueError, TypeError, KeyError, OverflowError, RecursionError):
            continue
    return records


def values(e):
    return {
        "T (s)": e.time,
        "Residu (m)": e.residual,
        "Galat waktu (s)": abs(e.time - e.reference),
        "Galat total Euler (m)": e.total[0],
        "Galat total RK4 (m)": e.total[1],
        "Margin (m)": e.margin,
        "Evaluasi RK45": e.adaptive[-1],
        "Galat RK45 (m)": e.adaptive[1],
        "P prediksi": e.risk[-1][1],
        "P acuan sampel": e.checked[-1][1],
        "P analitik": e.exact_p,
        "T Newton (s)": e.optimum,
        **{"Iterasi " + k: len(r) for k, r in e.roots},
        **{"Galat " + name + " (m)": rows[-1][3] for name, rows, _ in e.odes},
        **{"Galat " + k + " (unit)": err for k, _, err in e.energy[2]},
        **{
            "E " + k + " (m)": abs(e.ships[1][j] - e.ships[1][1])
            for j, k in enumerate(("Linear", "Lagrange", "Spline"), 2)
        },
        **{"J " + name: rows[-1][1] for name, rows, _ in e.optim[1]},
    }


def diff(a, b):
    return [k for k, v in asdict(a.settings).items() if v != getattr(b.settings, k)]


def comparison(lab, c):
    a, b = lab.baseline, lab.e
    date, _, page, passed = lab.records[lab.record]
    c.fill("#081d2c")
    txt(
        c,
        f"RIWAYAT   {lab.record + 1}/{len(lab.records)}    {date}    Halaman {(page + 1) % 10}    {'LULUS' if passed else 'Latihan'}",
        16,
        14,
        15,
        MINT,
    )
    changed = diff(a, b)
    desc = ", ".join(changed) or "tidak ada"
    txt(c, "Parameter berbeda: " + desc[:66], 16, 44, 12, GOLD)
    if len(changed) == 1:
        key = changed[0]
        txt(
            c,
            f"{key}   {getattr(a.settings, key)}  →  {getattr(b.settings, key)}",
            16,
            63,
            13,
            WHITE,
        )
    elif len(changed) > 1:
        txt(c, "Ubah hanya satu parameter untuk mengisolasi pengaruhnya.", 16, 63, 12, WHITE)
    va, vb = values(a), values(b)
    txt(
        c,
        "Besaran                         A tersimpan       B saat ini        B − A",
        20,
        92,
        13,
        MINT,
    )
    for i, k in enumerate(list(va)[lab.scroll : lab.scroll + 9]):
        y = 114 + 21 * i
        if not i % 2:
            panel(c, 13, y - 2, 614, 21, "#103246", "#103246")
        txt(c, f"{k:25} {va[k]:15.6g} {vb[k]:15.6g} {vb[k] - va[k]:+14.5g}", 20, y, 13, WHITE)
    txt(
        c,
        "← →  Pilih A     ↑ ↓  Gulir    Enter  Muat A    E  Ekspor    B  Tutup",
        14,
        326,
        13,
        GOLD,
    )


def report(path, lab):
    b = lab.e
    a = lab.baseline
    title, passed = lab.goal()
    text = [
        "# Lintas Selat 17.0 · Laporan eksperimen",
        "",
        f"Halaman {(lab.page + 1) % 10} · {title}",
        "",
        "Hasil B " + ("lulus" if passed else "belum lulus"),
        "",
        f"[Data terperinci B]({path.name})",
        "",
        "A adalah konfigurasi arsip. B adalah konfigurasi saat ekspor. Tanda kosong berarti belum ada A.",
        "",
    ]
    if a:
        text += ["Perubahan parameter — " + (", ".join(diff(a, b)) or "tidak ada"), ""]
    text += ["| Parameter | A | B |", "|---|---:|---:|"]
    for k, v in asdict(b.settings).items():
        text.append(f"| {k} | {getattr(a.settings, k) if a else ''} | {v} |")
    va = values(a) if a else {}
    text += ["", "| Besaran | A | B | B − A |", "|---|---:|---:|---:|"]
    for k, v in values(b).items():
        other = f"{va[k]:.8g}" if a else ""
        delta = f"{v - va[k]:+.6g}" if a else ""
        text.append(f"| {k} | {other} | {v:.8g} | {delta} |")
    text += [
        "",
        "## Interpretasi",
        "",
        f"Prediksi {b.risk[-1][1]:.2%}, sampel acuan {b.checked[-1][1]:.2%}, peluang analitik {b.exact_p:.2%}.",
        "Selang Wilson mencakup ketidakpastian sampel. Periksa bias waktu secara terpisah.",
        f"Residu vertikal {b.residual:+.6g} m. Margin acuan {b.margin:+.6g} m. Margin negatif berarti meleset.",
        "Satuan SI. h, tol, start, track dan release dalam s. root_tol dalam m. drag dalam 1/s. Energi dalam unit baterai.",
        "Uji PDB, redaman, energi dan pelacakan memakai skenario terpisah. Periksa kesamaan parameter sebelum menarik kesimpulan.",
    ]
    path.with_suffix(".md").write_text("\n".join(text), "utf8")
