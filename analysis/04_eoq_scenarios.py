"""q 3수준 x 비용환경 5수준 = 15개 EOQ 시나리오와 월 1회 정기발주 비교."""
import numpy as np
import pandas as pd

from common import load_config, out_dir


def eoq_table(items, cfg):
    e = cfg["eoq"]
    rows = []
    for q in e["q_list"]:
        for code, env in e["envs"].items():
            S = e["S0"] * env["s_mult"]
            h = e["h0"] * env["h_mult"]
            D = items["F"].to_numpy() * q
            H = items["P"].to_numpy() * h
            # S·h를 같은 배수로 바꾼 시나리오(A, E)가 B와 같은 값을 내도록 부동소수 오차 제거
            q_raw = np.round(np.sqrt(2 * D * S / H), 10)
            q_star = np.maximum(e["q_min"], q_raw)
            tc_star = D / q_star * S + q_star / 2 * H
            q_m = np.maximum(1, D / e["monthly_orders"])
            tc_m = D / q_m * S + q_m / 2 * H
            rows.append(pd.DataFrame({
                "ITEM_ID": items["ITEM_ID"].to_numpy(),
                "grade": items["grade"].to_numpy(),
                "q": q, "env": code, "scenario": f"q{q}-{code}",
                "S": S, "h": h, "D": D, "H": H,
                "Q_raw": q_raw, "Q_star": q_star, "clamped": q_raw < e["q_min"],
                "n_orders_star": D / q_star,
                "order_cost": D / q_star * S, "hold_cost": q_star / 2 * H,
                "TC_star": tc_star,
                "Q_m": q_m, "m_floor": D < e["monthly_orders"], "TC_m": tc_m,
                "saving": tc_m - tc_star,
                "saving_rate": (tc_m - tc_star) / tc_m,
            }))
    t = pd.concat(rows, ignore_index=True)
    # 하한 없이도 1회 주문량이 연간 수요를 넘는 품목 (주문주기 1년 초과)
    t["over_year"] = t["Q_raw"] > t["D"]
    # EOQ와 월 1회 정책이 같은 주문량이 되는 품목
    t["zero_saving"] = t["saving_rate"].abs() < 1e-9
    return t


def summarize(t, by):
    s = t.groupby(by).agg(
        items=("ITEM_ID", "size"),
        Q_median=("Q_star", "median"),
        Q_mean=("Q_star", "mean"),
        TC_star_sum=("TC_star", "sum"),
        TC_m_sum=("TC_m", "sum"),
        saving_rate_median=("saving_rate", "median"),
        saving_rate_mean=("saving_rate", "mean"),
        clamped_share=("clamped", "mean"),
        over_year_share=("over_year", "mean"),
        zero_saving_share=("zero_saving", "mean"),
        m_floor_share=("m_floor", "mean"),
    ).reset_index()
    # 합계 기준 절감률: 품목 전체 관련비용 합으로 계산
    s["saving_rate_total"] = (s["TC_m_sum"] - s["TC_star_sum"]) / s["TC_m_sum"]
    return s


