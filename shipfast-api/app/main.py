from __future__ import annotations

from fastapi import FastAPI

from app.api.routes_auth import router as auth_router
from app.api.routes_deployments import router as deployment_router
from app.api.routes_logs import router as logs_router
from app.api.routes_status import router as status_router
from app.db.session import init_db
from app.middleware.request_id import RequestIDMiddleware

app = FastAPI(title="ShipFast API", version="0.1.0")
app.add_middleware(RequestIDMiddleware)


@app.on_event("startup")
def _startup() -> None:
	init_db()

app.include_router(status_router)
app.include_router(auth_router)
app.include_router(deployment_router)
app.include_router(logs_router)
