from __future__ import annotations

from app.agents.base import AgentContext, BaseAgent
from app.core.models import AgentResult


class ChannelAgent(BaseAgent):
    name = "channel_agent"
    role = "渠道运营与自动化编排"

    def execute(self, context: AgentContext) -> AgentResult:
        request = context.request
        strategy = context.memory.get("strategy_agent", {})
        content = context.memory.get("content_agent", {})
        budget_split = strategy.get("budget_split", {})
        calendar = content.get("content_calendar", [])

        playbooks = []
        for channel in request.channels or ["默认渠道"]:
            playbooks.append(
                {
                    "channel": channel,
                    "budget": budget_split.get(channel, 0),
                    "trigger": f"当 {channel} 用户点击活动入口或阅读内容超过阈值时进入自动化链路",
                    "automation": [
                        "首次触达后 24 小时未转化则补发权益提醒",
                        "打上来源渠道标签并同步到 CRM",
                        "连续两次互动后转给销售或客服跟进",
                    ],
                    "segment": f"按 {request.audience} 标签、高意向/低意向、是否留资进行分层",
                }
            )

        automation_schedule = [
            {
                "stage": "触达",
                "action": "分渠道上线内容并写入 tracking 参数",
                "depends_on": "content_agent.content_calendar",
            },
            {
                "stage": "培育",
                "action": "根据阅读、点击、留资行为触发私域或短信补达",
                "depends_on": "strategy_agent.primary_channel",
            },
            {
                "stage": "转化",
                "action": "自动把高意向线索同步给销售池并生成跟进任务",
                "depends_on": "CRM/销售流程",
            },
        ]

        payload = {
            "channel_playbooks": playbooks,
            "automation_schedule": automation_schedule,
            "execution_focus": (
                f"优先保证 {strategy.get('primary_channel', '主渠道')} 的内容节奏与自动化培育连续性。"
            ),
            "calendar_alignment": calendar[:3],
            "handoff_note": "合规 Agent 需优先审核标题、权益描述与私聊话术。",
        }
        summary = f"完成 {len(playbooks)} 个渠道的自动化运营剧本设计。"
        return AgentResult(
            agent_name=self.name,
            role=self.role,
            summary=summary,
            payload=payload,
        )
