PY ?= python

.PHONY: all analysis deck demo test

all: analysis deck demo

analysis:
	$(PY) analysis/01_load_clean.py
	$(PY) analysis/02_item_agg.py
	$(PY) analysis/03_abc.py
	$(PY) analysis/04_eoq_scenarios.py
	$(PY) analysis/05_figures.py
	$(PY) analysis/06_export_demo.py

deck: analysis
	$(PY) deck/build_deck.py

demo: analysis
	cd demo && npm run build

test:
	cd demo && npx vitest run
