import type { AppData } from "../lib/data";
import { comma } from "../lib/format";

export default function About({ d }: { d: AppData }) {
  const cfg = d.meta.config;
  return (
    <>
      <div className="label">ABOUT</div>
      <h1>결과는 가정 기반 시나리오 비교이며 실제 최적 주문량이 아님</h1>
      <p className="lede">
        {d.meta.course} 팀 프로젝트. {d.meta.team.join(", ")}
      </p>

      <div className="grid g-2 section">
        <div>
          <h2 className="warn">데이터 한계</h2>
          <ul className="plain">{d.meta.texts.limits.map((t) => <li key={t}>{t}</li>)}</ul>
        </div>
        <div>
          <h2>해석 원칙</h2>
          <ul className="plain">{d.meta.texts.principles.map((t) => <li key={t}>{t}</li>)}</ul>
        </div>
      </div>

      <div className="grid g-2 section">
        <div>
          <h2>가정값</h2>
          <table className="t">
            <tbody>
              <tr><td>기준 발주비 S0</td><td className="r">{cfg.S0} (PRICE_EXACT와 같은 통화단위)</td></tr>
              <tr><td>기준 연간 보유비율 h0</td><td className="r">{cfg.h0 * 100}%</td></tr>
              <tr><td>거래 1건당 구매수량 q</td><td className="r">{cfg.q_list.join(", ")}개</td></tr>
              <tr><td>Q* 하한</td><td className="r">{cfg.q_min}개</td></tr>
              <tr><td>ABC 경계 (W 누적)</td><td className="r">A ≤ {cfg.a_cut * 100}%, B ≤ {cfg.b_cut * 100}%</td></tr>
              {Object.entries(cfg.envs).map(([k, e]) => (
                <tr key={k}><td>비용환경 {k} {e.name}</td><td className="r">S = {e.s_mult === 1 ? "" : e.s_mult}S0, h = {e.h_mult === 1 ? "" : e.h_mult}h0</td></tr>
              ))}
            </tbody>
          </table>
        </div>
        <div>
          <h2>전처리</h2>
          <table className="t">
            <thead><tr><th>단계</th><th className="r">제거</th><th className="r">남은 건수</th></tr></thead>
            <tbody>
              {d.meta.cleaning.map((c) => (
                <tr key={c.step}>
                  <td>{c.step}<div className="caption">{c.description}{c.note ? `. ${c.note}` : ""}</div></td>
                  <td className="r">{comma(c.removed)}</td>
                  <td className="r">{comma(c.rows_after)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="hl">
        <h2 style={{ marginBottom: 6 }}>데이터 출처</h2>
        Stefano, Zanichelli, Jannach. "B2B-Parts-Rec: A Novel Dataset to Study Business-to-Business Recommendation
        Problems." Zenodo DOI 10.5281/zenodo.19492687 (CC BY 4.0). 식음료 제조업 고객사의 산업용 부품 구매 기록이며,
        품목 설명 컬럼은 임베딩 벡터라 분석에서 제외함.
      </div>
    </>
  );
}
