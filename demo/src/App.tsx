import { useEffect, useState } from "react";
import { loadAll, type AppData } from "./lib/data";
import Overview from "./pages/Overview";
import Abc from "./pages/Abc";
import Simulator from "./pages/Simulator";
import Scenarios from "./pages/Scenarios";
import About from "./pages/About";

const TABS = [
  { key: "overview", label: "Overview" },
  { key: "abc", label: "ABC 분석" },
  { key: "eoq", label: "EOQ 시뮬레이터" },
  { key: "scenarios", label: "시나리오 비교" },
  { key: "about", label: "About" },
] as const;
type TabKey = (typeof TABS)[number]["key"];

const fromHash = (): TabKey => {
  const h = window.location.hash.replace("#", "");
  return (TABS.find((t) => t.key === h)?.key ?? "overview") as TabKey;
};

export default function App() {
  const [tab, setTab] = useState<TabKey>(fromHash);
  const [data, setData] = useState<AppData | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    loadAll().then(setData).catch((e) => setErr(String(e)));
    const on = () => setTab(fromHash());
    window.addEventListener("hashchange", on);
    return () => window.removeEventListener("hashchange", on);
  }, []);

  const go = (k: TabKey) => {
    window.location.hash = k;
    setTab(k);
    window.scrollTo(0, 0);
  };

  return (
    <>
      <header className="topbar">
        <div className="topbar-inner">
          <div className="brand">
            Spare Parts ABC·EOQ<span>B2B-Parts-Rec 시나리오 분석</span>
          </div>
          <nav className="tabs">
            {TABS.map((t) => (
              <button key={t.key} className={`tab ${tab === t.key ? "on" : ""}`} onClick={() => go(t.key)}>
                {t.label}
              </button>
            ))}
          </nav>
        </div>
      </header>
      <main>
        {err && <p className="warn">{err}</p>}
        {!data && !err && <p className="caption">데이터를 불러오는 중</p>}
        {data && tab === "overview" && <Overview d={data} />}
        {data && tab === "abc" && <Abc d={data} />}
        {data && tab === "eoq" && <Simulator d={data} />}
        {data && tab === "scenarios" && <Scenarios d={data} />}
        {data && tab === "about" && <About d={data} />}
        {data && (
          <footer>
            자료: B2B-Parts-Rec (Stefano, Zanichelli, Jannach), Zenodo CC BY 4.0. 발주비·보유비·구매수량은 가정값이며
            결과는 실제 최적 주문량이나 절감액이 아님. {data.meta.course} 팀 프로젝트
          </footer>
        )}
      </main>
    </>
  );
}
