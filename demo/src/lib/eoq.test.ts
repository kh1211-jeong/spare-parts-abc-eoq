import { describe, expect, it } from "vitest";
import fixture from "./__fixtures__/eoq_fixture.json";
import meta from "../../public/data/meta.json";
import items from "../../public/data/items.json";
import { eoq } from "./eoq";
import { buildAbc, classifyCounts } from "./abc";

type Row = (typeof fixture)[number];
const cfg = meta.config;
const envs = cfg.envs as Record<string, { s_mult: number; h_mult: number }>;

function close(a: number, b: number) {
  expect(Math.abs(a - b)).toBeLessThanOrEqual(1e-9 * Math.max(1, Math.abs(b)));
}

describe("eoq.ts가 Python 계산과 일치", () => {
  const ids = [...new Set(fixture.map((r: Row) => r.ITEM_ID))];
  it("fixture 품목은 5개", () => expect(ids.length).toBe(5));

  for (const r of fixture as Row[]) {
    it(`${r.ITEM_ID} q${r.q}-${r.env}`, () => {
      const e = envs[r.env];
      const o = eoq({ F: r.F, P: r.P, q: r.q, S0: cfg.S0, h0: cfg.h0, sMult: e.s_mult, hMult: e.h_mult });
      close(o.Qstar, r.Q_star);
      close(o.nOrders, r.n_orders_star);
      close(o.orderCost, r.order_cost);
      close(o.holdCost, r.hold_cost);
      close(o.TC, r.TC_star);
      close(o.Qm, r.Q_m);
      close(o.TCm, r.TC_m);
      close(o.savingRate, r.saving_rate);
    });
  }
});

describe("이론 비율", () => {
  const base = { F: 30, P: 5, q: 1, S0: cfg.S0, h0: cfg.h0 };
  it("발주비 1.5배면 Q* sqrt(1.5)배", () => {
    const b = eoq({ ...base, sMult: 1, hMult: 1 }).Qstar;
    const c = eoq({ ...base, sMult: 1.5, hMult: 1 }).Qstar;
    expect(c / b).toBeCloseTo(Math.sqrt(1.5), 8);
  });
  it("q=5면 Q* sqrt(5)배", () => {
    const a = eoq({ ...base, sMult: 1, hMult: 1 }).Qstar;
    const b = eoq({ ...base, q: 5, sMult: 1, hMult: 1 }).Qstar;
    expect(b / a).toBeCloseTo(Math.sqrt(5), 8);
  });
});

describe("ABC 재분류가 Python 결과와 일치", () => {
  it("기준 경계 70/90에서 등급별 품목수", () => {
    const F = items.lines.map((l: number) => l / cfg.n_years);
    const { cum } = buildAbc(F, items.P, items.id);
    const c = classifyCounts(cum, cfg.a_cut, cfg.b_cut);
    const py = { A: 0, B: 0, C: 0 } as Record<string, number>;
    items.grade.forEach((g: string) => (py[g] += 1));
    expect(c).toEqual(py);
  });
});
