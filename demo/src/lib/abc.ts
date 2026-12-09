// 경계 슬라이더로 재분류할 때 쓰는 누적비중 계산

export interface AbcBase {
  order: number[]; // W 내림차순 품목 인덱스
  cum: Float64Array; // 누적비중
}

export function buildAbc(F: number[], P: number[], ids: string[]): AbcBase {
  const n = F.length;
  const W = F.map((f, i) => f * P[i]);
  const order = Array.from({ length: n }, (_, i) => i).sort(
    (a, b) => W[b] - W[a] || (ids[a] < ids[b] ? -1 : ids[a] > ids[b] ? 1 : 0),
  );
  const total = W.reduce((s, w) => s + w, 0);
  const cum = new Float64Array(n);
  let acc = 0;
  order.forEach((idx, r) => {
    acc += W[idx];
    cum[r] = acc / total;
  });
  return { order, cum };
}

// 누적비중이 cut 이하인 품목 수 (이진 탐색)
export function countUpTo(cum: Float64Array, cut: number): number {
  let lo = 0;
  let hi = cum.length;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (cum[mid] <= cut) lo = mid + 1;
    else hi = mid;
  }
  return lo;
}

export function classifyCounts(cum: Float64Array, aCut: number, bCut: number) {
  const a = countUpTo(cum, aCut);
  const ab = countUpTo(cum, bCut);
  return { A: a, B: ab - a, C: cum.length - ab };
}

export function gradeOfRank(rank: number, counts: { A: number; B: number }): "A" | "B" | "C" {
  if (rank < counts.A) return "A";
  if (rank < counts.A + counts.B) return "B";
  return "C";
}
