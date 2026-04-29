from __future__ import annotations

from datetime import datetime
from uuid import uuid4

from app.agents.analytics import AnalyticsAgent
from app.agents.base import AgentContext
from app.agents.channel import ChannelAgent
from app.agents.compliance import ComplianceAgent
from app.agents.content import ContentAgent
from app.agents.strategy import StrategyAgent
from app.core.models import WorkflowRequest, WorkflowRun, WorkflowStatus, WorkflowStepLog
from app.services.storage import WorkflowStorage


class OperationsOrchestrator:
    def __init__(self, storage: WorkflowStorage) -> None:
        self.storage = storage
        self.agents = [
            StrategyAgent(),
            ContentAgent(),
            ChannelAgent(),
            ComplianceAgent(),
            AnalyticsAgent(),
        ]

    def run(self, request: WorkflowRequest) -> WorkflowRun:
        workflow_id = uuid4().hex
        now = datetime.utcnow()
        context = AgentContext(workflow_id=workflow_id, request=request)
        steps: list[WorkflowStepLog] = []
        outputs: dict[str, dict] = {}

        run = WorkflowRun(
            workflow_id=workflow_id,
            status=WorkflowStatus.RUNNING,
            created_at=now,
            updated_at=now,
            request=request,
            steps=[],
            outputs={},
            final_recommendations=[],
            collaboration_trace=[],
        )
        self.storage.save_run(run)

        try:
            for agent in self.agents:
                started_at = datetime.utcnow()
                result = agent.execute(context)
                ended_at = datetime.utcnow()

                context.memory[agent.name] = result.payload
                context.collaboration_trace.append(
                    f"{agent.name}: {result.summary}"
                )
                steps.append(
                    WorkflowStepLog(
                        agent_name=agent.name,
                        role=agent.role,
                        status=WorkflowStatus.COMPLETED,
                        started_at=started_at,
                        ended_at=ended_at,
                        summary=result.summary,
                        output=result.payload,
                    )
                )
                outputs[agent.name] = result.payload

            final_recommendations = self._build_recommendations(context)
            completed_run = WorkflowRun(
                workflow_id=workflow_id,
                status=WorkflowStatus.COMPLETED,
                created_at=now,
                updated_at=datetime.utcnow(),
                request=request,
                steps=steps,
                outputs=outputs,
                final_recommendations=final_recommendations,
                collaboration_trace=context.collaboration_trace,
            )
            self.storage.save_run(completed_run)
            return completed_run
        except Exception as exc:
            failed_run = WorkflowRun(
                workflow_id=workflow_id,
                status=WorkflowStatus.FAILED,
                created_at=now,
                updated_at=datetime.utcnow(),
                request=request,
                steps=steps,
                outputs=outputs,
                final_recommendations=[],
                collaboration_trace=context.collaboration_trace,
                error_message=str(exc),
            )
            self.storage.save_run(failed_run)
            return failed_run

    def _build_recommendations(self, context: AgentContext) -> list[str]:
        strategy = context.memory.get("strategy_agent", {})
        compliance = context.memory.get("compliance_agent", {})
        analytics = context.memory.get("analytics_agent", {})

        recommendations = [
            (
                f"以 {strategy.get('primary_channel', '主渠道')} 为第一优先级，"
                "确保预算、内容与转化承接链路同步上线。"
            ),
            "把合规修订版文案作为默认话术，避免渠道侧二次改写导致风险扩散。",
            (
                f"围绕 {analytics.get('north_star_metric', '核心指标')} 建立日报机制，"
                "让投放、内容、销售共用一套目标看板。"
            ),
        ]
        if compliance.get("high_risks"):
            recommendations.append("高风险素材发布前加入人工审批，低风险素材才走自动化发布。")
        return recommendations
