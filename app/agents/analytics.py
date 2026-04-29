from __future__ import annotations

from app.agents.base import AgentContext, BaseAgent
from app.core.models import AgentResult


class AnalyticsAgent(BaseAgent):
    name = "analytics_agent"
    role = "数据分析与复盘"

    def execute(self, context: AgentContext) -> AgentResult:
        request = context.request
        metrics = request.success_metrics or ["线索数", "激活率", "转化率"]
        strategy = context.memory.get("strategy_agent", {})
        channels = context.memory.get("channel_agent", {}).get("channel_playbooks", [])

        dashboard_metrics = [
            {"metric": metric, "owner": "运营", "cadence": "每日"}
            for metric in metrics
        ]
        dashboard_metrics.extend(
            [
                {"metric": "渠道点击率", "owner": "投放", "cadence": "每日"},
                {"metric": "线索响应时效", "owner": "销售", "cadence": "实时"},
            ]
        )

        experiments = []
        for index, channel in enumerate(channels[:3], start=1):
            experiments.append(
                {
                    "name": f"A/B 测试 {index}",
                    "channel": channel["channel"],
                    "hypothesis": "权益前置的内容标题可提升点击率",
                    "success_metric": metrics[0],
                }
            )

        payload = {
            "north_star_metric": strategy.get("north_star", metrics[0]),
            "dashboard_metrics": dashboard_metrics,
            "experiments": experiments,
            "alert_rules": [
                "单日转化率低于近 3 日均值 20% 时自动告警",
                "高预算渠道的点击率连续两日下滑时自动暂停并复查素材",
                "高意向线索 2 小时未跟进时自动提醒负责人",
            ],
            "review_rhythm": [
                "每日 10:00 查看前一天渠道数据",
                "每周复盘一次渠道成本与线索质量",
                "活动结束后输出完整漏斗分析和素材复用建议",
            ],
        }
        summary = "完成监控看板、告警规则和实验设计。"
        return AgentResult(
            agent_name=self.name,
            role=self.role,
            summary=summary,
            payload=payload,
        )
