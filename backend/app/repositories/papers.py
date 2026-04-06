from __future__ import annotations

from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..models import Paper, PaperAnalysis, PaperNote, PaperQuestion
from ..schemas.paper import PaperWorkspaceRead


def list_papers(session: Session) -> list[Paper]:
    statement = select(Paper).order_by(Paper.updated_at.desc())
    return list(session.scalars(statement))


def get_paper(session: Session, paper_id: str) -> Optional[Paper]:
    statement = (
        select(Paper)
        .where(Paper.id == paper_id)
        .options(
            selectinload(Paper.chunks),
            selectinload(Paper.analyses),
            selectinload(Paper.notes),
            selectinload(Paper.questions),
        )
    )
    return session.scalar(statement)


def get_latest_analysis(session: Session, paper_id: str) -> Optional[PaperAnalysis]:
    statement = (
        select(PaperAnalysis)
        .where(PaperAnalysis.paper_id == paper_id)
        .order_by(PaperAnalysis.version.desc(), PaperAnalysis.created_at.desc())
    )
    return session.scalar(statement)


def list_paper_notes(session: Session, paper_id: str) -> list[PaperNote]:
    statement = (
        select(PaperNote)
        .where(PaperNote.paper_id == paper_id)
        .order_by(PaperNote.updated_at.desc())
    )
    return list(session.scalars(statement))


def build_paper_workspace(session: Session, paper_id: str) -> Optional[PaperWorkspaceRead]:
    paper = get_paper(session, paper_id)
    if paper is None:
        return None

    return PaperWorkspaceRead(
        paper=paper,
        latest_analysis=paper.analyses[0] if paper.analyses else None,
        analyses=paper.analyses,
        notes=paper.notes,
        chunk_previews=paper.chunks[:10],
        recent_questions=paper.questions[:10],
    )
