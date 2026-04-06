from __future__ import annotations

from pathlib import Path

try:
    from sqlalchemy import create_engine
    from sqlalchemy.orm import DeclarativeBase, sessionmaker

    SQLALCHEMY_AVAILABLE = True
except ModuleNotFoundError:  # pragma: no cover - local fallback to keep MVP runnable
    create_engine = None
    sessionmaker = None
    SQLALCHEMY_AVAILABLE = False


APP_DIR = Path(__file__).resolve().parent
BACKEND_DIR = APP_DIR.parent
DATA_DIR = BACKEND_DIR / "data"
DB_PATH = DATA_DIR / "labcopilot.db"

DATA_DIR.mkdir(parents=True, exist_ok=True)


if SQLALCHEMY_AVAILABLE:
    class Base(DeclarativeBase):
        pass


    engine = create_engine(
        f"sqlite:///{DB_PATH}",
        connect_args={"check_same_thread": False},
        future=True,
    )
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
else:
    class Base:  # pragma: no cover - placeholder to keep imports safe when SQLAlchemy is unavailable
        pass


    engine = None
    SessionLocal = None


def init_db() -> None:
    if not SQLALCHEMY_AVAILABLE:
        return
    from .models import Paper, PaperAnalysis, PaperChunk, PaperNote, PaperQuestion  # noqa: F401

    Base.metadata.create_all(bind=engine)
