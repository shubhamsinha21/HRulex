from pathlib import Path
from fastapi import FastAPI
from app.api.routes import router
from app.api.auth import router as auth_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.services.audit import init_db
from fastapi.middleware.cors import CORSMiddleware

configure_logging()
settings = get_settings()
init_db()

app = FastAPI(title=settings.app_name, version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
app.include_router(auth_router)