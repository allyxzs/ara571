.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara571 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara571 demo

grafico:
	./bin/ara571 grafico assets/grafico.svg

serve:
	./bin/ara571 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara571 demo > /dev/null
	./bin/ara571 analisar exemplo/embarques.json --hoje 2026-12-15 > /dev/null
	./bin/ara571 grafico /tmp/grafico-571.svg
	diff assets/grafico.svg /tmp/grafico-571.svg

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
