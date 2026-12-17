from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

import app.domain  # noqa: F401
from app.api.v1 import router as v1_router
from app.core.config import settings
from app.core.database import close_db, init_db
from app.core.lib.translate import reset_lang, resolve_lang, set_lang
from app.core.security import TokenPayload, get_current_token


def _async_db_url(url: str) -> str:
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql+asyncpg://", 1)
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+asyncpg://", 1)
    return url


@asynccontextmanager
async def lifespan(_: FastAPI):
    await init_db(_async_db_url(settings.DATABASE_URL))
    try:
        yield
    finally:
        await close_db()


app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)


@app.middleware("http")
async def language_middleware(request: Request, call_next):
    lang_header = request.headers.get("X-Language") or request.headers.get(
        "Accept-Language"
    )
    token = set_lang(resolve_lang(lang_header))
    try:
        return await call_next(request)
    finally:
        reset_lang(token)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_origin_regex=settings.ALLOWED_ORIGIN_REGEX or None,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=[
        "Authorization",
        "Content-Type",
        "X-Language",
        "X-Request-ID",
        "tenant-code",
        "user-id",
    ],
)

app.include_router(v1_router)


@app.get("/health")
def health_check() -> dict[str, str]:
    """Basic service health check endpoint."""
    return {"status": "ok"}


@app.get("/")
def read_root() -> dict[str, str]:
    """Root endpoint."""
    return {"message": "Hello from KhmerOneDigital Attendance Service!"}


@app.get("/api/v1/me")
def get_me(token: TokenPayload = Depends(get_current_token)) -> TokenPayload:
    """Verify JWT issued by auth-service and return decoded claims."""
    return token
