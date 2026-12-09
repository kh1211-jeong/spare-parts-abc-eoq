// EOQ 계산은 이 파일에만 둔다. analysis/04_eoq_scenarios.py와 같은 식.

export interface EoqInput {
  F: number; // 연평균 거래건수
  P: number; // 대표단가
  q: number; // 거래 1건당 구매수량 가정
  S0: number;
  h0: number;
  sMult: number;
  hMult: number;
  qMin?: number;
  monthlyOrders?: number;
}

export interface EoqResult {
  D: number;
  S: number;
  h: number;
  H: number;
  Qraw: number;
  Qstar: number;
  clamped: boolean;
  nOrders: number;
  orderCost: number;
  holdCost: number;
  TC: number;
  Qm: number;
  nOrdersM: number;
  TCm: number;
  savingRate: number;
}

export function totalCost(D: number, S: number, H: number, Q: number): number {
  return (D / Q) * S + (Q / 2) * H;
}

// Python과 같이 소수 10자리 반올림 후 하한 적용
const round10 = (x: number) => Math.round(x * 1e10) / 1e10;

export function eoq(i: EoqInput): EoqResult {
  const qMin = i.qMin ?? 1;
  const mo = i.monthlyOrders ?? 12;
  const S = i.S0 * i.sMult;
  const h = i.h0 * i.hMult;
  const D = i.F * i.q;
  const H = i.P * h;
  const Qraw = round10(Math.sqrt((2 * D * S) / H));
  const Qstar = Math.max(qMin, Qraw);
  const TC = totalCost(D, S, H, Qstar);
  const Qm = Math.max(1, D / mo);
  const TCm = totalCost(D, S, H, Qm);
  return {
    D, S, h, H, Qraw, Qstar,
    clamped: Qraw < qMin,
    nOrders: D / Qstar,
    orderCost: (D / Qstar) * S,
    holdCost: (Qstar / 2) * H,
    TC,
    Qm,
    nOrdersM: D / Qm,
    TCm,
    savingRate: (TCm - TC) / TCm,
  };
}

// TC(Q) 곡선 표본점
export function costCurve(D: number, S: number, H: number, qMax: number, n = 120) {
  const lo = 0.5;
  const pts = [];
  for (let k = 0; k <= n; k++) {
    const Q = lo + ((qMax - lo) * k) / n;
    pts.push({ Q, order: (D / Q) * S, hold: (Q / 2) * H, total: totalCost(D, S, H, Q) });
  }
  return pts;
}
