# 산업용 제조설비 Spare Parts의 ABC 분석과 EOQ 재고비용 시나리오 평가

AI 기반 생산운영관리 팀 프로젝트 (백도현, 상예은, 정기흔, 정수한, 허윤성)

- 발표자료: `deck/final_presentation.pptx`
- 시연 데모: https://kh1211-jeong.github.io/spare-parts-abc-eoq/

## 데이터

Stefano, Zanichelli, Jannach. "B2B-Parts-Rec: A Novel Dataset to Study Business-to-Business Recommendation Problems."
Zenodo DOI [10.5281/zenodo.19492687](https://doi.org/10.5281/zenodo.19492687) (CC BY 4.0)

식음료 제조업 고객사의 산업용 부품 구매 기록. 원본 CSV 6개는 저장소에 포함하지 않음.
Zenodo에서 받아 `data/raw/`에 넣는다. 파일명 연도(2024~2029)는 익명화된 시간축이며 발표에서는 Y1~Y6로 표기함.

## 분석 범위

- 품목별 F(연평균 거래건수), P(단가 중앙값), W = F × P 기준 ABC 분류 (누적 70% / 90%)
- EOQ 15개 시나리오: 구매수량 q = 1, 2, 5 × 비용환경 A~E (발주비 S, 보유비율 h 배율)
- 기준정책: 월 1회 정기발주, Q_m = max(1, D/12)
- 수요예측, 기계학습, ROP·안전재고 추정은 범위 밖

구매수량, 발주비(S0 = 50), 보유비율(h0 = 20%)은 데이터에 없어 가정값을 씀.
결과는 실제 최적 주문량이나 실제 절감액이 아니라 가정에 따른 상대 비교임. 가정값은 `config.yaml`에서만 바꾼다.

## 실행

```
pip install pandas pyarrow matplotlib pyyaml python-pptx qrcode pillow
cd demo && npm ci && cd ..
python run_all.py        # 분석 01~06, PPT, 데모 빌드
make all                 # make가 있는 환경
cd demo && npx vitest run
```

| 단계 | 파일 | 산출물 |
|---|---|---|
| 전처리 | `analysis/01_load_clean.py` | `cleaning_log.csv`, `dataset_summary.csv` |
| 품목 집계 | `analysis/02_item_agg.py` | `items.csv`, `monthly.csv` |
| ABC | `analysis/03_abc.py` | `abc_items.csv`, `abc_summary.csv` |
| EOQ | `analysis/04_eoq_scenarios.py` | `scenario_summary.csv`, `grade_sensitivity.csv`, `eoq_checks.csv` |
| 차트 | `analysis/05_figures.py` | `outputs/figures/*.png` |
| 데모 데이터 | `analysis/06_export_demo.py` | `demo/public/data/*.json` |
| 발표자료 | `deck/build_deck.py` | `deck/final_presentation.pptx` |

PPT와 데모의 모든 수치는 `analysis/outputs/` 파일에서 읽는다.
