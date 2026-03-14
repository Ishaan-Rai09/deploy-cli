$env:SHIPFAST_API_URL = "http://localhost:8000"
python -m uvicorn app.main:app --app-dir shipfast-api --reload --port 8000
