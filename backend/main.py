import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.schema import CreateSchema
from sqlalchemy.orm import Session
from database import Base, engine, DEMO_MODE
from seed import seed
from routers import projects, tasks, snippets, learning


@asynccontextmanager
async def lifespan(app):
    with engine.begin() as conn:
        if DEMO_MODE and engine.dialect.name == "postgresql":
            conn.execute(CreateSchema("devtrack_demo", if_not_exists=True))
        Base.metadata.create_all(conn)
        if DEMO_MODE:
            with Session(conn) as db, db.begin():
                seed(db)
    yield


app = FastAPI(title="DevTrack", lifespan=lifespan)


@app.middleware("http")
async def protect_demo(request, call_next):
    if DEMO_MODE and request.method not in {"GET", "HEAD", "OPTIONS"}:
        return JSONResponse({"detail": "This demo is read-only."}, status_code=403)
    return await call_next(request)


@app.get("/health")
def health():
    return {"status": "ok", "demo": DEMO_MODE}


origins = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip().rstrip("/") for o in origins.split(",") if o.strip()],
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type"],
)

for module in (projects, tasks, snippets, learning):
    app.include_router(module.router)
