import { Bar, BarChart, CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { AppData } from "../lib/data";
import { comma, pct1 } from "../lib/format";

const AX = { fontSize: 12, fill: "#666666" };

export default function Overview({ d }: { d: AppData }) {
  const raw = d.meta.dataset.find((x) => x.basis === "원자료")!;
  const cln = d.meta.dataset.find((x) => x.basis === "정제 후")!;
  const top = d.overview.longtail[d.overview.longtail.length - 1];
  const once = d.overview.longtail[0];
  return (
    <>
      <div className="label">OVERVIEW</div>
      <h1>
        품목 {pct1(top.item_share)}가 거래의 {pct1(top.line_share)}를 차지하는 롱테일 구조
      </h1>
      <p className="lede">
        식음료 제조업 고객사의 산업용 부품 구매 기록. 연도는 익명화된 시간축이라 Y1~Y6로 표기함. 아래 수치는 정제 후
        기준이며 괄호는 원자료 기준임.
      </p>
      <div className="kpis section">
        <div className="kpi">
          <div className="v blue">{comma(cln.rows)}</div>
          <div className="l">거래건수 order line (원자료 {comma(raw.rows)})</div>
        </div>
        <div className="kpi">
          <div className="v">{comma(cln.items)}</div>
          <div className="l">품목수 (원자료 {comma(raw.items)})</div>
        </div>
        <div className="kpi">
          <div className="v">{comma(cln.customers)}</div>
          <div className="l">고객사수</div>
        </div>
        <div className="kpi">
          <div className="v">
            6<small>년</small>
          </div>
          <div className="l">기간 Y1~Y6, 주문 {comma(cln.orders)}건</div>
        </div>
      </div>

      <div className="grid g-2 section">
        <div>
          <h2>월별 거래건수</h2>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={d.overview.monthly} margin={{ top: 8, right: 12, bottom: 0, left: 4 }}>
              <CartesianGrid vertical={false} stroke="#E6E6E6" />
              <XAxis dataKey="label" tick={AX} interval={11} tickLine={false} axisLine={{ stroke: "#D0D0D0" }} />
              <YAxis tick={AX} tickLine={false} axisLine={false} tickFormatter={comma} width={48} />
              <Tooltip formatter={(v) => [comma(Number(v)), "order line"]} />
              <Line dataKey="lines" stroke="#051C2C" strokeWidth={2} dot={false} activeDot={{ r: 4 }} isAnimationActive={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
        <div>
          <h2>품목별 6년 누적 거래건수 분포</h2>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={d.overview.longtail} margin={{ top: 8, right: 12, bottom: 0, left: 4 }} barGap={2}>
              <CartesianGrid vertical={false} stroke="#E6E6E6" />
              <XAxis dataKey="band" tick={AX} tickLine={false} axisLine={{ stroke: "#D0D0D0" }} />
              <YAxis tick={AX} tickLine={false} axisLine={false} tickFormatter={(v) => `${Math.round(v * 100)}%`} width={40} />
              <Tooltip formatter={(v, n) => [pct1(Number(v)), n]} />
              <Legend wrapperStyle={{ fontSize: 12 }} formatter={(v) => <span style={{ color: "#333" }}>{v}</span>} />
              <Bar dataKey="item_share" name="품목수 비중" fill="#A6B1BB" isAnimationActive={false} />
              <Bar dataKey="line_share" name="거래건수 비중" fill="#2251FF" isAnimationActive={false} />
            </BarChart>
          </ResponsiveContainer>
          <p className="note">
            {pct1(once.item_share)}의 품목은 6년 동안 한 번만 거래됨
          </p>
        </div>
      </div>
    </>
  );
}
