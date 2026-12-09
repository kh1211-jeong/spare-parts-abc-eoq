"""W = F x P 기준 ABC 분류."""
import pandas as pd

from common import load_config, out_dir


def classify(cum_share, a_cut, b_cut):
    # 누적비중이 경계 이하이면 상위 등급
    return pd.cut(cum_share, [-1, a_cut, b_cut, 2], labels=["A", "B", "C"]).astype(str)


def main():
    cfg = load_config()
    out = out_dir(cfg)
    a_cut, b_cut = cfg["abc"]["a_cut"], cfg["abc"]["b_cut"]
    items = pd.read_csv(out / "items.csv")

    items["W"] = items["F"] * items["P"]
    # 동률은 ITEM_ID로 정렬해 재현성 확보
    items = items.sort_values(["W", "ITEM_ID"], ascending=[False, True]).reset_index(drop=True)
    items["rank"] = items.index + 1
    items["W_share"] = items["W"] / items["W"].sum()
    items["cum_share"] = items["W_share"].cumsum()
    items["grade"] = classify(items["cum_share"], a_cut, b_cut)
    items.to_csv(out / "abc_items.csv", index=False, encoding="utf-8-sig")

    n = len(items)
    total_lines = items["n_lines"].sum()
    summ = items.groupby("grade").agg(
        items=("ITEM_ID", "size"),
        W_sum=("W", "sum"),
        lines=("n_lines", "sum"),
        F_median=("F", "median"),
        F_mean=("F", "mean"),
        P_median=("P", "median"),
        customers_median=("n_customers", "median"),
    ).reset_index()
    summ["item_share"] = summ["items"] / n
    summ["W_share"] = summ["W_sum"] / items["W"].sum()
    summ["line_share"] = summ["lines"] / total_lines
    summ.to_csv(out / "abc_summary.csv", index=False, encoding="utf-8-sig")

    # 경계 품목 확인 (각 경계 직전·직후)
    rows = []
    for cut in (a_cut, b_cut):
        i = int((items["cum_share"] <= cut).sum())
        rows.append(items.iloc[max(0, i - 2):i + 2][["rank", "ITEM_ID", "W", "cum_share", "grade"]]
                    .assign(boundary=cut))
    pd.concat(rows).to_csv(out / "abc_boundary.csv", index=False, encoding="utf-8-sig")

    assert summ["items"].sum() == n, "A+B+C 품목수가 전체와 다름"
    print(summ.to_string(index=False))
    print(pd.concat(rows).to_string(index=False))


if __name__ == "__main__":
    main()
