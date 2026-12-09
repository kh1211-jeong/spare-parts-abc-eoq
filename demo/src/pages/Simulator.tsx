import { useMemo, useState } from "react";
import {
  CartesianGrid, Line, LineChart, ReferenceDot, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import type { AppData } from "../lib/data";
import { costCurve, eoq } from "../lib/eoq";
import { comma, money, num, pct1 } from "../lib/format";

const AX = { fontSize: 12, fill: "#666666" };

export default function Simulator({ d }: { d: AppData }) {
  const cfg = d.meta.config;
  const { id, F, P, grade, lines, customers } = d.items;
  const envCodes = Object.keys(cfg.envs);

  // 기본 선택: 거래가 잦은 B등급 품목 (곡선 모양이 잘 보이는 예)
  const defaultIdx = useMemo(() => {
    let best = 0;
    for (let i = 0; i < id.length; i++) if (grade[i] === "B" && lines[i] > lines[best]) best = i;
    return best;
  }, [id, grade, lines]);

  const [sel, setSel] = useState(defaultIdx);
  const [query, setQuery] = useState("");
  const [gFilter, setGFilter] = useState<"전체" | "A" | "B" | "C">("전체");
  const [q, setQ] = useState(cfg.q_list[0]);
  const [env, setEnv] = useState("B");
  const [S0, setS0] = useState(cfg.S0);
  const [h0pct, setH0pct] = useState(cfg.h0 * 100);

  const matches = useMemo(() => {
    const s = query.trim().toUpperCase();
    const out: number[] = [];
    for (let i = 0; i < id.length && out.length < 40; i++) {
      if (gFilter !== "전체" && grade[i] !== gFilter) continue;
      if (s && !id[i].includes(s)) continue;
      out.push(i);
    }
    return out;
  }, [query, gFilter, id, grade]);

  const e = cfg.envs[env];
  const valid = S0 > 0 && h0pct > 0;
  const r = eoq({ F: F[sel], P: P[sel], q, S0: valid ? S0 : cfg.S0, h0: (valid ? h0pct : cfg.h0 * 100) / 100, sMult: e.s_mult, hMult: e.h_mult });
  const qMax = Math.max(4, r.Qstar * 3, r.Qm * 2);
  const curve = useMemo(() => costCurve(r.D, r.S, r.H, qMax), [r.D, r.S, r.H, qMax]);
  const yMax = Math.max(r.TC, r.TCm) * 2.2;
  const overYear = r.Qraw > r.D;

  return (
    <>
      <div className="label">EOQ 시뮬레이터</div>
      <h1>품목과 가정을 바꿔 EOQ와 월 1회 정기발주를 비교함</h1>
      <p className="lede">
        D = F × q, H = P × h, Q* = √(2DS/H) (하한 1개), TC(Q) = (D/Q)S + (Q/2)H. 기준정책은 Q_m = max(1, D/12).
        모든 비용은 가정값이며 PRICE_EXACT와 같은 통화단위임.
      </p>
      <div className="grid g-4-8">
        <aside>
          <div className="ctrl">
            <div className="name">품목 검색 (ITEM_ID, W 순위순)</div>
            <input type="text" placeholder="예: 3ADC" value={query} onChange={(ev) => setQuery(ev.target.value)} />
            <div className="seg wide" style={{ marginTop: 8 }}>
              {(["전체", "A", "B", "C"] as const).map((g) => (
                <button key={g} className={gFilter === g ? "on" : ""} onClick={() => setGFilter(g)}>{g}</button>
              ))}
            </div>
            <div className="list">
              {matches.length === 0 && <p className="note">일치하는 품목 없음</p>}
              {matches.map((i) => (
                <button key={id[i]} className={`item ${i === sel ? "on" : ""}`} onClick={() => setSel(i)}>
                  <span className={`g${grade[i]}`}>{grade[i]}</span>
                  <span>{id[i]}</span>
                  <span className="meta">F {num(F[i])} · P {comma(P[i])}</span>
                </button>
              ))}
            </div>
          </div>

          <div className="ctrl">
            <div className="name">구매수량 가정 q (거래 1건당)</div>
            <div className="seg">
              {cfg.q_list.map((v) => (
                <button key={v} className={q === v ? "on" : ""} onClick={() => setQ(v)}>q = {v}</button>
              ))}
            </div>
          </div>
          <div className="ctrl">
            <div className="name">비용환경</div>
            <div className="seg wide">
              {envCodes.map((c) => (
                <button key={c} className={env === c ? "on" : ""} onClick={() => setEnv(c)}>{c}</button>
              ))}
            </div>
            <div className="env-desc">
              {env} {e.name}: S = {e.s_mult === 1 ? "" : e.s_mult}S0, h = {e.h_mult === 1 ? "" : e.h_mult}h0
            </div>
          </div>
          <div className="ctrl row">
            <label>
              <div className="name" style={{ fontSize: 12, color: "var(--muted)", fontWeight: 700, marginBottom: 6 }}>기준 발주비 S0</div>
              <input type="number" min={1} step={5} value={S0} onChange={(ev) => setS0(Number(ev.target.value))} />
            </label>
            <label>
              <div className="name" style={{ fontSize: 12, color: "var(--muted)", fontWeight: 700, marginBottom: 6 }}>기준 보유비율 h0 (%)</div>
              <input type="number" min={1} step={1} value={h0pct} onChange={(ev) => setH0pct(Number(ev.target.value))} />
            </label>
          </div>
          {!valid && <p className="note warn">S0와 h0는 0보다 커야 함. 기준값으로 계산 중</p>}
          <button className="link" onClick={() => { setS0(cfg.S0); setH0pct(cfg.h0 * 100); setQ(cfg.q_list[0]); setEnv("B"); }}>
            기준 가정으로 되돌리기 (S0 = {cfg.S0}, h0 = {cfg.h0 * 100}%)
          </button>
        </aside>

        <section>
          <table className="t" style={{ marginBottom: 20 }}>
            <thead>
              <tr><th>ITEM_ID</th><th>등급</th><th className="r">F 연평균 거래</th><th className="r">P 단가</th><th className="r">6년 거래</th><th className="r">고객사</th></tr>
            </thead>
            <tbody>
              <tr>
                <td>{id[sel]}</td>
                <td className={`g${grade[sel]}`}>{grade[sel]}</td>
                <td className="r">{num(F[sel])}</td>
                <td className="r">{money(P[sel])}</td>
                <td className="r">{comma(lines[sel])}</td>
                <td className="r">{comma(customers[sel])}</td>
              </tr>
            </tbody>
          </table>

          <div className="kpis k5">
            <div className="kpi"><div className="v blue">{num(r.Qstar)}</div><div className="l">Q* 1회 주문량</div></div>
            <div className="kpi"><div className="v">{num(r.nOrders)}</div><div className="l">연간 발주횟수</div></div>
            <div className="kpi"><div className="v">{money(r.orderCost)}</div><div className="l">연간 주문비</div></div>
            <div className="kpi"><div className="v">{money(r.holdCost)}</div><div className="l">연간 보유비</div></div>
            <div className="kpi"><div className="v">{money(r.TC)}</div><div className="l">관련 총비용 TC*</div></div>
          </div>
          <div className="kpis k5" style={{ borderTop: 0 }}>
            <div className="kpi"><div className="v">{num(r.Qm)}</div><div className="l">월 1회 Q_m</div></div>
            <div className="kpi"><div className="v">{num(r.nOrdersM)}</div><div className="l">월 1회 발주횟수</div></div>
            <div className="kpi"><div className="v">{money(r.TCm)}</div><div className="l">월 1회 TC_m</div></div>
            <div className="kpi"><div className="v blue">{pct1(r.savingRate)}</div><div className="l">월 1회 대비 절감률</div></div>
            <div className="kpi"><div className="v">{num(r.D)}</div><div className="l">연간 수요 D</div></div>
          </div>

          <div style={{ marginTop: 24 }}>
            <h2>TC(Q) 곡선</h2>
            <ResponsiveContainer width="100%" height={320}>
              <LineChart data={curve} margin={{ top: 16, right: 20, bottom: 4, left: 4 }}>
                <CartesianGrid vertical={false} stroke="#E6E6E6" />
                <XAxis dataKey="Q" type="number" domain={[0.5, qMax]} tick={AX} tickLine={false}
                  tickFormatter={(v) => num(v, 1)} axisLine={{ stroke: "#D0D0D0" }}
                  label={{ value: "1회 주문량 Q", position: "insideBottom", offset: -2, fontSize: 12, fill: "#666" }} height={40} />
                <YAxis domain={[0, yMax]} allowDataOverflow tick={AX} tickLine={false} axisLine={false} tickFormatter={(v) => comma(v)} width={56} />
                <Tooltip
                  content={({ active, payload }) => {
                    if (!active || !payload?.length) return null;
                    const p = payload[0].payload;
                    return (
                      <div className="tt">
                        <div><span className="k">Q </span>{num(p.Q)}</div>
                        <div><span className="k">TC </span>{money(p.total)}</div>
                        <div><span className="k">주문비 </span>{money(p.order)}</div>
                        <div><span className="k">보유비 </span>{money(p.hold)}</div>
                      </div>
                    );
                  }}
                />
                <ReferenceLine x={1} stroke="#D0D0D0" strokeDasharray="2 3" />
                <Line dataKey="order" stroke="#A6B1BB" strokeWidth={1.5} dot={false} isAnimationActive={false} name="주문비" />
                <Line dataKey="hold" stroke="#00A9F4" strokeWidth={1.5} dot={false} isAnimationActive={false} name="보유비" />
                <Line dataKey="total" stroke="#051C2C" strokeWidth={2} dot={false} isAnimationActive={false} name="TC" />
                <ReferenceDot x={r.Qm} y={r.TCm} r={6} fill="#fff" stroke="#051C2C" strokeWidth={2}
                  label={{ value: "월 1회", position: "top", fontSize: 12, fill: "#333" }} />
                <ReferenceDot x={r.Qstar} y={r.TC} r={6} fill="#2251FF" stroke="#fff" strokeWidth={1.5}
                  label={{ value: "Q*", position: "bottom", fontSize: 12, fill: "#2251FF" }} />
              </LineChart>
            </ResponsiveContainer>
            <p className="note">선: 진한 색 TC, 회색 주문비, 하늘색 보유비. 점선은 Q = 1 하한</p>
            {r.clamped && <p className="note">EOQ 계산값 {num(r.Qraw, 3)}개가 1개 미만이라 하한 1개를 적용함</p>}
            {r.D < cfg.monthly_orders && <p className="note">연간 수요가 12개 미만이라 월 1회 정책도 1개씩 주문함 (Q_m 하한)</p>}
            {overYear && <p className="note">Q*가 연간 수요보다 커서 주문주기가 1년을 넘음. 노후화·보관 기간을 함께 검토해야 함</p>}
          </div>
        </section>
      </div>
    </>
  );
}
