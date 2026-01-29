from fastapi import FastAPI
from auth_service.api.auth import router as auth_router

app = FastAPI(title="Auth Service")

@app.on_event("startup")
async def on_startup():
    from auth_service.core.database import init_db
    await init_db()

app.include_router(auth_router, prefix="/auth")

@app.get('/')
def health():
    return {"status": "ok"}