.PHONY: pdf draft check clean progress
.DEFAULT_GOAL := pdf

pdf: check
	python3 scripts/review.py --strict
	$(MAKE) draft
	cp build/hsf_hd.pdf hsf_hd.pdf

draft: check
	mkdir -p build/chp build/appendices
	latexmk -bibtex- -xelatex -halt-on-error -interaction=nonstopmode -file-line-error -outdir=build hsf_hd.tex

progress:
	python3 scripts/review.py --write

check:
	python3 scripts/review.py

clean:
	rm -rf build
