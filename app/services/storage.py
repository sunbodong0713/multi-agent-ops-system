from __future__ import annotations

import json
from pathlib import Path
from threading import RLock
from typing import Optional

from app.core.models import WorkflowRun


class WorkflowStorage:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.lock = RLock()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.write_text("[]", encoding="utf-8")

    def list_runs(self) -> list[WorkflowRun]:
        data = self._read_all()
        runs = [WorkflowRun.model_validate(item) for item in data]
        return sorted(runs, key=lambda item: item.updated_at, reverse=True)

    def get_run(self, workflow_id: str) -> Optional[WorkflowRun]:
        for run in self.list_runs():
            if run.workflow_id == workflow_id:
                return run
        return None

    def save_run(self, run: WorkflowRun) -> None:
        with self.lock:
            data = self._read_all()
            serialized = run.model_dump(mode="json")
            replaced = False
            for index, item in enumerate(data):
                if item.get("workflow_id") == run.workflow_id:
                    data[index] = serialized
                    replaced = True
                    break
            if not replaced:
                data.append(serialized)
            self.path.write_text(
                json.dumps(data, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )

    def _read_all(self) -> list[dict]:
        with self.lock:
            raw = self.path.read_text(encoding="utf-8").strip() or "[]"
            return json.loads(raw)
