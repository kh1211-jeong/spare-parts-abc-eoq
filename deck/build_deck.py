"""발표 PPT 생성. 모든 수치는 analysis/outputs 파일에서 읽는다."""
import sys
from pathlib import Path

import pandas as pd
import qrcode
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "analysis"))
from common import load_config  # noqa: E402

FONT = "맑은 고딕"
C = {k: RGBColor.from_string(v) for k, v in {
    "navy": "051C2C", "blue": "2251FF", "cyan": "00A9F4", "tint": "D9E8FC",
    "ink": "000000", "text": "333333", "muted": "666666", "hair": "E6E6E6",
    "hair2": "D0D0D0", "white": "FFFFFF", "soft": "F7F7F7", "error": "D51F31",
    "gray": "A6B1BB", "navy_muted": "9FB0BE",
}.items()}
GRADE_C = {"A": C["navy"], "B": C["blue"], "C": C["gray"]}

W_IN, H_IN = 13.333, 7.5
ML, CW, GUT = 0.6, (13.333 - 1.2 - 11 * 0.2) / 12, 0.2
SOURCE = "자료: B2B-Parts-Rec (Stefano, Zanichelli, Jannach), Zenodo CC BY 4.0. 팀 분석"


def col_x(i):
    return ML + i * (CW + GUT)


def span(n):
    return n * CW + (n - 1) * GUT


# ---------- 숫자 형식 ----------
def p1(x):
    return f"{x * 100:.1f}%"


def n0(x):
    return f"{x:,.0f}"


def f2(x):
    return f"{x:.2f}"


# ---------- 기본 도형 ----------
def set_font(run, size, bold=False, color="text"):
    f = run.font
    f.size = Pt(size)
    f.bold = bold
    f.color.rgb = C[color] if isinstance(color, str) else color
    f.name = FONT
    rpr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rpr.find(qn(tag))
        if el is None:
            el = rpr.makeelement(qn(tag), {})
            rpr.append(el)
        el.set("typeface", FONT)


def text(slide, x, y, w, h, paras, size=14, color="text", bold=False, align="l",
         anchor="t", spacing=1.3, after=6):
    """paras: str 또는 [str | [(텍스트, {옵션})...]]"""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0)
    tf.margin_top = tf.margin_bottom = Inches(0)
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    if isinstance(paras, str):
        paras = [paras]
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        para.line_spacing = spacing
        para.space_after = Pt(after)
        runs = p if isinstance(p, list) else [(p, {})]
        for t, o in runs:
            r = para.add_run()
            r.text = t
            set_font(r, o.get("size", size), o.get("bold", bold), o.get("color", color))
    return tb


def rect(slide, x, y, w, h, fill):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = C[fill]
    s.line.fill.background()
    _drop_style(s)
    return s


def _drop_style(shape):
    # 테마 기본 스타일(그림자·효과)을 떼어 DESIGN.md의 그림자 금지 규칙을 지킴
    st = shape._element.find(qn("p:style"))
    if st is not None:
        shape._element.remove(st)


def line(slide, x1, y1, x2, y2, color="hair", pt=0.5):
    ln = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    ln.line.color.rgb = C[color]
    ln.line.width = Pt(pt)
    _drop_style(ln)
    return ln


def image(slide, path, x, y, w, h):
    """박스 안에 비율 유지해 넣고 좌상단 정렬"""
    with Image.open(path) as im:
        iw, ih = im.size
    scale = min(w / iw, h / ih)
    slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(iw * scale), Inches(ih * scale))
    return ih * scale


def notes(slide, s):
    tf = slide.notes_slide.notes_text_frame
    tf.text = s
    for p in tf.paragraphs:
        for r in p.runs:
            set_font(r, 12)


def highlight(slide, x, y, w, h, paras, size=14):
    rect(slide, x, y, w, h, "tint")
    rect(slide, x, y, 0.055, h, "blue")
    text(slide, x + 0.25, y + 0.15, w - 0.4, h - 0.3, paras, size=size, anchor="m")


def table(slide, x, y, widths, header, rows, aligns, row_h=0.42, size=12, head_size=11,
          color_first=None):
    """세로선 없는 표. 헤더 하단 hairline-strong, 행 사이 hairline"""
    total = sum(widths)
    cx = [x + sum(widths[:i]) for i in range(len(widths))]
    pad = 0.08
    for i, h in enumerate(header):
        text(slide, cx[i] + pad, y, widths[i] - 2 * pad, row_h, h, size=head_size, bold=True,
             color="muted", align=aligns[i], anchor="b")
    yy = y + row_h + 0.05
    line(slide, x, yy, x + total, yy, "hair2", 1)
    for r in rows:
        rh = r.get("h", row_h) if isinstance(r, dict) else row_h
        cells = r["cells"] if isinstance(r, dict) else r
        for i, v in enumerate(cells):
            col = "text"
            b = False
            if color_first and i == 0:
                col = color_first.get(v, "text")
                b = True
            text(slide, cx[i] + pad, yy, widths[i] - 2 * pad, rh, v, size=size, color=col, bold=b,
                 align=aligns[i], anchor="m", after=0)
        yy += rh
        line(slide, x, yy, x + total, yy, "hair", 0.5)
    return yy


