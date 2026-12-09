"""원본 CSV 6개 결합, 중복·가격 이상 제거, 단계별 건수 기록."""
import re

import pandas as pd

from common import load_config, out_dir

USECOLS = [
    "ORDER_ID", "CUSTOMER_ID", "REQUEST_DATE", "ITEM_ID", "PROJECT_ID",
    "LINE_ID", "MACHINE_ID", "PRODUCT_MODEL_ID", "LOCATION", "PRICE_EXACT",
]


def main():
    cfg = load_config()
    out = out_dir(cfg)
    files = sorted(cfg["paths"]["raw_dir"].glob(cfg["paths"]["raw_pattern"]))
    if len(files) != cfg["data"]["n_years"]:
        raise SystemExit(f"CSV {len(files)}개 발견, {cfg['data']['n_years']}개 필요")

    frames = []
    year_rows = []
    for f in files:
        year = int(re.match(r"(\d{4})", f.name).group(1))
        idx = year - cfg["data"]["first_file_year"] + 1
        df = pd.read_csv(
            f, sep=cfg["data"]["sep"], usecols=USECOLS,
            dtype={c: "string" for c in USECOLS if c != "PRICE_EXACT"},
        )
        df["PRICE_EXACT"] = pd.to_numeric(df["PRICE_EXACT"], errors="coerce")
        df["YEAR_IDX"] = idx
        frames.append(df)
        year_rows.append({"YEAR_IDX": idx, "rows_raw": len(df)})
    df = pd.concat(frames, ignore_index=True)
    df["REQUEST_DATE"] = pd.to_datetime(df["REQUEST_DATE"], errors="coerce")

    log = []

    def step(name, desc, before, after):
        log.append({"step": name, "description": desc, "rows_before": before,
                    "rows_after": after, "removed": before - after})

    n0 = len(df)
    raw_summary = {
        "rows": n0,
        "orders": df["ORDER_ID"].nunique(),
        "customers": df["CUSTOMER_ID"].nunique(),
        "items": df["ITEM_ID"].nunique(),
    }
    step("원자료", "CSV 6개 결합", n0, n0)

    key = ["ORDER_ID", "ITEM_ID", "REQUEST_DATE", "PRICE_EXACT"]
    # 제거 대상 중 10개 컬럼이 전부 같은 행과, 설비·프로젝트 등만 다른 행을 나눠 기록
    full_dup = int(df.duplicated(subset=USECOLS).sum())
    df = df.drop_duplicates(subset=key)
    step("중복 제거", "주문·품목·요청일·단가 완전 중복", n0, len(df))
    log[-1]["full_row_dup"] = full_dup
    log[-1]["partial_dup"] = log[-1]["removed"] - full_dup

    n1 = len(df)
    df = df[df["PRICE_EXACT"].notna()]
    step("단가 결측 제거", "PRICE_EXACT 결측", n1, len(df))

    n2 = len(df)
    df = df[df["PRICE_EXACT"] > 0]
    step("단가 0 이하 제거", "PRICE_EXACT <= 0", n2, len(df))

    # 극단값은 제거하지 않고 플래그만
    q1, q3 = df["PRICE_EXACT"].quantile([0.25, 0.75])
    upper = q3 + 3 * (q3 - q1)
    df["price_outlier"] = df["PRICE_EXACT"] > upper
    n_out = int(df["price_outlier"].sum())

    log_df = pd.DataFrame(log)
    log_df["note"] = ""
    log_df.loc[len(log_df)] = {
        "step": "극단값 플래그", "description": f"단가 > Q3 + 3·IQR ({upper:,.1f})",
        "rows_before": len(df), "rows_after": len(df), "removed": 0,
        "note": f"플래그 {n_out:,}건 (제거하지 않음)",
    }
    log_df.to_csv(out / "cleaning_log.csv", index=False, encoding="utf-8-sig")

    clean_summary = {
        "rows": len(df),
        "orders": df["ORDER_ID"].nunique(),
        "customers": df["CUSTOMER_ID"].nunique(),
        "items": df["ITEM_ID"].nunique(),
    }
    summ = pd.DataFrame([
        {"basis": "원자료", **raw_summary},
        {"basis": "정제 후", **clean_summary},
    ])
    summ["date_min"] = df["REQUEST_DATE"].min().date().isoformat()
    summ["date_max"] = df["REQUEST_DATE"].max().date().isoformat()
    summ["date_na"] = int(df["REQUEST_DATE"].isna().sum())
    summ["price_outlier_upper"] = upper
    summ.to_csv(out / "dataset_summary.csv", index=False, encoding="utf-8-sig")

    yr = pd.DataFrame(year_rows).merge(
        df.groupby("YEAR_IDX").size().rename("rows_clean").reset_index(), on="YEAR_IDX")
    yr.to_csv(out / "rows_by_year.csv", index=False, encoding="utf-8-sig")

    df.to_parquet(out / "clean.parquet", index=False)
    print(log_df.to_string(index=False))
    print(summ.to_string(index=False))
    print(yr.to_string(index=False))


if __name__ == "__main__":
    main()
