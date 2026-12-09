"""전체 파이프라인 실행: 분석, PPT, 데모 데이터. 사용법: python run_all.py [--no-demo-build]"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STEPS = [
    ["analysis/01_load_clean.py"],
    ["analysis/02_item_agg.py"],
    ["analysis/03_abc.py"],
    ["analysis/04_eoq_scenarios.py"],
    ["analysis/05_figures.py"],
    ["analysis/06_export_demo.py"],
    ["deck/build_deck.py"],
]


def main():
    for s in STEPS:
        print(f"\n== {s[0]}", flush=True)
        subprocess.run([sys.executable, *s], cwd=ROOT, check=True)
    if "--no-demo-build" not in sys.argv:
        npm = "npm.cmd" if sys.platform == "win32" else "npm"
        subprocess.run([npm, "run", "build"], cwd=ROOT / "demo", check=True)


if __name__ == "__main__":
    main()
