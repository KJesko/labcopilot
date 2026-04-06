from __future__ import annotations

import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

from .seed_data import SEED_DOCUMENTS


APP_DIR = Path(__file__).resolve().parent
BACKEND_DIR = APP_DIR.parent
DATA_DIR = BACKEND_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
STORE_PATH = DATA_DIR / "store.json"
STORE_BACKUP_PATH = DATA_DIR / "store.backup.json"
DEFAULT_COLLECTION_KEYS = (
    "documents",
    "analyses",
    "plans",
    "reports",
    "qa_logs",
    "paper_chunks",
    "paper_notes",
    "paper_questions",
)


class JsonStore:
    def __init__(self) -> None:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        if not STORE_PATH.exists():
            self.reset()

    def _seed_payload(self) -> dict[str, Any]:
        documents = []
        for item in SEED_DOCUMENTS:
            text = item["text"].strip()
            documents.append(
                {
                    "id": f"seed-{uuid4().hex[:8]}",
                    "title": item["title"],
                    "filename": item["filename"],
                    "source_type": item["source_type"],
                    "content_type": item["content_type"],
                    "text": text,
                    "excerpt": text[:280],
                    "created_at": "seed",
                }
            )

        return {
            "documents": documents,
            "analyses": [],
            "plans": [],
            "reports": [],
            "qa_logs": [],
            "paper_chunks": [],
            "paper_notes": [],
            "paper_questions": [],
        }

    def _load_json_file(self, path: Path) -> dict[str, Any]:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def _archive_corrupt_store(self) -> Path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archived_path = DATA_DIR / f"store.corrupt.{timestamp}.json"
        shutil.copy2(STORE_PATH, archived_path)
        return archived_path

    def _normalize_payload(self, payload: dict[str, Any]) -> tuple[dict[str, Any], bool]:
        changed = False
        for key in DEFAULT_COLLECTION_KEYS:
            if key not in payload:
                payload[key] = []
                changed = True
        return payload, changed

    def load(self) -> dict[str, Any]:
        try:
            payload = self._load_json_file(STORE_PATH)
        except json.JSONDecodeError:
            archived_path = self._archive_corrupt_store()
            if STORE_BACKUP_PATH.exists():
                payload = self._load_json_file(STORE_BACKUP_PATH)
                self.save(payload)
            else:
                payload = self._seed_payload()
                self.save(payload)
            payload["_store_warning"] = (
                f"Detected a corrupt store file and recovered from backup/reset. "
                f"Corrupt snapshot archived at {archived_path}."
            )
        payload, changed = self._normalize_payload(payload)
        if changed:
            self.save(payload)
        return payload

    def save(self, payload: dict[str, Any]) -> None:
        payload_to_write = {key: value for key, value in payload.items() if key != "_store_warning"}
        temp_path = DATA_DIR / "store.json.tmp"
        with temp_path.open("w", encoding="utf-8") as file:
            json.dump(payload_to_write, file, ensure_ascii=False, indent=2)

        if STORE_PATH.exists():
            shutil.copy2(STORE_PATH, STORE_BACKUP_PATH)

        temp_path.replace(STORE_PATH)

        if not STORE_BACKUP_PATH.exists():
            shutil.copy2(STORE_PATH, STORE_BACKUP_PATH)

    def reset(self) -> dict[str, Any]:
        for item in UPLOAD_DIR.iterdir():
            if item.is_file():
                item.unlink()
        payload = self._seed_payload()
        self.save(payload)
        return payload


store = JsonStore()