# ---------- 슬라이드 틀 ----------
class Deck:
    def __init__(self, total):
        self.prs = Presentation()
        self.prs.slide_width = Inches(W_IN)
        self.prs.slide_height = Inches(H_IN)
        self.blank = self.prs.slide_layouts[6]
        self.total = total
        self.n = 0

    def new(self, label=None, title=None, source=SOURCE, assume=None, dark=False):
        s = self.prs.slides.add_slide(self.blank)
        self.n += 1
        if dark:
            rect(s, 0, 0, W_IN, H_IN, "navy")
            return s
        if label:
            text(s, ML, 0.5, span(12), 0.25, label, size=11, bold=True, color="blue")
        if title:
            text(s, ML, 0.75, span(12), 0.75, title, size=24, bold=True, color="navy",
                 spacing=1.1, anchor="t", after=0)
        line(s, 0, 1.55, W_IN, 1.55, "hair2", 0.5)
        cap = source + (f"  |  {assume}" if assume else "")
        text(s, ML, 7.05, span(10), 0.25, cap, size=10, color="muted")
        text(s, col_x(10), 7.05, span(2), 0.25, f"{self.n:02d} / {self.total:02d}", size=10,
             color="muted", align="r")
        return s


# ---------- 본문 ----------
def build(cfg):
    out = cfg["paths"]["outputs"]
    fig = cfg["paths"]["figures"]
    rd = lambda f: pd.read_csv(out / f)  # noqa: E731
    ds = rd("dataset_summary.csv").set_index("basis")
    raw, cln = ds.loc["원자료"], ds.loc["정제 후"]
    cl = rd("cleaning_log.csv").set_index("step")
    lt = rd("longtail_bands.csv").set_index("band")
    conc = rd("concentration.csv").iloc[0]
    abc = rd("abc_summary.csv").set_index("grade")
    sens = rd("grade_sensitivity.csv").set_index("grade")
    sc = rd("scenario_summary.csv").set_index("scenario")
    eff = rd("eoq_effective_ratios.csv")
    ck = rd("eoq_checks.csv")
    e = cfg["eoq"]
    S0, h0 = e["S0"], e["h0"]
    assume = f"가정: S0={S0}, h0={h0 * 100:.0f}%"
    n_items = int(cln["items"])
    w_thr = 2 * S0 / h0
    a_cut, b_cut = cfg["abc"]["a_cut"], cfg["abc"]["b_cut"]

    assert ck["pass"].all(), "EOQ 이론 비율 검증 실패"

    d = Deck(18)

    # 01 표지
    s = d.new(dark=True)
    text(s, ML, 2.35, span(10), 0.3, f"{cfg['deck']['course']} 팀 프로젝트", size=12, bold=True, color="cyan")
    text(s, ML, 2.8, span(11), 1.7,
         ["산업용 제조설비 Spare Parts의", "ABC 분석과 EOQ 재고비용 시나리오 평가"],
         size=40, color="white", spacing=1.15, after=0)
    line(s, ML, 4.75, ML + 1.2, 4.75, "blue", 2)
    text(s, ML, 4.95, span(10), 0.3, "B2B-Parts-Rec 실거래 데이터 기반, 수요예측과 기계학습은 범위에서 제외",
         size=14, color="navy_muted")
    text(s, ML, 6.45, span(10), 0.3, "   ".join(cfg["deck"]["team"]), size=14, color="white")
    notes(s, "산업용 제조설비 예비부품의 구매 실거래 데이터로 ABC 분석과 EOQ 시나리오 평가를 진행함. "
             "수요예측이나 기계학습 없이 관측된 거래빈도와 단가에 명시적 가정을 결합한 시나리오 분석임.")

    # 02 문제 정의와 연구 질문 (Two-column contrast)
    s = d.new("문제 정의", "예비부품은 자주 주문하면 발주비가, 한 번에 많이 사면 보유비가 커짐")
    lx, rx = col_x(0), col_x(6)
    for x, head, body in (
        (lx, "적게, 자주 주문", ["발주·운송·검수 처리 횟수 증가", "주문 사이 결품 시 설비 정지 위험"]),
        (rx, "많이, 가끔 주문", ["창고 공간과 자본이 묶이는 보유비 증가", "저회전 부품은 노후화·사장 위험"]),
    ):
        text(s, x, 1.9, span(6) - 0.3, 0.4, head, size=16, bold=True, color="navy")
        text(s, x, 2.4, span(6) - 0.3, 1.2, ["- " + b for b in body], size=15)
    line(s, col_x(6) - GUT / 2 - 0.15, 1.95, col_x(6) - GUT / 2 - 0.15, 3.5, "hair", 0.75)
    text(s, ML, 3.95, span(12), 0.3, "연구 질문", size=11, bold=True, color="blue")
    qs = [
        "1. 거래빈도와 단가로 ABC 분류를 하면 구매가치는 얼마나 소수 품목에 몰리는가",
        "2. 구매수량, 발주비, 보유비 가정이 바뀌면 EOQ와 관련비용은 어떻게 움직이는가",
        "3. 월 1회 정기발주 대비 EOQ의 비용 차이는 어떤 등급에서 크게 나타나는가",
    ]
    highlight(s, ML, 4.3, span(12), 2.2, qs, size=15)
    notes(s, "예비부품 주문은 발주비와 보유비의 상충 관계에서 결정됨. "
             "이번 분석은 이 상충을 실거래 데이터와 가정값으로 정량 비교하는 것이 목표임. "
             "연구 질문은 집중도, 가정 민감도, 등급별 효과 세 가지로 정리함.")

    # 03 데이터 소개 (Big number)
    s = d.new("데이터", f"식음료 제조업 고객사 {int(raw['customers'])}곳의 부품 구매 {n0(raw['rows'])}건을 사용함")
    bigs = [(n0(raw["rows"]), "order line (원자료)"), (n0(raw["orders"]), "주문"),
            (n0(raw["items"]), "품목 (ITEM_ID)")]
    for i, (v, lab) in enumerate(bigs):
        y = 1.95 + i * 1.6
        text(s, ML, y, span(5), 0.9, v, size=48, bold=True, color="ink" if i else "blue", after=0)
        text(s, ML, y + 0.9, span(5), 0.35, lab, size=12, color="muted")
    rows = [
        ["출처", "Zenodo DOI 10.5281/zenodo.19492687"],
        ["고객사", f"{int(raw['customers'])}곳, 식음료 제조업 설비 운영사"],
        ["기간", "6개년, 연도는 익명화되어 Y1~Y6로 표기"],
        ["사용 컬럼", "주문·품목·고객사·설비 ID, 요청일, 단가"],
        ["제외 컬럼", "*_DESCRIPTION 4종 (임베딩 벡터, 원문 복원 불가)"],
        ["구분자", "세미콜론, 연도별 CSV 6개"],
    ]
    table(s, col_x(5), 2.0, [1.6, span(7) - 1.6], ["항목", "내용"], rows, ["l", "l"], row_h=0.55, size=13)
    notes(s, "B2B-Parts-Rec는 산업용 설비 제조사의 예비부품 B2B 거래 기록임. "
             "고객사는 식음료 제조업체이고, 파일명 연도는 익명화된 시간축이라 Y1에서 Y6로 표기함. "
             "품목 설명 컬럼은 임베딩 벡터라 분석에서 제외함.")

    # 04 데이터 한계 (Two-column contrast)
    s = d.new("데이터의 한계", "데이터에서 직접 관측되는 값은 거래빈도와 단가뿐임")
    text(s, lx, 1.9, span(6) - 0.3, 0.4, "관측 가능", size=16, bold=True, color="navy")
    obs = ["주문·품목·고객사 식별자", "요청일 (월별 거래건수 산출)", "거래 단가 PRICE_EXACT",
           "설비·프로젝트·지역 식별자"]
    text(s, lx, 2.45, span(6) - 0.3, 3.5, ["- " + o for o in obs], size=15, after=10)
    line(s, col_x(6) - GUT / 2 - 0.15, 1.95, col_x(6) - GUT / 2 - 0.15, 6.4, "hair", 0.75)
    text(s, rx, 1.9, span(6), 0.4, "관측 불가, 본 분석의 처리", size=16, bold=True, color="error")
    rows = [["구매수량", "q = 1, 2, 5개 가정"], ["발주비", f"S0 = {S0} 가정, 0.5~1.5배"],
            ["보유비율", f"h0 = {h0 * 100:.0f}% 가정, 0.5~1.5배"],
            ["리드타임", "ROP·안전재고 추정 제외"], ["현재 재고", "재고 수준 평가 제외"]]
    table(s, rx, 2.3, [1.5, span(6) - 1.5], ["항목", "처리"], rows, ["l", "l"], row_h=0.55, size=14)
    notes(s, "실제 구매수량, 발주비, 보유비, 리드타임, 재고는 데이터에 없음. "
             "그래서 구매수량과 비용은 가정값으로 두고 그 변화에 따른 결과를 비교함. "
             "리드타임이 없으므로 재주문점과 안전재고는 다루지 않음.")

    # 05 분석 프레임워크 (Flow)
    s = d.new("분석 절차", "품목 집계에서 등급별 관리방안까지 5단계로 분석함")
    steps = [
        ("01", "품목별 집계", ["F = 연평균 거래건수", "P = 단가 중앙값"]),
        ("02", "ABC 분류", ["W = F × P 내림차순", f"누적 {a_cut * 100:.0f}%, {b_cut * 100:.0f}% 경계"]),
        ("03", "EOQ 15개 시나리오", ["q 3수준 × 비용환경 5수준", "Q*, 주문비, 보유비"]),
        ("04", "월 1회 정책 비교", ["Q_m = max(1, D/12)", "관련비용 절감률"]),
        ("05", "등급별 관리방안", ["Q*, 절감률, 민감도", "A·B·C 관리 우선순위"]),
    ]
    sw = (span(12) - 4 * 0.25) / 5
    for i, (no, head, body) in enumerate(steps):
        x = ML + i * (sw + 0.25)
        rect(s, x, 2.0, sw, 0.028, "blue")
        text(s, x, 2.2, sw, 0.5, no, size=24, bold=True, color="blue", after=0)
        text(s, x, 2.85, sw, 0.4, head, size=16, bold=True, color="navy", after=0)
        text(s, x, 3.4, sw, 1.0, body, size=13, color="text", after=4)
    rect(s, ML, 4.9, span(12), 1.5, "soft")
    text(s, ML + 0.3, 5.05, span(12) - 0.6, 1.2, [
        [("D = F × q,  H = P × h", {"color": "navy", "size": 15})],
        [("Q* = √(2DS / H),  Q* ≥ 1", {"size": 15})],
        [("TC(Q) = (D / Q)S + (Q / 2)H", {"size": 15})],
    ], anchor="m", after=2)
    notes(s, "먼저 품목별로 연평균 거래건수와 대표단가를 구함. "
             "두 값을 곱한 W로 ABC 등급을 나누고, 구매수량과 비용 가정을 바꿔 15개 EOQ 시나리오를 계산함. "
             "마지막으로 월 1회 정기발주와 비교해 등급별 관리방안을 도출함.")

    # 06 전처리 (Table)
    use_ratio = cln["rows"] / raw["rows"]
    s = d.new("전처리", f"원자료 {n0(raw['rows'])}건 중 {n0(cln['rows'])}건({p1(use_ratio)})을 분석에 사용함")
    dup = cl.loc["중복 제거"]
    rows = [
        ["원자료", "CSV 6개 결합", "", n0(cl.loc["원자료", "rows_after"])],
        ["중복 제거", "주문·품목·요청일·단가가 같은 행", n0(dup["removed"]), n0(dup["rows_after"])],
        ["단가 결측", "PRICE_EXACT 없음", n0(cl.loc["단가 결측 제거", "removed"]),
         n0(cl.loc["단가 결측 제거", "rows_after"])],
        ["단가 0 이하", "PRICE_EXACT ≤ 0", n0(cl.loc["단가 0 이하 제거", "removed"]),
         n0(cl.loc["단가 0 이하 제거", "rows_after"])],
        ["극단값 표시", cl.loc["극단값 플래그", "description"], "0", n0(cl.loc["극단값 플래그", "rows_after"])],
    ]
    yy = table(s, ML, 1.95, [1.6, 3.6, 1.2, 1.5], ["단계", "기준", "제거", "남은 건수"], rows,
               ["l", "l", "r", "r"], row_h=0.45, size=13)
    rows2 = [["order line", n0(raw["rows"]), n0(cln["rows"])], ["주문", n0(raw["orders"]), n0(cln["orders"])],
             ["고객사", n0(raw["customers"]), n0(cln["customers"])], ["품목", n0(raw["items"]), n0(cln["items"])]]
    table(s, ML, yy + 0.25, [1.6, 2.0, 2.0], ["구분", "원자료 기준", "정제 후 기준"], rows2,
          ["l", "r", "r"], row_h=0.3, size=12)
    px = col_x(8)
    rect(s, px, 1.95, span(4), 4.75, "soft")
    text(s, px + 0.25, 2.15, span(4) - 0.5, 4.4, [
        [("중복 제거 내역", {"bold": True, "color": "navy"})],
        f"10개 컬럼이 모두 같은 행 {n0(dup['full_row_dup'])}건",
        f"설비·프로젝트만 다른 행 {n0(dup['partial_dup'])}건, 기준에 따라 함께 제거",
        "",
        [("극단값", {"bold": True, "color": "navy"})],
        f"{cl.loc['극단값 플래그', 'note']}. 고가 부품도 실제 거래이므로 분석에 포함",
    ], size=13)
    notes(s, "중복 기준은 주문, 품목, 요청일, 단가 네 컬럼이 모두 같은 경우로 정함. "
             f"제거된 {n0(dup['removed'])}건 중 {n0(dup['full_row_dup'])}건은 완전히 같은 행이었음. "
             "단가 0 이하 행은 비용 계산이 불가능해 제외했고, 극단값은 실제 고가 부품일 수 있어 표시만 함.")

    # 07 거래 집중도 (Chart + Takeaway)
    top = lt.loc["60건 이상"]
    once = lt.loc["1건"]
    s = d.new("거래 집중도",
              f"품목 {p1(top['item_share'])}가 거래의 {p1(top['line_share'])}를 차지하고 {p1(once['item_share'])}는 6년간 1번만 거래됨")
    image(s, fig / "fig_longtail.png", ML, 1.85, span(8), 4.95)
    px = col_x(8)
    rect(s, px, 1.95, span(4), 4.75, "soft")
    lt12 = conc["items_lt12_per_year"] / conc["count"]
    text(s, px + 0.25, 2.15, span(4) - 0.5, 4.4, [
        [("해석", {"bold": True, "color": "navy"})],
        f"품목별 6년 누적 거래건수 중앙값 {conc['50%']:.0f}건",
        f"상위 10% 품목이 거래건수의 {p1(conc['top10pct_line_share'])} 차지",
        f"연평균 12건 미만 품목 {p1(lt12)}. 월 1회 정책에서 1개씩 주문하는 하한이 걸리는 품목임",
    ], size=13)
    notes(s, "거래는 소수 품목에 몰려 있고, 대부분의 품목은 거의 팔리지 않는 롱테일 구조임. "
             f"연평균 12건 미만 품목이 {p1(lt12)}라서 월 1회 정책은 사실상 수요 발생 시마다 1개씩 주문하는 형태가 됨. "
             "이 점이 뒤의 절감률 해석에 영향을 줌.")

    # 08 ABC 결과 (차트 + 표)
    a = abc.loc["A"]
    s = d.new("ABC 분류", f"품목 {p1(a['item_share'])}({n0(a['items'])}개)가 구매가치 대리지표 W의 {p1(a['W_share'])}를 차지함")
    image(s, fig / "fig_pareto.png", ML, 1.85, span(7), 4.95)
    rows = [[g, n0(abc.loc[g, "items"]), p1(abc.loc[g, "item_share"]), p1(abc.loc[g, "W_share"]),
             n0(abc.loc[g, "P_median"])] for g in "ABC"]
    rows.append(["합계", n0(abc["items"].sum()), p1(abc["item_share"].sum()), p1(abc["W_share"].sum()), ""])
    table(s, col_x(7), 2.0, [0.65, 1.05, 1.05, 1.05, 1.1], ["등급", "품목수", "품목 비중", "W 비중", "단가 중앙값"],
          rows, ["l", "r", "r", "r", "r"], row_h=0.5, size=13,
          color_first={"A": "navy", "B": "blue", "C": "muted"})
    text(s, col_x(7), 4.85, span(5), 1.6, [
        "W = F × P. 거래 1건에 1개를 산다고 가정한 구매가치 대리지표이며 실제 연간 사용금액이 아님",
        f"경계: 누적 {a_cut * 100:.0f}% 이하 A, {b_cut * 100:.0f}% 이하 B, 나머지 C",
    ], size=12, color="muted")
    notes(s, f"W 기준 상위 {p1(a['item_share'])} 품목이 전체 W의 70%를 차지해 전형적인 파레토 구조를 보임. "
             f"C등급은 품목수로는 {p1(abc.loc['C', 'item_share'])}이지만 W 비중은 10%에 불과함. "
             "W는 수량 정보가 없어 만든 대리지표라는 점을 함께 언급함.")

    # 09 등급별 빈도·단가 (Big number + chart)
    pr = abc.loc["A", "P_median"] / abc.loc["C", "P_median"]
    fr = abc.loc["A", "F_median"] / abc.loc["C", "F_median"]
    driver = "단가" if pr > fr else "거래빈도"
    other = "거래빈도" if driver == "단가" else "단가"
    s = d.new("등급별 특성", f"A등급과 C등급을 가르는 요인은 {other}보다 {driver}임")
    bigs = [(f"{pr:.1f}배", f"단가 중앙값 A {n0(abc.loc['A', 'P_median'])} / C {n0(abc.loc['C', 'P_median'])}"),
            (f"{fr:.1f}배", f"연평균 거래건수 중앙값 A {f2(abc.loc['A', 'F_median'])} / C {f2(abc.loc['C', 'F_median'])}")]
    for i, (v, lab) in enumerate(bigs):
        y = 2.0 + i * 2.2
        text(s, ML, y, span(4), 1.0, v, size=54, bold=True, color="blue" if i == 0 else "ink", after=0)
        text(s, ML, y + 1.05, span(4), 0.6, lab, size=13, color="muted")
    image(s, fig / "fig_grade_scatter.png", col_x(4), 1.85, span(8), 4.95)
    notes(s, f"A등급 단가 중앙값은 C등급의 {pr:.1f}배인 반면 거래빈도 차이는 {fr:.1f}배임. "
             "즉 A등급은 자주 사는 부품이라기보다 비싼 부품 위주로 구성됨. "
             "이 특성 때문에 A등급은 보유비 부담이 크고 EOQ가 작게 나옴.")

    # 10 EOQ 시나리오 설계 (Matrix)
    s = d.new("EOQ 시나리오 설계", "구매수량 3수준과 비용환경 5수준을 곱해 15개 시나리오를 만듦", assume=assume)
    envs = e["envs"]
    codes = list(envs)
    hdr = ["", *[f"{c} {envs[c]['name']}" for c in codes]]
    mult = lambda m, sym: sym if m == 1 else f"{m:g}{sym}"  # noqa: E731
    sub = ["발주비 S, 보유비율 h", *[f"{mult(envs[c]['s_mult'], 'S0')}, {mult(envs[c]['h_mult'], 'h0')}" for c in codes]]
    rows = [{"cells": sub, "h": 0.45}]
    rows += [[f"q = {q}  (D = F × {q})", *[f"q{q}-{c}" for c in codes]] for q in e["q_list"]]
    widths = [2.4] + [(span(12) - 2.4) / 5] * 5
    table(s, ML, 1.95, widths, hdr, rows, ["l"] + ["c"] * 5, row_h=0.62, size=14, head_size=12)
    highlight(s, ML, 4.95, span(7), 1.5, [
        "기준정책: 월 1회 정기발주",
        "Q_m = max(1, D / 12),  TC_m = (D / Q_m)S + (Q_m / 2)H",
        "절감률 = (TC_m - TC*) / TC_m",
    ], size=13)
    text(s, col_x(7) + 0.2, 5.0, span(5) - 0.2, 1.4, [
        f"S0 = {S0}, PRICE_EXACT와 같은 통화단위",
        f"h0 = 연 {h0 * 100:.0f}%, 보유비 H = P × h",
        "모든 값은 가정이며 실제 비용이 아님",
    ], size=13, color="muted")
    notes(s, "구매수량 q는 1, 2, 5개, 비용환경은 저비용부터 동시 상승까지 다섯 가지로 둠. "
             "발주비와 보유비율은 기준값 대비 배율로만 바꿔서 가정의 영향만 분리해 봄. "
             "비교 기준은 매달 한 번 주문하는 정기발주 정책임.")

    # 11 결과 1 (Chart + Takeaway)
    e1 = eff[eff["q"] == 1].set_index("ratio")["mean"]
    cb = ck[ck["check"] == "q1 C/B Q*"].iloc[0]["theory"]
    db = ck[ck["check"] == "q1 D/B Q*"].iloc[0]["theory"]
    s = d.new("결과 1. 비용환경",
              f"발주비 1.5배는 EOQ를 {cb:.2f}배로 키우고 보유비 1.5배는 {db:.2f}배로 줄임", assume=assume)
    image(s, fig / "fig_env_ratio.png", ML, 1.85, span(8), 4.95)
    px = col_x(8)
    rect(s, px, 1.95, span(4), 4.75, "soft")
    text(s, px + 0.25, 2.15, span(4) - 0.5, 4.4, [
        [("해석", {"bold": True, "color": "navy"})],
        f"15개 시나리오, 전 품목에서 이론 비율 √1.5 = {cb:.4f}와 일치",
        f"Q* 1개 하한이 걸린 품목이 {p1(sc.loc['q1-B', 'clamped_share'])}라 품목 평균 변화는 {e1['C/B']:.2f}배, {e1['D/B']:.2f}배로 작음",
        "저빈도 품목은 비용 가정이 바뀌어도 1개씩 주문하는 결과가 유지됨",
    ], size=13)
    notes(s, "EOQ 공식대로 발주비가 오르면 한 번에 많이 사고, 보유비가 오르면 적게 사는 방향으로 움직임. "
             "변화 폭은 제곱근이라 1.5배 변화가 1.22배로 줄어듦. "
             "다만 연간 거래가 1건도 안 되는 품목이 많아 실제 평균 변화는 이보다 작음.")

    # 12 비율 동일 (Big number)
    tc_ab = sc.loc["q1-A", "TC_star_sum"] / sc.loc["q1-B", "TC_star_sum"]
    tc_eb = sc.loc["q1-E", "TC_star_sum"] / sc.loc["q1-B", "TC_star_sum"]
    qa = ck[ck["check"] == "q1 A/B Q*"].iloc[0]
    s = d.new("결과 1-2. 비율이 같은 시나리오",
              "발주비와 보유비를 같은 배율로 바꾸면 주문량은 같고 총비용 수준만 달라짐", assume=assume)
    bigs = [(f"{qa['max']:.3f}", "Q* 비율  A/B, E/B"), (f"{tc_ab:.3f}", "TC* 합계 비율  A/B"),
            (f"{tc_eb:.3f}", "TC* 합계 비율  E/B")]
    for i, (v, lab) in enumerate(bigs):
        y = 1.95 + i * 1.6
        text(s, ML, y, span(5), 0.9, v, size=48, bold=True, color="blue" if i == 0 else "ink", after=0)
        text(s, ML, y + 0.9, span(5), 0.35, lab, size=12, color="muted")
    text(s, col_x(5), 2.0, span(7), 2.6, [
        "Q* = √(2DS / Ph)는 S와 h의 비율에만 반응함",
        "A(0.5, 0.5)와 E(1.5, 1.5)는 비율이 B와 같아 주문량과 발주횟수가 동일함",
        "TC*와 TC_m은 같은 배율로 움직여 월 1회 대비 절감률도 세 시나리오가 같음 "
        f"(q=1에서 {p1(sc.loc['q1-B', 'saving_rate_total'])})",
    ], size=15, after=10)
    highlight(s, col_x(5), 4.85, span(7), 1.3,
              ["운영 판단에 필요한 것은 비용의 절대 수준보다 발주비 대비 보유비의 상대 크기임"], size=15)
    notes(s, "저비용과 동시 상승 시나리오는 기준과 주문량이 완전히 같게 나옴. "
             "EOQ가 발주비와 보유비의 비율로 결정되기 때문이며, 총비용만 0.5배, 1.5배로 바뀜. "
             "따라서 비용 추정이 어려울 때는 두 비용의 상대 크기부터 파악하는 것이 실무적으로 중요함.")

    # 13 결과 2 (Chart + Takeaway)
    q5 = ck[ck["check"] == "B q5/q1 Q*"].iloc[0]["theory"]
    q5_eff = eff[eff["ratio"] == "q5/q1"]["mean"].iloc[0]
    tc5 = sc.loc["q5-B", "TC_star_sum"] / sc.loc["q1-B", "TC_star_sum"]
    s = d.new("결과 2. 구매수량 가정", f"구매수량 가정이 5배가 되면 EOQ는 약 {q5:.1f}배 커짐", assume=assume)
    image(s, fig / "fig_q_effect.png", ML, 1.85, span(8), 4.95)
    px = col_x(8)
    rect(s, px, 1.95, span(4), 4.75, "soft")
    text(s, px + 0.25, 2.15, span(4) - 0.5, 4.4, [
        [("해석", {"bold": True, "color": "navy"})],
        f"D = F × q이므로 Q*는 √q배. q=5에서 이론값 {q5:.3f}배",
        f"하한 적용 후 품목 평균은 {q5_eff:.2f}배, TC* 합계는 {tc5:.2f}배",
        "실제 구매수량을 모르는 상태에서 q 가정 하나가 비용환경 변화보다 큰 차이를 만듦",
    ], size=13)
    notes(s, "건당 구매수량을 1개에서 5개로 바꾸면 연간 수요가 5배가 되고 EOQ는 루트 5배인 약 2.24배가 됨. "
             "하한이 걸린 품목 때문에 평균은 1.79배 수준임. "
             "구매수량 정보가 결과에 가장 크게 영향을 주는 미관측 변수라는 점을 강조함.")

    # 14 결과 3 (Matrix / heatmap)
    sr = sc["saving_rate_total"]
    s = d.new("결과 3. 월 1회 정책 대비",
              f"월 1회 발주 대비 절감률은 {p1(sr.min())}~{p1(sr.max())}이며 발주비 상승과 q=5에서 가장 큼",
              assume=assume)
    image(s, fig / "fig_heatmap_saving.png", ML, 1.85, span(9), 3.5)
    stats = [
        (p1(sc.loc["q1-B", "saving_rate_total"]), "기준 시나리오 q1-B 절감률 (품목 합계)"),
        (p1(sc.loc["q1-B", "zero_saving_share"]), "q1-B에서 절감률 0인 품목 비중"),
        (p1(sc.loc["q1-B", "over_year_share"]), "q1-B에서 EOQ 주문주기 1년 초과 품목"),
    ]
    sw = (span(12) - 2 * 0.4) / 3
    for i, (v, lab) in enumerate(stats):
        x = ML + i * (sw + 0.4)
        line(s, x, 5.55, x + sw, 5.55, "hair2", 0.75)
        text(s, x, 5.65, sw, 0.6, v, size=28, bold=True, color="ink", after=0)
        text(s, x, 6.3, sw, 0.4, lab, size=12, color="muted")
    text(s, col_x(9) + 0.1, 2.0, span(3) - 0.1, 3.2, [
        "절감률 = (ΣTC_m - ΣTC*) / ΣTC_m",
        "절감률 0 품목은 EOQ와 월 1회 정책 모두 1개씩 주문하는 경우임",
    ], size=12, color="muted")
    notes(s, "15개 시나리오 모두에서 EOQ가 월 1회 정기발주보다 관련비용이 낮게 나옴. "
             "발주비가 오르고 구매수량이 클수록 한 번에 묶어 사는 효과가 커져 절감률이 높아짐. "
             "다만 절반 가까운 품목은 두 정책이 같은 주문을 내 차이가 없음.")

    # 15 결과 4 (Chart + Takeaway)
    sa, sc_ = sens.loc["A"], sens.loc["C"]
    s = d.new("결과 4. 등급별 비교",
              f"절감률은 C등급 {p1(sc_['saving_total_q1B'])}, A등급 {p1(sa['saving_total_q1B'])}로 저가 품목일수록 EOQ 효과가 큼",
              assume=assume)
    image(s, fig / "fig_grade_range.png", ML, 1.85, span(8), 4.95)
    px = col_x(8)
    rect(s, px, 1.95, span(4), 4.75, "soft")
    text(s, px + 0.25, 2.15, span(4) - 0.5, 4.4, [
        [("해석", {"bold": True, "color": "navy"})],
        f"A등급: 고가라 Q* 중앙값 {sa['Q_median_q1B']:.0f}개, 하한 적용 {p1(sa['clamped_share_q1B'])}. 보유비 1.5배 시 TC* {sa['TC_D_over_B']:.2f}배",
        f"C등급: W < 2S/h = {w_thr:,.0f}이면 EOQ 주문주기가 1년을 넘음. C등급은 {p1(sc_['over_year_share_q1B'])}가 해당",
        "C등급 절감률은 장기 보관을 전제로 한 값이라 노후화 비용을 감안해 읽어야 함",
    ], size=13)
    notes(s, "A등급은 비싸서 보유비 비중이 크고, EOQ가 대부분 1개라 월 1회 정책과 차이가 작음. "
             "C등급은 싸고 드물게 팔려서 EOQ가 여러 해 분량을 한 번에 사라고 계산함. "
             f"W가 2S/h, 기준값으로 {w_thr:,.0f}보다 작으면 이렇게 됨. 이 절감률은 노후화를 반영하지 않은 값임.")

    # 16 관리방안 (Table)
    sb = sens.loc["B"]
    s = d.new("관리방안", "등급마다 점검 주기와 주문 방식을 다르게 가져가야 함", assume=assume)
    rows = []
    plans = {
        "A": "구매패턴 자주 점검. 수요 발생 단위 발주 유지, 보유비 가정 변화에 민감하므로 단가·보유비 우선 관리",
        "B": "주기적 검토. 거래가 잦은 품목부터 묶음 발주 여부를 검토",
        "C": "단순화 관리. 정량 묶음 발주로 발주 업무를 줄이되 1회 주문량에 보관 기간 상한을 둠",
    }
    for g, sv in (("A", sa), ("B", sb), ("C", sc_)):
        rows.append({"cells": [
            g, f"{p1(abc.loc[g, 'item_share'])} / {p1(abc.loc[g, 'W_share'])}",
            f"{sv['Q_median_q1B']:.2f}개", p1(sv["saving_total_q1B"]),
            f"{p1(sv['saving_total_min'])}~{p1(sv['saving_total_max'])}", plans[g]], "h": 0.95})
    table(s, ML, 1.95, [0.7, 1.7, 1.2, 1.2, 1.7, span(12) - 6.5],
          ["등급", "품목 / W 비중", "Q* 중앙값", "절감률", "15개 시나리오 범위", "관리방안"],
          rows, ["l", "r", "r", "r", "r", "l"], row_h=0.5, size=13,
          color_first={"A": "navy", "B": "blue", "C": "muted"})
    text(s, ML, 5.75, span(12), 0.8, [
        "Q* 중앙값, 절감률은 기준 시나리오 q=1, 환경 B. 절감률은 등급 내 품목 합계 기준",
    ], size=12, color="muted")
    notes(s, "A등급은 가치 비중이 크고 단가가 높아 개별 관리가 맞음. "
             "B등급은 주기적으로 점검하면서 거래가 잦은 품목에 묶음 발주를 검토함. "
             "C등급은 단순하게 묶어서 사되, 한 번에 너무 오래 쓸 양을 사지 않도록 상한을 두는 것을 제안함.")

    # 17 한계 (Two-column contrast)
    s = d.new("한계 및 해석 범위", "결과는 가정 기반 시나리오 비교이며 실제 최적 주문량이 아님")
    text(s, lx, 1.9, span(6) - 0.3, 0.4, "데이터 한계", size=16, bold=True, color="error")
    lim = cfg["texts"]["limits"]
    text(s, lx, 2.45, span(6) - 0.3, 4.0, ["- " + x for x in lim], size=14, after=10)
    line(s, col_x(6) - GUT / 2 - 0.15, 1.95, col_x(6) - GUT / 2 - 0.15, 6.4, "hair", 0.75)
    text(s, rx, 1.9, span(6), 0.4, "해석 원칙", size=16, bold=True, color="navy")
    rules = cfg["texts"]["principles"]
    text(s, rx, 2.45, span(6), 4.0, ["- " + x for x in rules], size=14, after=10)
    notes(s, "이 분석은 실제 기업의 최적 주문량이나 비용 절감액을 제시하지 않음. "
             "관측 가능한 거래빈도와 단가에 가정을 얹어, 가정이 바뀔 때 결과가 어떻게 움직이는지를 비교한 것임. "
             "특히 C등급의 높은 절감률은 노후화 비용을 넣으면 줄어들 수 있음.")

    # 18 결론 + 데모 (Cover 변형)
    s = d.new(dark=True)
    text(s, ML, 0.7, span(8), 0.3, "결론", size=12, bold=True, color="cyan")
    concl = [
        f"구매가치는 품목 {p1(a['item_share'])}에 70%가 몰리며, A등급은 빈도보다 단가로 결정됨",
        "EOQ는 발주비와 보유비의 비율에 반응하고, 구매수량 가정이 가장 큰 차이를 만듦",
        f"월 1회 대비 EOQ 효과는 C등급에서 크지만 장기 보관 전제이므로 보관 상한과 함께 적용해야 함",
    ]
    text(s, ML, 1.3, span(8), 4.2, concl, size=20, color="white", spacing=1.3, after=18)
    line(s, ML, 5.85, ML + 1.2, 5.85, "blue", 2)
    url = cfg["deck"]["demo_url"]
    text(s, ML, 6.05, span(8), 0.3, "시연 데모", size=12, bold=True, color="cyan")
    text(s, ML, 6.4, span(8), 0.4, url, size=14, color="white")
    qr_path = fig / "qr_demo.png"
    qr = qrcode.QRCode(border=2, box_size=12)
    qr.add_data(url)
    qr.make(fit=True)
    qr.make_image(fill_color="#051C2C", back_color="white").save(qr_path)
    s.shapes.add_picture(str(qr_path), Inches(col_x(9) + 0.2), Inches(3.9), Inches(2.6), Inches(2.6))
    notes(s, "정리하면 구매가치는 소수 고가 품목에 몰려 있고, EOQ 결과는 비용 절대값보다 비율과 구매수량 가정에 좌우됨. "
             "C등급은 묶음 발주 효과가 크지만 보관 기간 상한이 필요함. "
             "QR 코드로 들어가면 품목을 골라 가정을 바꿔가며 EOQ를 직접 계산해볼 수 있음.")

    assert d.n == d.total, f"슬라이드 수 {d.n} != {d.total}"
    return d.prs


def main():
    cfg = load_config()
    prs = build(cfg)
    path = cfg["paths"]["deck"]
    path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(path)
    print("saved", path)


if __name__ == "__main__":
    main()
