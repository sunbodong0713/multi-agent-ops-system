from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from app.core.models import AgentResult, WorkflowRequest


@dataclass
class AgentContext:
    workflow_id: str
    request: WorkflowRequest
    memory: dict[str, Any] = field(default_factory=dict)
    collaboration_trace: list[str] = field(default_factory=list)


class BaseAgent:
    name = "base"
    role = "base-role"

    def execute(self, context: AgentContext) -> AgentResult:
        raise NotImplementedError
