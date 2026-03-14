install:
	pip install -e ./shipfast-cli
	pip install -e ./shipfast-api

run-api:
	uvicorn app.main:app --app-dir shipfast-api --reload --port 8000

test:
	pytest -q
