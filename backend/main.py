from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from database import DEMO_MODE
from auth import router
from routers import projects, tasks, snippets, learning

app = FastAPI(title="DevTrack", version="2.0")
app.include_router(router)


@app.exception_handler(RequestValidationError)
async def validation(request, exc):
    return JSONResponse({"detail": [{"loc": e["loc"], "msg": e["msg"]}
                                    for e in exc.errors()]}, status_code=422)


@app.middleware("http")
async def protect(request: Request, call_next):
    if request.method not in {"GET", "HEAD", "OPTIONS"}:
        if DEMO_MODE or request.headers.get("X-DevTrack") != "1":
            return JSONResponse({"detail": "Write denied"}, status_code=403)
    response = await call_next(request)
    response.headers["Cache-Control"] = "private, no-store"
    return response


@app.get("/health")
def health():
    return {"status": "ok", "demo": DEMO_MODE}


for module in (projects, tasks, snippets, learning):
    app.include_router(module.router)
