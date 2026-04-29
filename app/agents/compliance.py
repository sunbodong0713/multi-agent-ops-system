from __future__ import annotations

from app.agents.base import AgentContext, BaseAgent
from app.core.models import AgentResult


class ComplianceAgent(BaseAgent):
    name = "compliance_agent"
    role = "合规审查与风控"

    def execute(self, context: AgentContext) -> AgentResult:
        request = context.request
        content = context.memory.get("content_agent", {})
        blocked_terms = ["保本", "稳赚", "最强", "第一", "100%"]
        if request.constraints:
            blocked_terms.extend(request.constraints)

        sample_copy = content.get("sample_copy", {})
        revised_copy = {}
        for key, text in sample_copy.items():
            revised_text = text
            for term in blocked_terms:
                revised_text = revised_text.replace(term, "审慎表述")
            revised_copy[key] = revised_text

        high_risks = [
            "权益口径未统一时，容易导致渠道信息不一致",
            "私域话术过于强推时，可能触发用户投诉",
            "落地页与广告文案承诺不一致时，会拉低转化和信任度",
        ]
        if request.constraints:
            high_risks.append("业务约束较多，发布前需增加人工抽检节点")

        payload = {
            "blocked_terms": blocked_terms,
            "high_risks": high_risks,
            "review_checklist": [
                "活动标题是否存在绝对化承诺",
                "权益描述是否与实际交付一致",
                "是否向目标人群清晰说明数据采集与使用范围",
            ],
            "revised_copy": revised_copy,
            "approval_rule": "高风险物料进入人工复审，低风险物料可自动发布。",
        }
        summary = "完成文案合规审查，并输出修订版示例话术。"
        return AgentResult(
            agent_name=self.name,
            role=self.role,
            summary=summary,
            payload=payload,
        )
