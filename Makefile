.PHONY: install demo test api

install:
	python -m pip install -e ".[dev]"

demo:
	prospect-pipeline --input data/sample_prospects.csv --output-dir examples/output

test:
	pytest -q

api:
	uvicorn prospecting.api:app --host 127.0.0.1 --port 8000 --reload
