from __future__ import annotations

from typing import Any, Optional
from uuid import uuid4

from .services import current_time, safe_excerpt, split_sentences
from .store import store

ALLOWED_NOTE_TYPES = {
    "my_summary",
    "important_points",
    "reproduction_notes",
    "questions",
    "related_to_my_project",
    "meeting_points",
}


def _find_document(payload: dict[str, Any], paper_id: str) -> Optional[dict[str, Any]]:
    return next((item for item in payload["documents"] if item["id"] == paper_id), None)


def _analysis_records(payload: dict[str, Any], paper_id: str) -> list[dict[str, Any]]:
    items = [item for item in payload["analyses"] if item.get("document_id") == paper_id]
    return sorted(items, key=lambda item: item.get("created_at", ""), reverse=True)


def _note_records(payload: dict[str, Any], paper_id: str) -> list[dict[str, Any]]:
    items = [item for item in payload["paper_notes"] if item.get("paper_id") == paper_id]
    return sorted(items, key=lambda item: item.get("updated_at", ""), reverse=True)


def _question_records(payload: dict[str, Any], paper_id: str) -> list[dict[str, Any]]:
    items = [item for item in payload["paper_questions"] if item.get("paper_id") == paper_id]
    return sorted(items, key=lambda item: item.get("created_at", ""), reverse=True)


def _derive_parse_status(document: dict[str, Any]) -> str:
    return "parsed" if document.get("text") else "failed"


def _derive_analysis_status(analyses: list[dict[str, Any]]) -> str:
    return "ready" if analyses else "not_started"


def _derive_note_status(notes: list[dict[str, Any]]) -> str:
    if not notes:
        return "empty"
    if any((note.get("content") or "").strip() for note in notes):
        return "completed"
    return "in_progress"


def _build_paper_record(
    document: dict[str, Any],
    analyses: list[dict[str, Any]],
    notes: list[dict[str, Any]],
) -> dict[str, Any]:
    return {
        "id": document["id"],
        "title": document.get("title") or "未命名论文",
        "authors": document.get("authors"),
        "venue": document.get("venue"),
        "year": document.get("year"),
        "abstract": document.get("abstract") or safe_excerpt(document.get("text", ""), 500),
        "file_name": document.get("filename"),
        "file_path": document.get("stored_path"),
        "content_type": document.get("content_type"),
        "source_type": document.get("source_type", "uploaded"),
        "parse_status": _derive_parse_status(document),
        "analysis_status": _derive_analysis_status(analyses),
        "note_status": _derive_note_status(notes),
        "user_status": document.get("user_status", "unread"),
        "tags_json": document.get("tags_json", []),
        "created_at": document.get("created_at"),
        "updated_at": document.get("updated_at", document.get("created_at")),
        "analysis_count": len(analyses),
        "note_count": len(notes),
    }


def _generate_chunks_for_document(document: dict[str, Any]) -> list[dict[str, Any]]:
    text = (document.get("text") or "").strip()
    if not text:
        return []

    sentences = split_sentences(text)
    if not sentences:
        sentences = [text]

    chunks: list[dict[str, Any]] = []
    buffer = ""
    chunk_index = 0
    chunk_size = 900

    def push_chunk(content: str) -> None:
        nonlocal chunk_index
        cleaned = content.strip()
        if not cleaned:
            return
        chunks.append(
            {
                "id": uuid4().hex,
                "paper_id": document["id"],
                "chunk_index": chunk_index,
                "section_title": None,
                "page_start": None,
                "page_end": None,
                "text": cleaned,
                "char_count": len(cleaned),
                "created_at": current_time(),
            }
        )
        chunk_index += 1

    for sentence in sentences:
        if len(sentence) > chunk_size:
            if buffer:
                push_chunk(buffer)
                buffer = ""
            for start in range(0, len(sentence), chunk_size):
                push_chunk(sentence[start : start + chunk_size])
            continue

        if not buffer:
            buffer = sentence
            continue

        if len(buffer) + len(sentence) + 1 <= chunk_size:
            buffer = f"{buffer} {sentence}"
        else:
            push_chunk(buffer)
            buffer = sentence

    if buffer:
        push_chunk(buffer)

    return chunks


