---
name: Spare Parts ABC-EOQ Deck
basedOn: "McKinsey Analysis DESIGN.md (getdesign.md, VoltAgent/awesome-design-md) 를 발표자료·데모용으로 재구성"
source: "https://getdesign.md/design-md/mckinsey"
license: "getdesign.md License — https://getdesign.md/license"
description: 컨설팅 리포트형 에디토리얼 스타일. 흰 바탕, 딥네이비와 일렉트릭 블루 두 색만 의미 있게 쓰고, 모서리 0, 얇은 헤어라인, 결론형 제목으로 읽히는 슬라이드.
---

# DESIGN.md

PPT(python-pptx)와 데모(React) 공통 규칙. 원본 분석 파일은 `DESIGN_reference_mckinsey.md`.

## 1. 색

| 토큰 | HEX | 용도 |
|---|---|---|
| navy | #051C2C | 표지·섹션 배경, 제목 텍스트 |
| blue | #2251FF | 강조 1색. 핵심 수치, 차트에서 "주목할 시리즈" 하나 |
| cyan | #00A9F4 | 보조 강조. 차트 두 번째 시리즈에만 |
| blue-tint | #D9E8FC | 하이라이트 박스 배경 |
| ink | #000000 | 큰 수치 |
| text | #333333 | 본문 |
| muted | #666666 | 캡션, 출처, 축 레이블 |
| hairline | #E6E6E6 | 구분선, 표 행선 |
| hairline-strong | #D0D0D0 | 표 헤더 하단선 |
| canvas | #FFFFFF | 기본 배경 |
| canvas-soft | #F7F7F7 | 대비 패널 배경 |
| error | #D51F31 | 한계·경고에만 |

ABC 등급 색 (모든 차트·표·데모에서 고정):
- A = #051C2C (navy), B = #2251FF (blue), C = #A6B1BB (회청)

규칙:
- 한 슬라이드에 강조색(blue)은 한 가지 의미로만 쓴다
- 비강조 데이터는 회색(#A6B1BB, #D0D0D0)으로 눌러서 강조 대상을 세운다
- 그라데이션, 그림자 쓰지 않는다

## 2. 타이포 (맑은 고딕 고정)

| 역할 | 크기(pt) | 굵기 | 색 |
|---|---|---|---|
| 표지 제목 | 40 | Light 대신 Regular | #FFFFFF |
| 슬라이드 제목(결론 문장) | 24 | Bold | navy |
| 섹션 라벨(제목 위 작은 글씨) | 11 | Bold, 자간 넓게 | blue |
| 본문 | 14~16 | Regular | text |
| 큰 수치(KPI) | 44~60 | Bold | ink 또는 blue |
| 캡션·출처 | 10 | Regular | muted |
| 표 본문 | 12 | Regular | text |

- 맑은 고딕은 Light가 없으므로 위계는 크기와 색으로 만든다
- 제목은 최대 2줄, 40자 내외. 마침표 없이
- 본문 줄간격 1.3, 단락 간격 6pt

## 3. 그리드

- 16:9, 13.333 × 7.5 in
- 좌우 여백 0.6 in, 상단 0.5 in, 하단 0.45 in
- 12컬럼, 거터 0.2 in
- 고정 요소:
  - 좌상단 섹션 라벨 (y=0.5in)
  - 제목 (y=0.75in)
  - 제목 아래 0.5pt hairline 전폭 (y=1.55in)
  - 하단 좌: 출처 캡션 / 하단 우: 페이지 번호 "07 / 18"
- 콘텐츠 영역 y=1.8in ~ 6.8in

## 4. 레이아웃 6종 (돌려가며 사용)

1. **Cover / Section**: navy 전면 배경, 좌측 하단 정렬 제목, 얇은 blue 라인 1개
2. **Big Number**: 좌측 5컬럼에 큰 수치 2~3개 세로 배치, 우측 7컬럼 설명 또는 차트
3. **Chart + Takeaway**: 좌 8컬럼 차트, 우 4컬럼 canvas-soft 패널에 해석 2~3줄
4. **Two-column Contrast**: 좌우 대비 (관측 가능 vs 불가능, 월 1회 vs EOQ). 가운데 hairline
5. **Matrix / Table**: 3×5 시나리오 매트릭스, 히트맵. 셀 경계는 hairline, 헤더 하단선 hairline-strong
6. **Flow**: 분석 절차 5단계 가로 배열. 원형 번호 대신 "01 02 03" 숫자 텍스트 + 상단 2pt blue 바

## 5. 컴포넌트

- 모서리 반경 0 (전부 직각)
- 박스 테두리 쓰지 않거나 0.5pt hairline만
- 하이라이트 박스: blue-tint 배경 + 좌측 4pt blue 세로 바
- 표: 세로선 없음, 가로 hairline만, 숫자 우측정렬, 헤더 11pt Bold muted
- 아이콘 쓰지 않는다. 필요하면 숫자 또는 짧은 텍스트 라벨

## 6. 차트 (matplotlib)

- 폰트 Malgun Gothic, 축 레이블 10pt muted, 데이터 레이블 11pt
- 상단·우측 spine 제거, 좌·하 spine #D0D0D0
- 그리드는 y축만, #E6E6E6, 0.5pt
- 범례는 가능하면 쓰지 않고 선 끝에 직접 레이블
- 강조 시리즈 1개만 blue, 나머지 회색
- 파레토: 막대 회색, 누적선 navy, 70%·90% 기준선 blue 점선 + 텍스트
- 롱테일·단가 분포는 log scale 명시
- 히트맵: 단색 순차 팔레트 (#F1F3FD → #2251FF → #051C2C), 셀 안에 값 표기
- 300dpi PNG, 투명 배경 아님(흰색)

## 7. 데모 (웹)

- 같은 색·폰트 토큰을 CSS 변수로 (`--navy`, `--blue` ...). 웹 폰트는 Pretendard 또는 시스템 Malgun Gothic
- 상단 navy 바 1개, 좌측 탭 없이 상단 텍스트 탭
- 카드 radius 0, 그림자 없음, hairline 구분
- 입력 컨트롤: 직각 세그먼트 버튼 (A~E, q=1/2/5), 선택 시 blue 배경 흰 글자
- KPI는 큰 숫자 + 작은 레이블, 단위는 muted

## 8. Do / Don't

Do
- 제목에 결론을 쓴다
- 한 슬라이드 = 한 메시지
- 여백을 남긴다 (콘텐츠 영역의 30% 이상 비움)
- 가정값이 들어간 슬라이드에는 하단에 "가정: S0=50, h0=20%" 캡션

Don't
- 보라색, 그라데이션, 그림자, 둥근 카드
- 이모지, 장식 아이콘, 클립아트
- 불릿 6개 이상
- 같은 레이아웃 3장 연속
