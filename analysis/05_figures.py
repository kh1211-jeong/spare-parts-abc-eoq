"""발표용 차트 PNG (300dpi). 디자인 규칙은 DESIGN.md 6절."""
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager

from common import load_config, out_dir

NAVY, BLUE, CYAN = "#051C2C", "#2251FF", "#00A9F4"
TEXT, MUTED, HAIR, HAIR2 = "#333333", "#666666", "#E6E6E6", "#D0D0D0"
GRAY = "#A6B1BB"
GRADE = {"A": NAVY, "B": BLUE, "C": GRAY}


def setup_font():
    names = {f.name for f in font_manager.fontManager.ttflist}
    for cand in ("Malgun Gothic", "NanumGothic"):
        if cand in names:
            if cand != "Malgun Gothic":
                warnings.warn("맑은 고딕 없음, NanumGothic으로 대체")
            plt.rcParams["font.family"] = cand
            break
    else:
        warnings.warn("한글 폰트를 찾지 못함")
    plt.rcParams.update({
        "axes.unicode_minus": False,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.edgecolor": HAIR2, "axes.linewidth": 0.8,
        "axes.labelcolor": MUTED, "axes.labelsize": 10,
        "xtick.color": MUTED, "ytick.color": MUTED,
        "xtick.labelsize": 10, "ytick.labelsize": 10,
        "axes.grid": True, "axes.grid.axis": "y",
        "grid.color": HAIR, "grid.linewidth": 0.5,
        "figure.facecolor": "white", "axes.facecolor": "white",
        "savefig.dpi": 300, "savefig.facecolor": "white",
        "text.color": TEXT,
    })


def save(fig, path):
    fig.savefig(path, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)


def pct(x, _=None):
    return f"{x * 100:.0f}%"


def pct1(x):
    return f"{x * 100:.1f}%"


def fig_monthly(out, fd):
    m = pd.read_csv(out / "monthly.csv")
    fig, ax = plt.subplots(figsize=(8.0, 3.6))
    x = np.arange(len(m))
    ax.plot(x, m["lines"], color=NAVY, lw=1.6)
    ticks = [i for i in x if m.loc[i, "MONTH"] == 1]
    ax.set_xticks(ticks, [f"Y{m.loc[i, 'YEAR_IDX']}" for i in ticks])
    ax.set_ylabel("월별 거래건수 (order line)")
    ax.set_ylim(0, m["lines"].max() * 1.15)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
    save(fig, fd / "fig_monthly.png")


def fig_longtail(out, fd):
    it = pd.read_csv(out / "items.csv")
    bins = [0, 1, 5, 11, 59, np.inf]
    labels = ["1건", "2~5건", "6~11건", "12~59건", "60건 이상"]
    it["band"] = pd.cut(it["n_lines"], bins=bins, labels=labels)
    g = it.groupby("band", observed=False).agg(items=("ITEM_ID", "size"), lines=("n_lines", "sum"))
    g["item_share"] = g["items"] / g["items"].sum()
    g["line_share"] = g["lines"] / g["lines"].sum()
    g.to_csv(out / "longtail_bands.csv", encoding="utf-8-sig")

    fig, ax = plt.subplots(figsize=(8.0, 4.0))
    x = np.arange(len(g))
    w = 0.38
    b1 = ax.bar(x - w / 2 - 0.01, g["item_share"], w, color=GRAY)
    b2 = ax.bar(x + w / 2 + 0.01, g["line_share"], w, color=BLUE)
    for bars in (b1, b2):
        for b in bars:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.01, pct1(b.get_height()),
                    ha="center", va="bottom", fontsize=10, color=TEXT)
    ax.set_xticks(x, labels)
    ax.set_xlabel("품목별 6년 누적 거래건수")
    ax.yaxis.set_major_formatter(pct)
    ax.set_ylim(0, max(g["item_share"].max(), g["line_share"].max()) * 1.32)
    ax.legend([b1, b2], ["품목수 비중", "거래건수 비중"], frameon=False, loc="upper left", ncol=2, fontsize=10)
    save(fig, fd / "fig_longtail.png")


