"""데모용 JSON 내보내기 (demo/public/data). vitest fixture도 함께 생성."""
import json

import pandas as pd

from common import ROOT, load_config, out_dir


def dump(obj, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))
    return path.stat().st_size


def records(df, digits=6):
    return json.loads(df.round(digits).to_json(orient="records", force_ascii=False))


def main():
    cfg = load_config()
    out = out_dir(cfg)
    dd = cfg["paths"]["demo_data"]
    sizes = {}

    ds = pd.read_csv(out / "dataset_summary.csv")
    meta = {
        "config": {"S0": cfg["eoq"]["S0"], "h0": cfg["eoq"]["h0"], "q_list": cfg["eoq"]["q_list"],
                   "q_min": cfg["eoq"]["q_min"], "monthly_orders": cfg["eoq"]["monthly_orders"],
                   "envs": cfg["eoq"]["envs"], "a_cut": cfg["abc"]["a_cut"], "b_cut": cfg["abc"]["b_cut"],
                   "n_years": cfg["data"]["n_years"]},
        "dataset": records(ds),
        "cleaning": records(pd.read_csv(out / "cleaning_log.csv").fillna("")),
        "team": cfg["deck"]["team"],
        "course": cfg["deck"]["course"],
        "texts": cfg["texts"],
        "demo_url": cfg["deck"]["demo_url"],
    }
    sizes["meta"] = dump(meta, dd / "meta.json")

    m = pd.read_csv(out / "monthly.csv")
    lt = pd.read_csv(out / "longtail_bands.csv")
    sizes["overview"] = dump({"monthly": records(m[["label", "lines", "orders"]]),
                              "longtail": records(lt)}, dd / "overview.json")

    # 품목 전체: 열 배열 형태로 저장해 용량 축소. F는 데모에서 lines / n_years로 계산해 Python과 같은 값을 씀
    it = pd.read_csv(out / "abc_items.csv")
    sizes["items"] = dump({
        "id": it["ITEM_ID"].tolist(),
        "P": it["P"].round(4).tolist(),
        "grade": it["grade"].tolist(),
        "lines": it["n_lines"].tolist(),
        "customers": it["n_customers"].tolist(),
    }, dd / "items.json")

    sizes["scenarios"] = dump({
        "total": records(pd.read_csv(out / "scenario_summary.csv")),
        "grade": records(pd.read_csv(out / "grade_scenario_summary.csv")),
        "sensitivity": records(pd.read_csv(out / "grade_sensitivity.csv")),
    }, dd / "scenarios.json")

    fx = pd.read_csv(out / "eoq_fixture.csv")
    cols = ["ITEM_ID", "F", "P", "q", "env", "Q_star", "n_orders_star", "order_cost", "hold_cost",
            "TC_star", "Q_m", "TC_m", "saving_rate"]
    dump(records(fx[cols], 12), ROOT / "demo" / "src" / "lib" / "__fixtures__" / "eoq_fixture.json")

    total = sum(sizes.values())
    for k, v in sizes.items():
        print(f"{k}.json {v / 1024:,.1f} KB")
    print(f"합계 {total / 1024 / 1024:.2f} MB")
    assert total < 5 * 1024 * 1024, "데모 JSON 5MB 초과"


if __name__ == "__main__":
    main()
