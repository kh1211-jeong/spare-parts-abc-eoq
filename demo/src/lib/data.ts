// public/data/*.json 로드 (06_export_demo.py 산출물)

export interface Env { name: string; s_mult: number; h_mult: number }
export interface Meta {
  config: {
    S0: number; h0: number; q_list: number[]; q_min: number; monthly_orders: number;
    envs: Record<string, Env>; a_cut: number; b_cut: number; n_years: number;
  };
  dataset: { basis: string; rows: number; orders: number; customers: number; items: number }[];
  cleaning: { step: string; description: string; removed: number; rows_after: number; note: string }[];
  team: string[];
  course: string;
  texts: { limits: string[]; principles: string[] };
  demo_url: string;
}
export interface Overview {
  monthly: { label: string; lines: number; orders: number }[];
  longtail: { band: string; items: number; lines: number; item_share: number; line_share: number }[];
}
export interface ItemsRaw { id: string[]; P: number[]; grade: string[]; lines: number[]; customers: number[] }
export interface Items extends ItemsRaw { F: number[] }
export interface ScenarioRow {
  scenario: string; q: number; env: string; grade?: string;
  Q_median: number; saving_rate_total: number; saving_rate_median: number;
  clamped_share: number; over_year_share: number; zero_saving_share: number;
  TC_star_sum: number; TC_m_sum: number;
}
export interface Scenarios { total: ScenarioRow[]; grade: ScenarioRow[] }
export interface AppData { meta: Meta; overview: Overview; items: Items; scenarios: Scenarios }

async function get<T>(name: string): Promise<T> {
  const r = await fetch(`${import.meta.env.BASE_URL}data/${name}.json`);
  if (!r.ok) throw new Error(`${name}.json 로드 실패`);
  return r.json();
}

export async function loadAll(): Promise<AppData> {
  const [meta, overview, raw, scenarios] = await Promise.all([
    get<Meta>("meta"), get<Overview>("overview"), get<ItemsRaw>("items"), get<Scenarios>("scenarios"),
  ]);
  const F = raw.lines.map((l) => l / meta.config.n_years);
  return { meta, overview, items: { ...raw, F }, scenarios };
}