def fig_pareto(out, fd, cfg):
    it = pd.read_csv(out / "abc_items.csv")
    n = len(it)
    it["item_pct"] = it["rank"] / n
    # 품목 1% 구간별 W 비중 막대
    it["bin"] = np.minimum((it["item_pct"] * 100).apply(np.ceil), 100)
    b = it.groupby("bin")["W_share"].sum()
    fig, ax = plt.subplots(figsize=(8.0, 4.2))
    ax.bar(b.index / 100 - 0.005, b.values, width=0.0085, color=HAIR2)
    ax.plot(np.r_[0, it["item_pct"]], np.r_[0, it["cum_share"]], color=NAVY, lw=2)
    for cut in (cfg["abc"]["a_cut"], cfg["abc"]["b_cut"]):
        x_cut = it.loc[it["cum_share"] <= cut, "item_pct"].max()
        ax.axhline(cut, color=BLUE, lw=0.9, ls=(0, (3, 3)))
        ax.axvline(x_cut, color=BLUE, lw=0.9, ls=(0, (3, 3)))
        ax.text(1.0, cut + 0.012, f"누적 {cut * 100:.0f}%", ha="right", va="bottom", fontsize=10, color=BLUE)
        ax.text(x_cut + 0.008, 0.03, f"상위 {x_cut * 100:.1f}%", fontsize=10, color=BLUE)
    s = pd.read_csv(out / "abc_summary.csv").set_index("grade")
    xa = s.loc["A", "item_share"]
    xb = xa + s.loc["B", "item_share"]
    for g, xm in (("A", xa / 2), ("B", (xa + xb) / 2), ("C", (xb + 1) / 2)):
        ax.text(xm, 1.05, g, ha="center", fontsize=11, fontweight="bold", color=GRADE[g] if g != "C" else MUTED)
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 1.1)
    ax.xaxis.set_major_formatter(pct)
    ax.yaxis.set_major_formatter(pct)
    ax.set_xlabel("품목 누적 비중 (W 내림차순)")
    ax.set_ylabel("W 누적 비중")
    save(fig, fd / "fig_pareto.png")


def fig_grade_scatter(out, fd):
    it = pd.read_csv(out / "abc_items.csv")
    rng = np.random.default_rng(0)
    fig, ax = plt.subplots(figsize=(8.0, 4.6))
    ax.grid(True, axis="both")
    for g in ("C", "B", "A"):
        d = it[it["grade"] == g]
        jit = np.exp(rng.normal(0, 0.06, len(d)))
        ax.scatter(d["F"] * jit, d["P"], s=4, color=GRADE[g], alpha=0.35 if g == "C" else 0.5,
                   linewidths=0, rasterized=True)
    med = it.groupby("grade")[["F", "P"]].median()
    for g, r in med.iterrows():
        ax.scatter(r["F"], r["P"], s=70, color=GRADE[g], edgecolor="white", linewidths=1.5, zorder=5)
        ax.annotate(f"{g} 중앙값  F {r['F']:.2f}, P {r['P']:,.0f}", (r["F"], r["P"]),
                    xytext=(10, -4 if g != "A" else 8), textcoords="offset points",
                    fontsize=10, color=TEXT, fontweight="bold",
                    bbox=dict(boxstyle="square,pad=0.25", fc="white", ec=HAIR2, lw=0.5))
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("F 연평균 거래건수 (log)")
    ax.set_ylabel("P 대표단가 (log)")
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}")
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
    save(fig, fd / "fig_grade_scatter.png")


def fig_env_ratio(out, fd, cfg):
    eff = pd.read_csv(out / "eoq_effective_ratios.csv")
    envs = cfg["eoq"]["envs"]
    theo = {k: np.sqrt(v["s_mult"] / v["h_mult"]) for k, v in envs.items()}
    e1 = eff[eff["q"] == 1].set_index("ratio")["mean"]
    actual = {"A": 1.0, "B": 1.0, "C": e1["C/B"], "D": e1["D/B"], "E": 1.0}
    codes = list(envs)
    fig, ax = plt.subplots(figsize=(8.0, 4.0))
    x = np.arange(len(codes))
    w = 0.36
    b1 = ax.bar(x - w / 2 - 0.01, [theo[c] for c in codes], w, color=BLUE)
    b2 = ax.bar(x + w / 2 + 0.01, [actual[c] for c in codes], w, color=GRAY)
    for bars in (b1, b2):
        for b in bars:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.02, f"{b.get_height():.3f}",
                    ha="center", fontsize=10, color=TEXT)
    ax.axhline(1, color=NAVY, lw=0.8)
    ax.set_xticks(x, [f"{c} {envs[c]['name']}" for c in codes])
    ax.set_ylabel("Q* / 기준(B) Q*")
    ax.set_ylim(0, 1.6)
    ax.legend([b1, b2], ["이론 비율 (하한 미적용)", "품목 평균 (Q* ≥ 1 하한 적용, q=1)"],
              frameon=False, loc="upper left", ncol=2, fontsize=10)
    save(fig, fd / "fig_env_ratio.png")


