from __future__ import annotations

from app.core.models import CampaignTemplate, WorkflowRequest


def load_templates() -> list[CampaignTemplate]:
    return [
        CampaignTemplate(
            template_id="education-growth",
            name="教育产品拉新",
            description="围绕课程体验和限时权益做拉新增长。",
            request=WorkflowRequest(
                campaign_name="暑期体验课增长计划",
                objective="提升高意向线索量",
                product="AI 编程训练营",
                audience="18-30 岁希望转行或提升技能的人群",
                budget=50000,
                duration_days=21,
                channels=["微信公众号", "小红书", "企业微信", "短信"],
                tone="可信、清晰、有行动感",
                constraints=["不得承诺包就业", "不得夸大收益"],
                success_metrics=["线索数", "试听课预约率", "线索转化率"],
            ),
        ),
        CampaignTemplate(
            template_id="saas-reactivation",
            name="SaaS 老客激活",
            description="通过多渠道触达沉默用户，提升功能使用率和续费意向。",
            request=WorkflowRequest(
                campaign_name="沉默客户激活月",
                objective="提升活跃率与续费意向",
                product="协同办公 SaaS 平台",
                audience="过去 60 天活跃度下降的企业管理员",
                budget=30000,
                duration_days=14,
                channels=["邮件", "企业微信", "短信"],
                tone="专业、克制、价值导向",
                constraints=["不得诱导承诺最低价", "需突出数据安全"],
                success_metrics=["激活率", "功能使用深度", "续费意向率"],
            ),
        ),
        CampaignTemplate(
            template_id="retail-conversion",
            name="零售门店转化",
            description="聚焦门店到店和私域复购的运营自动化。",
            request=WorkflowRequest(
                campaign_name="门店会员转化冲刺",
                objective="提升到店核销和复购",
                product="连锁零售会员计划",
                audience="近 90 天浏览过商品但未到店购买的会员",
                budget=80000,
                duration_days=30,
                channels=["抖音", "企业微信", "短信", "门店导购"],
                tone="亲和、明确、有权益感",
                constraints=["权益规则必须清晰", "不可使用绝对化促销表述"],
                success_metrics=["到店率", "核销率", "复购率"],
            ),
        ),
    ]
