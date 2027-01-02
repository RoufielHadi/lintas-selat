"""Ekspor dari akar repositori dengan python archipelago/campaign.py."""
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent))
from lintas import voyage as v, delivery, expedition


def route(i, difficulty):
    m = v.Mission(difficulty, i)
    return dict(region=v.REGIONS[v.region(i)], start=i in v.STARTS,
                chapter=expedition.CHAPTERS[i//3], title=delivery.TITLES[i],
                weather=v.SKY[m.sky], speed=m.port[6], wind=m.port[5],
                legs=[dict(cargo=v.CARGO[m.manifest(k)], mass=v.MASS[m.manifest(k)],
                           obstacles=m.hazards(k)) for k in range(m.total)])


if __name__ == "__main__":
    data = [[route(i, level) for i in range(len(v.ALL_PORTS))] for level in (1,2,3)]
    (root/"campaign.json").write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n",encoding="utf8")