def main():
    cfg = load_config()
    out = out_dir(cfg)
    items = pd.read_csv(out / "abc_items.csv")
    t = eoq_table(items, cfg)
    t.to_parquet(out / "eoq_scenarios.parquet", index=False)

    summarize(t, ["q", "env", "scenario"]).to_csv(
        out / "scenario_summary.csv", index=False, encoding="utf-8-sig")
    summarize(t, ["grade", "q", "env", "scenario"]).to_csv(
        out / "grade_scenario_summary.csv", index=False, encoding="utf-8-sig")

    # 이론 비율 검증: 하한이 걸리지 않은 Q_raw 기준
    piv = t.pivot_table(index="ITEM_ID", columns="scenario", values="Q_raw")
    checks = []
    for q in cfg["eoq"]["q_list"]:
        for num, den, theo in [("C", "B", np.sqrt(1.5)), ("D", "B", 1 / np.sqrt(1.5)),
                               ("A", "B", 1.0), ("E", "B", 1.0)]:
            r = piv[f"q{q}-{num}"] / piv[f"q{q}-{den}"]
            checks.append({"check": f"q{q} {num}/{den} Q*", "theory": theo,
                           "min": r.min(), "max": r.max()})
    for env in cfg["eoq"]["envs"]:
        for qn in (2, 5):
            r = piv[f"q{qn}-{env}"] / piv[f"q1-{env}"]
            checks.append({"check": f"{env} q{qn}/q1 Q*", "theory": np.sqrt(qn),
                           "min": r.min(), "max": r.max()})
    tcp = t.pivot_table(index="ITEM_ID", columns="scenario", values="TC_star")
    rawtc = t[~t["clamped"]]
    ok = set(rawtc[rawtc["scenario"] == "q1-A"]["ITEM_ID"]) & set(rawtc[rawtc["scenario"] == "q1-B"]["ITEM_ID"])
    r = (tcp.loc[list(ok), "q1-A"] / tcp.loc[list(ok), "q1-B"])
    checks.append({"check": "q1 A/B TC* (하한 미적용 품목)", "theory": 0.5, "min": r.min(), "max": r.max()})
    ck = pd.DataFrame(checks)
    # Q_raw를 소수 10자리로 반올림하므로 상대오차 1e-6까지 허용
    tol = 1e-6 * ck["theory"]
    ck["pass"] = (ck["min"] - ck["theory"]).abs().lt(tol) & (ck["max"] - ck["theory"]).abs().lt(tol)
    ck.to_csv(out / "eoq_checks.csv", index=False, encoding="utf-8-sig")

    # 하한 적용 후 실제 Q* 비율 (해석용)
    pq = t.pivot_table(index="ITEM_ID", columns="scenario", values="Q_star")
    eff = pd.DataFrame([
        {"ratio": "C/B", "q": q, "mean": (pq[f"q{q}-C"] / pq[f"q{q}-B"]).mean()}
        for q in cfg["eoq"]["q_list"]
    ] + [
        {"ratio": "D/B", "q": q, "mean": (pq[f"q{q}-D"] / pq[f"q{q}-B"]).mean()}
        for q in cfg["eoq"]["q_list"]
    ] + [
        {"ratio": "q5/q1", "q": 5, "mean": (pq["q5-B"] / pq["q1-B"]).mean()},
        {"ratio": "q2/q1", "q": 2, "mean": (pq["q2-B"] / pq["q1-B"]).mean()},
    ])
    eff.to_csv(out / "eoq_effective_ratios.csv", index=False, encoding="utf-8-sig")

    # 기준 시나리오(q=1, B) 절감률 상·하위 품목
    base = t[t["scenario"] == "q1-B"].merge(items[["ITEM_ID", "F", "P", "rank"]], on="ITEM_ID")
    cols = ["ITEM_ID", "grade", "rank", "F", "P", "D", "Q_star", "Q_m", "TC_star", "TC_m", "saving_rate"]
    base.sort_values(["saving_rate", "rank"], ascending=[False, True]).head(10)[cols].to_csv(
        out / "saving_top10.csv", index=False, encoding="utf-8-sig")
    base.sort_values(["saving_rate", "rank"], ascending=[True, True]).head(10)[cols].to_csv(
        out / "saving_bottom10.csv", index=False, encoding="utf-8-sig")
    # 절감률 구간별 품목수
    bins = [-1e-12, 1e-9, 0.1, 0.3, 0.5, 1.0]
    labels = ["0%", "0~10%", "10~30%", "30~50%", "50% 이상"]
    base["band"] = pd.cut(base["saving_rate"], bins=bins, labels=labels, include_lowest=True)
    base.groupby(["band", "grade"], observed=False).size().unstack(fill_value=0).to_csv(
        out / "saving_bands.csv", encoding="utf-8-sig")

    # 등급별 민감도: 비용환경·q 변화에 따른 TC*, Q*, 절감률 변화 폭
    g = summarize(t, ["grade", "scenario", "q", "env"])
    sens = []
    for grade, d in g.groupby("grade"):
        d = d.set_index("scenario")
        sens.append({
            "grade": grade,
            "Q_median_q1B": d.loc["q1-B", "Q_median"],
            "Q_median_q5B": d.loc["q5-B", "Q_median"],
            "TC_sum_q1B": d.loc["q1-B", "TC_star_sum"],
            "TC_C_over_B": d.loc["q1-C", "TC_star_sum"] / d.loc["q1-B", "TC_star_sum"],
            "TC_D_over_B": d.loc["q1-D", "TC_star_sum"] / d.loc["q1-B", "TC_star_sum"],
            "TC_q5_over_q1": d.loc["q5-B", "TC_star_sum"] / d.loc["q1-B", "TC_star_sum"],
            "saving_total_min": d["saving_rate_total"].min(),
            "saving_total_max": d["saving_rate_total"].max(),
            "saving_total_q1B": d.loc["q1-B", "saving_rate_total"],
            "saving_median_q1B": d.loc["q1-B", "saving_rate_median"],
            "clamped_share_q1B": d.loc["q1-B", "clamped_share"],
            "m_floor_share_q1B": d.loc["q1-B", "m_floor_share"],
            "over_year_share_q1B": d.loc["q1-B", "over_year_share"],
            "zero_saving_share_q1B": d.loc["q1-B", "zero_saving_share"],
        })
    pd.DataFrame(sens).to_csv(out / "grade_sensitivity.csv", index=False, encoding="utf-8-sig")

    # 데모 테스트용 fixture: 등급·빈도가 다른 품목 5개
    pick = []
    for grade in ["A", "B", "C"]:
        sub = items[items["grade"] == grade]
        pick.append(sub.iloc[0]["ITEM_ID"])
    pick.append(items[items["F"] < 1].iloc[0]["ITEM_ID"])
    pick.append(items[(items["F"] > 12) & (items["grade"] == "C")].iloc[0]["ITEM_ID"])
    fx = t[t["ITEM_ID"].isin(pick)].merge(items[["ITEM_ID", "F", "P"]], on="ITEM_ID")
    fx.to_csv(out / "eoq_fixture.csv", index=False, encoding="utf-8-sig")

    print(ck.to_string(index=False))
    print(eff.to_string(index=False))
    print(pd.read_csv(out / "grade_sensitivity.csv").T.to_string())
    print(pd.read_csv(out / "scenario_summary.csv")[
        ["scenario", "Q_median", "TC_star_sum", "TC_m_sum", "saving_rate_total", "saving_rate_median", "clamped_share"]
    ].to_string(index=False))


if __name__ == "__main__":
    main()
