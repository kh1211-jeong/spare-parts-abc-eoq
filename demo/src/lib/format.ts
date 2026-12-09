export const pct1 = (x: number) => `${(x * 100).toFixed(1)}%`;
export const comma = (x: number) => Math.round(x).toLocaleString("ko-KR");
export const money = (x: number) =>
  x >= 100 ? comma(x) : x.toLocaleString("ko-KR", { maximumFractionDigits: 2, minimumFractionDigits: 2 });
export const num = (x: number, d = 2) => x.toLocaleString("ko-KR", { maximumFractionDigits: d, minimumFractionDigits: d });

// 히트맵 순차 팔레트: #F1F3FD, #2251FF, #051C2C 3단계 보간
const STOPS = [[0xf1, 0xf3, 0xfd], [0x22, 0x51, 0xff], [0x05, 0x1c, 0x2c]];
export function seqColor(t: number): string {
  const x = Math.min(1, Math.max(0, t)) * 2;
  const i = Math.min(1, Math.floor(x));
  const f = x - i;
  const c = STOPS[i].map((v, k) => Math.round(v + (STOPS[i + 1][k] - v) * f));
  return `rgb(${c.join(",")})`;
}
export const isDark = (t: number) => t > 0.42;

export const GRADE_COLOR: Record<string, string> = { A: "#051C2C", B: "#2251FF", C: "#A6B1BB" };