def fig_q_effect(out, fd, cfg):
    s = pd.read_csv(out / "scenario_summary.csv")
    eff = pd.read_csv(out / "eoq_effective_ratios.csv")
    b = s[s["env"] == "B"].set_index("q")
    qs = cfg["eoq"]["q_list"]
    theo = np.sqrt(qs)
    q_eff = [1.0] + [eff[(eff["ratio"] == f"q{q}/q1")]["mean"].iloc[0] for q in qs[1:]]
    tc_idx = (b["TC_star_sum"] / b.loc[1, "TC_star_sum"]).loc[qs].to_numpy()
    fig, ax = plt.subplots(figsize=(8.0, 4.2))
    series = [
        (theo, BLUE, "이론 √q (Q*, TC* 공통)"),
        (q_eff, NAVY, "Q* 품목 평균 (하한 적용)"),
        (tc_idx, GRAY, "TC* 합계"),
    ]
    for y, c, lab in series:
        ax.plot(qs, y, color=c, lw=2, marker="o", ms=8, markeredgecolor="white", markeredgewidth=1.5)
        ax.text(qs[-1] + 0.15, y[-1], f"{lab}  {y[-1]:.2f}배", va="center", fontsize=10, color=TEXT)
    ax.set_xticks(qs, [f"q = {q}" for q in qs])
    ax.set_xlim(0.6, 8.6)
    ax.set_ylim(0.8, 2.5)
    ax.set_ylabel("q = 1 대비 배수 (기준환경 B)")
    save(fig, fd / "fig_q_effect.png")


def heat_cmap():
    from matplotlib.colors import LinearSegmentedColormap
    return LinearSegmentedColormap.from_list("seq", ["#F1F3FD", BLUE, NAVY])


def fig_heatmap(out, fd, cfg, value="saving_rate_total", name="fig_heatmap_saving.png"):
    s = pd.read_csv(out / "scenario_summary.csv")
    envs = list(cfg["eoq"]["envs"])
    qs = cfg["eoq"]["q_list"]
    m = s.pivot(index="q", columns="env", values=value).loc[qs, envs]
    fig, ax = plt.subplots(figsize=(8.0, 3.4))
    ax.grid(False)
    vmin, vmax = m.values.min(), m.values.max()
    ax.imshow(m.values, cmap=heat_cmap(), vmin=vmin * 0.8, vmax=vmax, aspect="auto")
    for i in range(len(qs)):
        for j in range(len(envs)):
            v = m.values[i, j]
            dark = (v - vmin * 0.8) / (vmax - vmin * 0.8) > 0.45
            ax.text(j, i, pct1(v), ha="center", va="center",
                    fontsize=12, color="white" if dark else TEXT)
    ax.set_xticks(range(len(envs)), [f"{e} {cfg['eoq']['envs'][e]['name']}" for e in envs])
    ax.set_yticks(range(len(qs)), [f"q = {q}" for q in qs])
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    ax.set_xticks(np.arange(-0.5, len(envs)), minor=True)
    ax.set_yticks(np.arange(-0.5, len(qs)), minor=True)
    ax.grid(which="minor", color="white", lw=2)
    ax.tick_params(which="minor", length=0)
    save(fig, fd / name)


def fig_grade_range(out, fd):
    g = pd.read_csv(out / "grade_scenario_summary.csv")
    fig, ax = plt.subplots(figsize=(8.0, 3.8))
    ax.grid(True, axis="x")
    ax.grid(False, axis="y")
    grades = ["A", "B", "C"]
    for i, gr in enumerate(grades):
        d = g[g["grade"] == gr]
        y = len(grades) - 1 - i
        ax.hlines(y, d["saving_rate_total"].min(), d["saving_rate_total"].max(), color=HAIR2, lw=6)
        ax.scatter(d["saving_rate_total"], [y] * len(d), s=36, color=GRADE[gr],
                   edgecolor="white", linewidths=1, zorder=3)
        base = d[d["scenario"] == "q1-B"]["saving_rate_total"].iloc[0]
        ax.scatter([base], [y], s=110, facecolor="white", edgecolor=BLUE, linewidths=2, zorder=4)
        ax.text(d["saving_rate_total"].max() + 0.015, y,
                f"{d['saving_rate_total'].min() * 100:.1f}% ~ {d['saving_rate_total'].max() * 100:.1f}%",
                va="center", fontsize=11, color=TEXT)
    ax.set_yticks(range(len(grades)), [f"{g}등급" for g in reversed(grades)])
    ax.xaxis.set_major_formatter(pct)
    ax.set_xlim(0, 0.8)
    ax.set_ylim(-0.6, 2.6)
    ax.set_xlabel("월 1회 정기발주 대비 관련비용 절감률 (등급 합계 기준, 15개 시나리오)")
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.text(0.0, 2.45, "흰 원: 기준 시나리오 q=1, B", fontsize=10, color=BLUE)
    save(fig, fd / "fig_grade_range.png")


def main():
    cfg = load_config()
    out = out_dir(cfg)
    fd = cfg["paths"]["figures"]
    fd.mkdir(parents=True, exist_ok=True)
    setup_font()
    fig_monthly(out, fd)
    fig_longtail(out, fd)
    fig_pareto(out, fd, cfg)
    fig_grade_scatter(out, fd)
    fig_env_ratio(out, fd, cfg)
    fig_q_effect(out, fd, cfg)
    fig_heatmap(out, fd, cfg)
    fig_grade_range(out, fd)
    print("figures:", sorted(p.name for p in fd.glob("*.png")))


if __name__ == "__main__":
    main()
