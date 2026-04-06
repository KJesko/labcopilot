from __future__ import annotations

from typing import Any, Optional

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .db import init_db
from .paper_workspace_service import (
    create_paper_note_json,
    get_paper_record_json,
    get_paper_workspace_json,
    list_papers_json,
    update_paper_note_json,
)
from .services import (
    analyze_literature,
    ask_knowledge_base,
    create_document,
    create_experiment_plan,
    create_report,
    dashboard_summary,
    list_documents,
)
from .store import store


app = FastAPI(
    title="LabCopilot MVP API",
    description="面向高校课题组科研场景的全栈 MVP 后端，支持文献解读、实验规划、汇报生成与知识库问答。",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event() -> None:
    init_db()


class LiteratureRequest(BaseModel):
    document_id: Optional[str] = None
    title: Optional[str] = None
    text: Optional[str] = None


class ExperimentPlanRequest(BaseModel):
    goal: str = Field(..., min_length=4)
    document_id: Optional[str] = None


class ReportRequest(BaseModel):
    progress: str = Field(..., min_length=4)
    report_type: str = Field(default="组会提纲")
    document_id: Optional[str] = None


class KnowledgeRequest(BaseModel):
    question: str = Field(..., min_length=2)


class PaperNoteCreateRequest(BaseModel):
    note_type: str = Field(..., min_length=2)
    title: Optional[str] = None
    content: str = ""
    source_chunk_ids_json: list[str] = Field(default_factory=list)
    created_by: str = "user"


class PaperNoteUpdateRequest(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    source_chunk_ids_json: Optional[list[str]] = None


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "service": "LabCopilot Backend",
        "generation_mode": "fallback-first",
        "message": "即使没有外部模型 API Key，系统也可以依靠内置逻辑完成演示和日常使用。",
    }


@app.get("/api/dashboard")
def get_dashboard() -> dict[str, Any]:
    return dashboard_summary()


@app.get("/api/documents")
def get_documents() -> dict[str, Any]:
    return {"documents": list_documents()}


@app.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...)) -> dict[str, Any]:
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="上传文件为空。")
    document = create_document(file.filename or "未命名文档", file.content_type or "", content)
    return {"message": "文件上传成功，已纳入知识库。", "document": document}


@app.post("/api/papers/upload")
async def upload_paper(file: UploadFile = File(...)) -> dict[str, Any]:
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="上传文件为空。")
    document = create_document(file.filename or "未命名论文", file.content_type or "", content)
    paper = get_paper_record_json(document["id"]) or document
    return {"message": "论文上传成功。", "paper": paper}


@app.get("/api/papers")
def get_papers() -> dict[str, Any]:
    return {"papers": list_papers_json()}


@app.get("/api/papers/{paper_id}/workspace")
def get_paper_workspace(paper_id: str) -> dict[str, Any]:
    workspace = get_paper_workspace_json(paper_id)
    if workspace is None:
        raise HTTPException(status_code=404, detail="未找到对应论文。")
    return workspace


@app.post("/api/papers/{paper_id}/notes")
def create_paper_note(paper_id: str, request: PaperNoteCreateRequest) -> dict[str, Any]:
    try:
        note = create_paper_note_json(
            paper_id=paper_id,
            note_type=request.note_type,
            title=request.title,
            content=request.content,
            source_chunk_ids_json=request.source_chunk_ids_json,
            created_by=request.created_by,
        )
    except ValueError as error:
        detail = str(error)
        status_code = 400 if detail == "unsupported note_type" else 404
        raise HTTPException(status_code=status_code, detail=detail) from error
    return {"note": note}


@app.patch("/api/papers/{paper_id}/notes/{note_id}")
def update_paper_note(
    paper_id: str, note_id: str, request: PaperNoteUpdateRequest
) -> dict[str, Any]:
    try:
        note = update_paper_note_json(
            paper_id=paper_id,
            note_id=note_id,
            title=request.title,
            content=request.content,
            source_chunk_ids_json=request.source_chunk_ids_json,
        )
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    return {"note": note}


@app.post("/api/literature/analyze")
def literature_analyze(request: LiteratureRequest) -> dict[str, Any]:
    if not request.document_id and not (request.title or request.text):
        raise HTTPException(status_code=400, detail="请提供文档 ID，或输入标题/文本。")
    try:
        result = analyze_literature(request.document_id, request.title, request.text)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    return {"analysis": result}


@app.post("/api/experiment/plan")
def experiment_plan(request: ExperimentPlanRequest) -> dict[str, Any]:
    return {"plan": create_experiment_plan(request.goal, request.document_id)}


@app.post("/api/report/generate")
def report_generate(request: ReportRequest) -> dict[str, Any]:
    return {"report": create_report(request.progress, request.report_type, request.document_id)}


@app.post("/api/knowledge/ask")
def knowledge_ask(request: KnowledgeRequest) -> dict[str, Any]:
    return {"result": ask_knowledge_base(request.question)}


@app.post("/api/demo/reset")
def demo_reset() -> dict[str, Any]:
    payload = store.reset()
    return {
        "message": "演示数据已重置为初始种子状态。",
        "document_count": len(payload["documents"]),
    }
