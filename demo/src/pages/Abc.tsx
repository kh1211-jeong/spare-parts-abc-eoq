import { useMemo, useState } from "react";
import { CartesianGrid, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { AppData } from "../lib/data";
import { buildAbc, classifyCounts } from "../lib/abc";
import { comma, pct1 } from "../lib/format";

const AX = { fontSize: 12, fill: "#666666" };

export default function Abc({ d }: { d: AppData }) {
  const { F, P, id } = d.items;
  const base = useMemo(() => buildAbc(F, P, id), [F, P, id]);
  const n = base.cum.length;
  const def = { a: d.meta.config.a_cut, b: d.meta.config.b_cut };
  const [a, setA] = useState(def.a);
  const [b, setB] = useState(def.b);

  const counts = classifyCounts(base.cum, a, b);
  const ref = classifyCounts(base.cum, def.a, def.b);

  // 파레토 곡선 표본 (품목 0.5% 간격)
  const curve = useMemo(() => {
    const pts = [{ x: 0, y: 0 }];
    for (let k = 1; k <= 200; k++) {
      const r = Math.min(n - 1, Math.round((k / 200) * n) - 1);
      pts.push({ x: (r + 1) / n, y: base.cum[r] });
    }
    return pts;
  }, [base, n]);

  const xA = counts.A / n;
  const xB = (counts.A + counts.B) / n;

  return (
    <>
      <div className="label">ABC 분석</div>
      <h1>
        품목 {pct1(xA)}가 W 누적 {Math.round(a * 100)}%를 차지함
      </h1>
      <p className="lede">
        W = F × P (연평균 거래건수 × 단가 중앙값). 거래 1건에 1개를 산다고 가정한 구매가치 대리지표이며 실제 연간
        사용금액이 아님. 경계를 움직이면 등급별 품목수가 바로 다시 계산됨.
      </p>
      <div className="grid g-8-4">
        <div>
          <ResponsiveContainer width="100%" height={380}>
            <LineChart data={curve} margin={{ top: 28, right: 16, bottom: 4, left: 4 }}>
              <CartesianGrid vertical={false} stroke="#E6E6E6" />
              <XAxis
                dataKey="x" type="number" domain={[0, 1]} tick={AX} tickLine={false}
                tickFormatter={(v) => `${Math.round(v * 100)}%`} axisLine={{ stroke: "#D0D0D0" }}
                label={{ value: "품목 누적 비중 (W 내림차순)", position: "insideBottom", offset: -2, fontSize: 12, fill: "#666" }}
                height={40}
              />
              <YAxis domain={[0, 1]} tick={AX} tickLine={false} axisLine={false} tickFormatter={(v) => `${Math.round(v * 100)}%`} width={44} />
              <Tooltip
                content={({ active, payload }) =>
                  active && payload?.length ? (
                    <div className="tt">
                      <div><span className="k">품목 상위 </span>{pct1(Number(payload[0].payload.x))}</div>
                      <div><span className="k">W 누적 </span>{pct1(Number(payload[0].payload.y))}</div>
                    </div>
                  ) : null
                }
              />
              <ReferenceLine y={a} stroke="#2251FF" strokeDasharray="4 4" />
              <ReferenceLine y={b} stroke="#2251FF" strokeDasharray="4 4" />
              <ReferenceLine x={xA} stroke="#2251FF" strokeDasharray="4 4" label={{ value: "A | B", position: "top", fontSize: 12, fill: "#2251FF" }} />
              <ReferenceLine x={xB} stroke="#2251FF" strokeDasharray="4 4" label={{ value: "B | C", position: "top", fontSize: 12, fill: "#2251FF" }} />
              <Line dataKey="y" stroke="#051C2C" strokeWidth={2} dot={false} isAnimationActive={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
        <div>
          <div className="ctrl">
            <div className="name">A 경계 (W 누적) {Math.round(a * 100)}%</div>
            <input type="range" min={0.5} max={0.85} step={0.01} value={a}
              onChange={(e) => { const v = Number(e.target.value); setA(v); if (b < v + 0.05) setB(Math.min(0.99, v + 0.05)); }} />
          </div>
          <div className="ctrl">
            <div className="name">B 경계 (W 누적) {Math.round(b * 100)}%</div>
            <input type="range" min={Math.min(0.99, a + 0.05)} max={0.99} step={0.01} value={b}
              onChange={(e) => setB(Number(e.target.value))} />
          </div>
          <button className="link" onClick={() => { setA(def.a); setB(def.b); }}>기준 70% / 90%로 되돌리기</button>
          <table className="t" style={{ marginTop: 18 }}>
            <thead>
              <tr><th>등급</th><th className="r">품목수</th><th className="r">비중</th><th className="r">기준 대비</th></tr>
            </thead>
            <tbody>
              {(["A", "B", "C"] as const).map((g) => (
                <tr key={g}>
                  <td className={`g${g}`}>{g}</td>
                  <td className="r">{comma(counts[g])}</td>
                  <td className="r">{pct1(counts[g] / n)}</td>
                  <td className="r">{counts[g] - ref[g] === 0 ? "0" : `${counts[g] - ref[g] > 0 ? "+" : ""}${comma(counts[g] - ref[g])}`}</td>
                </tr>
              ))}
              <tr>
                <td>합계</td><td className="r">{comma(n)}</td><td className="r">100.0%</td><td />
              </tr>
            </tbody>
          </table>
          <p className="note">기준 경계에서 A {comma(ref.A)}개, B {comma(ref.B)}개, C {comma(ref.C)}개</p>
        </div>
      </div>
    </>
  );
}
