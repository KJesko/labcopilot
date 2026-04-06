# Paper Workspace Backend Design

This module introduces a persistent backend design for literature interpretation.

## Tables

- `papers`: the primary paper workspace record
- `paper_chunks`: text chunks for citation, retrieval, and source anchoring
- `paper_analyses`: versioned AI analysis results
- `paper_notes`: user-authored notes and edited summaries
- `paper_questions`: paper-specific follow-up QA history

## Intended API surface

- `POST /api/papers/upload`
- `GET /api/papers`
- `GET /api/papers/{paper_id}`
- `GET /api/papers/{paper_id}/workspace`
- `POST /api/papers/{paper_id}/analyze`
- `GET /api/papers/{paper_id}/analyses`
- `GET /api/papers/{paper_id}/notes`
- `POST /api/papers/{paper_id}/notes`
- `PATCH /api/papers/{paper_id}/notes/{note_id}`
- `PATCH /api/papers/{paper_id}/meta`
- `POST /api/papers/{paper_id}/ask`

## Current scope

This commit adds the SQLite/SQLAlchemy data foundation and schema definitions without forcing a full migration away from the existing JSON-backed MVP runtime. The next step is to migrate the literature module endpoints onto these models incrementally.
