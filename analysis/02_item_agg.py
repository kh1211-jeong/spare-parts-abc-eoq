"""품목별 F(연평균 거래건수), P(단가 중앙값)와 보조 지표 집계."""
import pandas as pd

from common import load_config, out_dir


def main():
    cfg = load_config()
    out = out_dir(cfg)
    n_years = cfg["data"]["n_years"]
    df = pd.read_parquet(out / "clean.parquet")

    g = df.groupby("ITEM_ID")
    items = pd.DataFrame({
        "n_lines": g.size(),
        "P": g["PRICE_EXACT"].median(),
        "price_min": g["PRICE_EXACT"].min(),
        "price_max": g["PRICE_EXACT"].max(),
        "n_orders": g["ORDER_ID"].nunique(),
        "n_customers": g["CUSTOMER_ID"].nunique(),
        "n_machines": g["MACHINE_ID"].nunique(),
        "n_years_active": g["YEAR_IDX"].nunique(),
        "outlier_share": g["price_outlier"].mean(),
    }).reset_index()
    items["F"] = items["n_lines"] / n_years
    items.to_csv(out / "items.csv", index=False, encoding="utf-8-sig")

    # 월별 거래건수 (Y1-01 ~ Y6-12)
    df["MONTH"] = df["REQUEST_DATE"].dt.month
    m = df.groupby(["YEAR_IDX", "MONTH"]).agg(
        lines=("ITEM_ID", "size"), orders=("ORDER_ID", "nunique")).reset_index()
    m["label"] = "Y" + m["YEAR_IDX"].astype(str) + "-" + m["MONTH"].astype(str).str.zfill(2)
    m.to_csv(out / "monthly.csv", index=False, encoding="utf-8-sig")

    # 거래 집중도: 거래건수 분포
    dist = items["n_lines"].describe(percentiles=[.5, .75, .9, .99]).to_frame("n_lines").T
    s = items.sort_values("n_lines", ascending=False)["n_lines"]
    cum = s.cumsum() / s.sum()
    dist["items_once"] = int((items["n_lines"] == 1).sum())
    dist["items_le5"] = int((items["n_lines"] <= 5).sum())
    dist["top1pct_line_share"] = cum.iloc[max(1, len(s) // 100) - 1]
    dist["top10pct_line_share"] = cum.iloc[max(1, len(s) // 10) - 1]
    dist["items_lt12_per_year"] = int((items["F"] < 12).sum())
    dist.to_csv(out / "concentration.csv", index=False, encoding="utf-8-sig")
    print(dist.T.to_string())


if __name__ == "__main__":
    main()
