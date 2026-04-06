from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from ..models.paper import AnalysisStatus, GeneratorType, NoteStatus, NoteType, ParseStatus, UserStatus


class PaperBase(BaseModel):
    title: str
    authors: Optional[str] = None
    venue: Optional[str] = None
    year: Optional[int] = None
    abstract: Optional[str] = None
    file_name: Optional[str] = None
    file_path: Optional[str] = None
    content_type: Optional[str] = None
    source_type: str = "uploaded"
    parse_status: ParseStatus = ParseStatus.pending
    analysis_status: AnalysisStatus = AnalysisStatus.not_started
    note_status: NoteStatus = NoteStatus.empty
    user_status: UserStatus = UserStatus.unread
    tags_json: list[str] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class PaperRead(PaperBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    raw_text: Optional[str] = None


class PaperListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    authors: Optional[str] = None
    venue: Optional[str] = None
    year: Optional[int] = None
    file_name: Optional[str] = None
    source_type: str
    parse_status: ParseStatus
    analysis_status: AnalysisStatus
    note_status: NoteStatus
    user_status: UserStatus
    tags_json: list[str] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class PaperChunkRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    paper_id: str
    chunk_index: int
    section_title: Optional[str] = None
    page_start: Optional[int] = None
    page_end: Optional[int] = None
    text: str
    char_count: int
    created_at: datetime


class PaperAnalysisRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    paper_id: str
    version: int
    generator_type: GeneratorType
    model_name: Optional[str] = None
    summary: Optional[str] = None
    core_problem: Optional[str] = None
    method_highlights_json: list[str] = Field(default_factory=list)
    experiment_setup: Optional[str] = None
    reproduction_challenges_json: list[str] = Field(default_factory=list)
    next_steps_json: list[str] = Field(default_factory=list)
    key_terms_json: list[str] = Field(default_factory=list)
    relevance_to_project: Optional[str] = None
    confidence_note: Optional[str] = None
    source_chunk_ids_json: list[str] = Field(default_factory=list)
    created_at: datetime


class PaperNoteRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    paper_id: str
    note_type: NoteType
    title: Optional[str] = None
    content: str
    source_chunk_ids_json: list[str] = Field(default_factory=list)
    created_by: str
    created_at: datetime
    updated_at: datetime


class PaperQuestionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    paper_id: str
    question: str
    answer: Optional[str] = None
    source_chunk_ids_json: list[str] = Field(default_factory=list)
    generator_type: GeneratorType
    created_at: datetime


class PaperWorkspaceRead(BaseModel):
    paper: PaperRead
    latest_analysis: Optional[PaperAnalysisRead] = None
    analyses: list[PaperAnalysisRead] = Field(default_factory=list)
    notes: list[PaperNoteRead] = Field(default_factory=list)
    chunk_previews: list[PaperChunkRead] = Field(default_factory=list)
    recent_questions: list[PaperQuestionRead] = Field(default_factory=list)


class AnalyzePaperRequest(BaseModel):
    force_regenerate: bool = False
    focus: Optional[str] = None
    note_context: Optional[str] = None


class PaperNoteCreate(BaseModel):
    note_type: NoteType
    title: Optional[str] = None
    content: str = ""
    source_chunk_ids_json: list[str] = Field(default_factory=list)
    created_by: str = "user"


class PaperNoteUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    source_chunk_ids_json: Optional[list[str]] = None


class PaperMetaUpdateRequest(BaseModel):
    title: Optional[str] = None
    authors: Optional[str] = None
    venue: Optional[str] = None
    year: Optional[int] = None
    abstract: Optional[str] = None
    user_status: Optional[UserStatus] = None
    tags_json: Optional[list[str]] = None


class AskPaperRequest(BaseModel):
    question: str = Field(..., min_length=2)
