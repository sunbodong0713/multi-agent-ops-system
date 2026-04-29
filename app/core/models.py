from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class WorkflowStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class WorkflowRequest(BaseModel):
    campaign_name: str = Field(..., description="运营活动名称")
    objective: str = Field(..., description="运营目标")
    product: str = Field(..., description="推广产品或服务")
    audience: str = Field(..., description="目标人群")
    budget: float = Field(..., ge=0, description="预算")
    duration_days: int = Field(..., ge=1, le=365, description="活动持续天数")
    channels: list[str] = Field(
        default_factory=lambda: ["微信公众号", "企业微信", "短信"],
        description="投放渠道",
    )
    tone: str = Field(default="专业、可信、增长导向", description="传播语气")
    constraints: list[str] = Field(default_factory=list, description="业务约束")
    success_metrics: list[str] = Field(
        default_factory=lambda: ["线索数", "激活率", "转化率"],
        description="成功指标",
    )


class AgentResult(BaseModel):
    agent_name: str
    role: str
    summary: str
    payload: dict[str, Any] = Field(default_factory=dict)


class WorkflowStepLog(BaseModel):
    agent_name: str
    role: str
    status: WorkflowStatus
    started_at: datetime
    ended_at: datetime
    summary: str = ""
    output: dict[str, Any] = Field(default_factory=dict)


class WorkflowRun(BaseModel):
    workflow_id: str
    status: WorkflowStatus
    created_at: datetime
    updated_at: datetime
    request: WorkflowRequest
    steps: list[WorkflowStepLog] = Field(default_factory=list)
    outputs: dict[str, dict[str, Any]] = Field(default_factory=dict)
    final_recommendations: list[str] = Field(default_factory=list)
    collaboration_trace: list[str] = Field(default_factory=list)
    error_message: Optional[str] = None


class CampaignTemplate(BaseModel):
    template_id: str
    name: str
    description: str
    request: WorkflowRequest
