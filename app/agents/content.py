from __future__ import annotations

from itertools import cycle

from app.agents.base import AgentContext, BaseAgent
from app.core.models import AgentResult


class ContentAgent(BaseAgent):
    name = "content_agent"
    role = "内容策划与生产"

    def execute(self, context: AgentContext) -> AgentResult:
        request = context.request
        strategy = context.memory.get("strategy_agent", {})
        pillars = strategy.get("content_pillars", [f"{request.product} 产品亮点"])

        asset_cycle = cycle(["图文", "短视频脚本", "海报文案", "私域触达话术"])
        channel_cycle = cycle(request.channels or ["默认渠道"])
        calendar_length = min(request.duration_days, 7)

        calendar = []
        for day in range(1, calendar_length + 1):
            pillar = pillars[(day - 1) % len(pillars)]
            channel = next(channel_cycle)
            asset_type = next(asset_cycle)
            calendar.append(
                {
                    "day": day,
                    "channel": channel,
                    "topic": pillar,
                    "asset_type": asset_type,
                    "cta": f"引导 {request.audience} 完成注册、咨询或留资",
                }
            )

        slogan = f"{request.campaign_name} | 让 {request.audience} 更快感知 {request.product} 的价值"
        sample_copy = {
            "headline": f"围绕 {request.objective}，用更短路径把 {request.product} 交付给目标用户",
            "wechat_post": (
                f"这次我们围绕 {request.audience} 的真实场景，拆解 {request.product} 如何提升效率，"
                "并提供限时权益与转化入口。"
            ),
            "private_message": (
                f"你好，这里整理了一份适合 {request.audience} 的 {request.product} 方案，"
                "如果你方便，我可以直接发你活动权益和落地案例。"
            ),
        }
        production_checklist = [
            "完成活动主视觉与口径统一",
            "为每个渠道准备单独 CTA 与落地页",
            "将内容主题映射到 CRM 标签与人群包",
        ]
        payload = {
            "campaign_slogan": slogan,
            "content_calendar": calendar,
            "sample_copy": sample_copy,
            "production_checklist": production_checklist,
            "handoff_note": "渠道 Agent 请按内容日历设置自动触达与补发机制。",
        }
        summary = f"输出 {len(calendar)} 天内容日历，并生成多渠道示例文案。"
        return AgentResult(
            agent_name=self.name,
            role=self.role,
            summary=summary,
            payload=payload,
        )
