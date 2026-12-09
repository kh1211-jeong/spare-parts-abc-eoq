from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def load_config():
    with open(ROOT / "config.yaml", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    for k, v in cfg["paths"].items():
        if k != "raw_pattern":
            cfg["paths"][k] = ROOT / v
    return cfg


def out_dir(cfg):
    p = cfg["paths"]["outputs"]
    p.mkdir(parents=True, exist_ok=True)
    return p
