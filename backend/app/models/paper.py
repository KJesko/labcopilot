from __future__ import annotations

import enum
from datetime import datetime
from typing import Optional

from sqlalchemy import JSON, DateTime, Enum, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db import Base


class ParseStatus(str, enum.Enum):
    pending = "pending"
    parsed = "parsed"
    failed = "failed"


class AnalysisStatus(str, enum.Enum):
    not_started = "not_started"
    ready = "ready"
    failed = "failed"


class NoteStatus(str, enum.Enum):
    empty = "empty"
    in_progress = "in_progress"
    completed = "completed"


class UserStatus(str, enum.Enum):
    unread = "unread"
    reading = "reading"
    important = "important"
    to_reproduce = "to_reproduce"
    archived = "archived"


class GeneratorType(str, enum.Enum):
    fallback = "fallback"
    llm = "llm"
    manual = "manual"


class NoteType(str, enum.Enum):
    my_summary = "my_summary"
    important_points = "important_points"
    reproduction_notes = "reproduction_notes"
    questions = "questions"
    related_to_my_project = "related_to_my_project"
    meeting_points = "meeting_points"


class Paper(Base):
    __tablename__ = "papers"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    authors: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    venue: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    abstract: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    file_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    file_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    content_type: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    source_type: Mapped[str] = mapped_column(String(32), default="uploaded", nullable=False)
    raw_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    parse_status: Mapped[ParseStatus] = mapped_column(
        Enum(ParseStatus), default=ParseStatus.pending, nullable=False
    )
    analysis_status: Mapped[AnalysisStatus] = mapped_column(
        Enum(AnalysisStatus), default=AnalysisStatus.not_started, nullable=False
    )
    note_status: Mapped[NoteStatus] = mapped_column(
        Enum(NoteStatus), default=NoteStatus.empty, nullable=False
    )
    user_status: Mapped[UserStatus] = mapped_column(
        Enum(UserStatus), default=UserStatus.unread, nullable=False
    )
    tags_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    chunks: Mapped[list["PaperChunk"]] = relationship(
        back_populates="paper", cascade="all, delete-orphan", order_by="PaperChunk.chunk_index"
    )
    analyses: Mapped[list["PaperAnalysis"]] = relationship(
        back_populates="paper", cascade="all, delete-orphan", order_by="PaperAnalysis.version.desc()"
    )
    notes: Mapped[list["PaperNote"]] = relationship(
        back_populates="paper", cascade="all, delete-orphan", order_by="PaperNote.updated_at.desc()"
    )
    questions: Mapped[list["PaperQuestion"]] = relationship(
        back_populates="paper", cascade="all, delete-orphan", order_by="PaperQuestion.created_at.desc()"
    )


class PaperChunk(Base):
    __tablename__ = "paper_chunks"
    __table_args__ = (UniqueConstraint("paper_id", "chunk_index", name="uq_paper_chunk_index"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    paper_id: Mapped[str] = mapped_column(ForeignKey("papers.id", ondelete="CASCADE"), nullable=False)
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    section_title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    page_start: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    page_end: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    char_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    paper: Mapped["Paper"] = relationship(back_populates="chunks")


class PaperAnalysis(Base):
    __tablename__ = "paper_analyses"
    __table_args__ = (UniqueConstraint("paper_id", "version", name="uq_paper_analysis_version"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    paper_id: Mapped[str] = mapped_column(ForeignKey("papers.id", ondelete="CASCADE"), nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    generator_type: Mapped[GeneratorType] = mapped_column(
        Enum(GeneratorType), default=GeneratorType.fallback, nullable=False
    )
    model_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    core_problem: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    method_highlights_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    experiment_setup: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reproduction_challenges_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    next_steps_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    key_terms_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    relevance_to_project: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    confidence_note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    source_chunk_ids_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    paper: Mapped["Paper"] = relationship(back_populates="analyses")


class PaperNote(Base):
    __tablename__ = "paper_notes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    paper_id: Mapped[str] = mapped_column(ForeignKey("papers.id", ondelete="CASCADE"), nullable=False)
    note_type: Mapped[NoteType] = mapped_column(Enum(NoteType), nullable=False)
    title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    content: Mapped[str] = mapped_column(Text, default="", nullable=False)
    source_chunk_ids_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    created_by: Mapped[str] = mapped_column(String(64), default="user", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    paper: Mapped["Paper"] = relationship(back_populates="notes")


class PaperQuestion(Base):
    __tablename__ = "paper_questions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    paper_id: Mapped[str] = mapped_column(ForeignKey("papers.id", ondelete="CASCADE"), nullable=False)
    question: Mapped[str] = mapped_column(Text, nullable=False)
    answer: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    source_chunk_ids_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    generator_type: Mapped[GeneratorType] = mapped_column(
        Enum(GeneratorType), default=GeneratorType.fallback, nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    paper: Mapped["Paper"] = relationship(back_populates="questions")