def _ensure_chunks(payload: dict[str, Any], paper_id: str) -> tuple[list[dict[str, Any]], bool]:
    existing = [item for item in payload["paper_chunks"] if item.get("paper_id") == paper_id]
    if existing:
        return sorted(existing, key=lambda item: item.get("chunk_index", 0)), False

    document = _find_document(payload, paper_id)
    if document is None:
        return [], False

    chunks = _generate_chunks_for_document(document)
    if chunks:
        payload["paper_chunks"].extend(chunks)
        return chunks, True
    return [], False


def list_papers_json() -> list[dict[str, Any]]:
    payload = store.load()
    papers = []
    for document in payload["documents"]:
        analyses = _analysis_records(payload, document["id"])
        notes = _note_records(payload, document["id"])
        papers.append(_build_paper_record(document, analyses, notes))
    return sorted(
        papers,
        key=lambda item: item.get("updated_at") or item.get("created_at") or "",
        reverse=True,
    )


def get_paper_record_json(paper_id: str) -> Optional[dict[str, Any]]:
    payload = store.load()
    document = _find_document(payload, paper_id)
    if document is None:
        return None

    analyses = _analysis_records(payload, paper_id)
    notes = _note_records(payload, paper_id)
    return _build_paper_record(document, analyses, notes)


def get_paper_workspace_json(paper_id: str) -> Optional[dict[str, Any]]:
    payload = store.load()
    document = _find_document(payload, paper_id)
    if document is None:
        return None

    analyses = _analysis_records(payload, paper_id)
    notes = _note_records(payload, paper_id)
    questions = _question_records(payload, paper_id)
    chunks, changed = _ensure_chunks(payload, paper_id)
    if changed:
        store.save(payload)

    return {
        "paper": _build_paper_record(document, analyses, notes)
        | {"raw_text": document.get("text")},
        "latest_analysis": analyses[0] if analyses else None,
        "analyses": analyses,
        "notes": notes,
        "chunk_previews": chunks[:10],
        "recent_questions": questions[:10],
        "history_counts": {
            "analyses": len(analyses),
            "notes": len(notes),
            "questions": len(questions),
            "chunks": len(chunks),
        },
    }


def create_paper_note_json(
    paper_id: str,
    note_type: str,
    title: Optional[str],
    content: str,
    source_chunk_ids_json: Optional[list[str]] = None,
    created_by: str = "user",
) -> dict[str, Any]:
    payload = store.load()
    document = _find_document(payload, paper_id)
    if document is None:
        raise ValueError("未找到对应论文。")
    if note_type not in ALLOWED_NOTE_TYPES:
        raise ValueError("unsupported note_type")

    timestamp = current_time()
    note = {
        "id": uuid4().hex,
        "paper_id": paper_id,
        "note_type": note_type,
        "title": title,
        "content": content,
        "source_chunk_ids_json": source_chunk_ids_json or [],
        "created_by": created_by,
        "created_at": timestamp,
        "updated_at": timestamp,
    }
    payload["paper_notes"].insert(0, note)
    document["updated_at"] = timestamp
    store.save(payload)
    return note


def update_paper_note_json(
    paper_id: str,
    note_id: str,
    title: Optional[str] = None,
    content: Optional[str] = None,
    source_chunk_ids_json: Optional[list[str]] = None,
) -> dict[str, Any]:
    payload = store.load()
    note = next(
        (
            item
            for item in payload["paper_notes"]
            if item.get("id") == note_id and item.get("paper_id") == paper_id
        ),
        None,
    )
    if note is None:
        raise ValueError("未找到对应笔记。")

    if title is not None:
        note["title"] = title
    if content is not None:
        note["content"] = content
    if source_chunk_ids_json is not None:
        note["source_chunk_ids_json"] = source_chunk_ids_json

    timestamp = current_time()
    note["updated_at"] = timestamp

    document = _find_document(payload, paper_id)
    if document is not None:
        document["updated_at"] = timestamp

    store.save(payload)
    return note
