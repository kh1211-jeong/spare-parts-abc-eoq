import { useState } from "react";
import type { AppData, ScenarioRow } from "../lib/data";
import { isDark, num, pct1, seqColor } from "../lib/format";

const METRICS = {
  saving_rate_total: { label: "절감률 (합계 기준)", fmt: pct1 },
  Q_median: { label: "Q* 중앙값", fmt: (v: number) => `${num(v)}개` },
  clamped_share: { label: "Q* 하한 적용 비중", fmt: pct1 },
  over_year_share: { label: "주문주기 1년 초과 비중", fmt: pct1 },
} as const;
type MetricKey = keyof typeof METRICS;

export default function Scenarios({ d }: { d: AppData }) {
  const cfg = d.meta.config;
  const envs = Object.keys(cfg.envs);
  const [metric, setMetric] = useState<MetricKey>("saving_rate_total");
  const [group, setGroup] = useState<"전체" | "A" | "B" | "C">("전체");

  const rows: ScenarioRow[] = group === "전체" ? d.scenarios.total : d.scenarios.grade.filter((r) => r.grade === group);
  const get = (q: number, e: string) => rows.find((r) => r.q === q && r.env === e)![metric];
  const vals = cfg.q_list.flatMap((q) => envs.map((e) => get(q, e)));
  // 같은 지표는 등급을 바꿔도 같은 색 척도를 쓰도록 전체+등급 범위로 고정
  const all = [...d.scenarios.total, ...d.scenarios.grade].map((r) => r[metric]);
  const lo = Math.min(...all);
  const hi = Math.max(...all);
  const t = (v: number) => (hi === lo ? 0.5 : 0.1 + 0.9 * ((v - lo) / (hi - lo)));
  const m = METRICS[metric];

  const byGrade = (g: string, key: MetricKey) => d.scenarios.grade.filter((r) => r.grade === g).map((r) => r[key]);

  return (
    <>
      <div className="label">시나리오 비교</div>
      <h1>
        {group === "전체" ? "전체 품목" : `${group}등급`} 기준 {m.label}: {m.fmt(Math.min(...vals))} ~ {m.fmt(Math.max(...vals))}
      </h1>
      <p className="lede">
        구매수량 q 3수준 × 비용환경 5수준 = 15개 시나리오. 절감률은 월 1회 정기발주 대비 (ΣTC_m − ΣTC*) / ΣTC_m.
        A·B·E는 S/h 비율이 같아 Q*와 절감률이 같고 총비용 수준만 다름.
      </p>
      <div className="row section" style={{ alignItems: "flex-end" }}>
        <div className="ctrl">
          <div className="name">지표</div>
          <div className="seg">
            {(Object.keys(METRICS) as MetricKey[]).map((k) => (
              <button key={k} className={metric === k ? "on" : ""} onClick={() => setMetric(k)}>{METRICS[k].label}</button>
            ))}
          </div>
        </div>
        <div className="ctrl" style={{ flex: "0 0 auto" }}>
          <div className="name">품목군</div>
          <div className="seg">
            {(["전체", "A", "B", "C"] as const).map((g) => (
              <button key={g} className={group === g ? "on" : ""} onClick={() => setGroup(g)}>{g}</button>
            ))}
          </div>
        </div>
      </div>

      <div className="heat section">
        <div />
        {envs.map((e) => (
          <div key={e} className="h">{e} {cfg.envs[e].name}<br />S {cfg.envs[e].s_mult}배, h {cfg.envs[e].h_mult}배</div>
        ))}
        {cfg.q_list.map((q) => (
          <div key={q} style={{ display: "contents" }}>
            <div className="rh">q = {q}</div>
            {envs.map((e) => {
              const v = get(q, e);
              return (
                <div key={e} className="c" title={`q${q}-${e}: ${m.fmt(v)}`}
                  style={{ background: seqColor(t(v)), color: isDark(t(v)) ? "#fff" : "#333" }}>
                  {m.fmt(v)}
                </div>
              );
            })}
          </div>
        ))}
      </div>

      <h2>등급별 15개 시나리오 범위</h2>
      <table className="t">
        <thead>
          <tr><th>등급</th><th className="r">절감률 최소</th><th className="r">절감률 최대</th><th className="r">Q* 중앙값 최소</th><th className="r">Q* 중앙값 최대</th><th className="r">주문주기 1년 초과 (q1-B)</th></tr>
        </thead>
        <tbody>
          {["A", "B", "C"].map((g) => {
            const s = byGrade(g, "saving_rate_total");
            const qm = byGrade(g, "Q_median");
            const oy = d.scenarios.grade.find((r) => r.grade === g && r.scenario === "q1-B")!.over_year_share;
            return (
              <tr key={g}>
                <td className={`g${g}`}>{g}</td>
                <td className="r">{pct1(Math.min(...s))}</td>
                <td className="r">{pct1(Math.max(...s))}</td>
                <td className="r">{num(Math.min(...qm))}</td>
                <td className="r">{num(Math.max(...qm))}</td>
                <td className="r">{pct1(oy)}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
      <p className="note">
        C등급의 높은 절감률은 1회에 여러 해 분량을 주문하는 결과에서 나오며 노후화 비용은 반영하지 않음
      </p>
    </>
  );
}
