from __future__ import annotations

from math import floor

from app.agents.base import AgentContext, BaseAgent
from app.core.models import AgentResult


class StrategyAgent(BaseAgent):
    name = "strategy_agent"
    role = "活动策略规划"

    def execute(self, context: AgentContext) -> AgentResult:
        request = context.request
        metrics = request.success_metrics or ["线索数", "激活率", "转化率"]
        daily_budget = round(request.budget / request.duration_days, 2)
        milestones = self._build_milestones(request.duration_days)

        content_pillars = [
            f"{request.product} 核心价值说明",
            f"{request.audience} 的场景化案例",
            "权益刺激与限时机制",
        ]
        if request.constraints:
            content_pillars.append("合规表达与风险边界说明")

        channel_weights = self._build_channel_weights(request.channels)
        primary_channel = max(channel_weights, key=channel_weights.get)

        payload = {
            "campaign_positioning": (
                f"围绕 {request.product} 面向 {request.audience} 发起 {request.campaign_name}，"
                f"以 {request.objective} 为核心，采用 {request.tone} 的传播方式。"
            ),
            "north_star": metrics[0],
            "primary_channel": primary_channel,
            "daily_budget": daily_budget,
            "budget_split": {
                channel: round(request.budget * ratio, 2)
                for channel, ratio in channel_weights.items()
            },
            "content_pillars": content_pillars,
            "milestones": milestones,
            "collaboration_note": (
                "内容 Agent 应重点围绕内容支柱出稿，渠道 Agent 根据预算分配设计自动化节奏，"
                "数据 Agent 以北极星指标和渠道预算为核心建立看板。"
            ),
        }
        summary = f"完成活动策略与预算拆解，主推渠道为 {primary_channel}。"
        return AgentResult(
            agent_name=self.name,
            role=self.role,
            summary=summary,
            payload=payload,
        )

    def _build_channel_weights(self, channels: list[str]) -> dict[str, float]:
        if not channels:
            return {"默认渠道": 1.0}

        total = sum(range(1, len(channels) + 1))
        reversed_scores = list(range(len(channels), 0, -1))
        return {
            channel: score / total
            for channel, score in zip(channels, reversed_scores)
        }

    def _build_milestones(self, total_days: int) -> list[dict[str, str]]:
        if total_days == 1:
            phase_lengths = [1, 0, 0]
        elif total_days == 2:
            phase_lengths = [1, 1, 0]
        else:
            warmup_days = max(1, floor(total_days * 0.2))
            growth_days = max(1, floor(total_days * 0.5))
            retention_days = total_days - warmup_days - growth_days
            if retention_days < 1:
                retention_days = 1
                growth_days = max(1, total_days - warmup_days - retention_days)
            phase_lengths = [warmup_days, growth_days, retention_days]

        phase_defs = [
            ("预热", "建立认知与首轮触达"),
            ("增长", "拉升转化并扩大人群覆盖"),
            ("沉淀", "复盘留资、沉淀标签与二次触达"),
        ]

        current_day = 1
        milestones: list[dict[str, str]] = []
        for (phase, goal), length in zip(phase_defs, phase_lengths):
            if length <= 0:
                continue
            start_day = current_day
            end_day = current_day + length - 1
            milestones.append(
                {
                    "phase": phase,
                    "days": f"{start_day}-{end_day}",
                    "goal": goal,
                }
            )
            current_day = end_day + 1
        return milestones
