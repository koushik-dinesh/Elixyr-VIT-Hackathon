from contextlib import asynccontextmanager
import logging
import sys

from fastapi import FastAPI, Request, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import get_settings
from .database.db import init_db
from .api.routes import router
from .api.websocket import websocket_handler

# Structured logging: timestamp + level + logger name + message
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)

# Silence noisy third-party loggers in production
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    logger.info(
        "ELIXYR backend starting — debug=%s replay_mode=%s model=%s",
        settings.debug, settings.replay_mode, settings.gemini_model,
    )
    # Security reminder — never log the actual key values
    logger.info(
        "API keys — coc=%s gemini=%s",
        "SET" if settings.coc_api_key else "NOT SET",
        "SET" if settings.gemini_api_key else "NOT SET",
    )
    await init_db()
    yield
    logger.info("ELIXYR backend shutting down")


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title="ELIXYR Backend",
        description=(
            "Autonomous multi-agent AI gaming companion for Clash of Clans. "
            "Team CODE RED — Clash of Commits, VIT Chennai. PS-AI-03."
        ),
        version="0.3.0",
        lifespan=lifespan,
        debug=settings.debug,
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Request logging middleware
    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        logger.debug("→ %s %s", request.method, request.url.path)
        response = await call_next(request)
        logger.debug("← %s %s %d", request.method, request.url.path, response.status_code)
        return response

    app.include_router(router, prefix="/api")

    @app.websocket("/ws/{session_id}")
    async def ws_endpoint(websocket: WebSocket, session_id: str):
        await websocket_handler(websocket, session_id)

    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        logger.error("Unhandled exception on %s: %s", request.url.path, exc, exc_info=True)
        return JSONResponse(
            status_code=500,
            content={
                "detail": "Internal server error",
                "type": type(exc).__name__,
                # Never include exc message in production responses — may contain sensitive data
            },
        )

    return app


app = create_app()
