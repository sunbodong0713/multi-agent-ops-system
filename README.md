# 多 Agent 协同运营自动化系统

这是一个从零可运行的示例项目，演示如何把多个运营 Agent 串成一条自动化工作流。系统围绕同一个活动目标，把策略规划、内容生产、渠道编排、合规审查和数据分析拆成独立角色，并通过共享上下文完成协作。

## 功能概览

- `Strategy Agent`：拆解活动目标、预算、阶段节奏和内容支柱
- `Content Agent`：生成内容日历、活动口号和多渠道示例文案
- `Channel Agent`：输出渠道剧本、自动化触达规则和 CRM 动作
- `Compliance Agent`：检查文案风险、修订话术、沉淀审核规则
- `Analytics Agent`：建立核心指标、告警规则和 A/B 测试方案
- `FastAPI` 接口：支持模板读取、工作流执行、历史结果查看
- `Web UI`：可直接在浏览器中填写活动信息并查看结构化输出

## 项目结构

```text
app/
  agents/         # 多个 Agent 的角色实现
  core/           # 数据模型与编排器
  services/       # 存储与模板数据
  main.py         # FastAPI 入口
web/
  index.html      # 前端页面
  styles.css      # 样式
  app.js          # 前端交互逻辑
data/
  workflow_runs.json
```

## 运行方式

建议使用 Python 3.10 及以上版本。

1. 安装依赖

```bash
pip install -r requirements.txt
```

2. 启动服务

```bash
uvicorn app.main:app --reload
```

3. 打开浏览器访问

```text
http://127.0.0.1:8000
```

## API 示例

### 1. 获取模板

```http
GET /api/templates
```

### 2. 执行工作流

```http
POST /api/workflows/run
Content-Type: application/json

{
  "campaign_name": "暑期体验课增长计划",
  "objective": "提升高意向线索量",
  "product": "AI 编程训练营",
  "audience": "18-30 岁希望转行或提升技能的人群",
  "budget": 50000,
  "duration_days": 21,
  "channels": ["微信公众号", "小红书", "企业微信", "短信"],
  "tone": "可信、清晰、有行动感",
  "constraints": ["不得承诺包就业", "不得夸大收益"],
  "success_metrics": ["线索数", "试听课预约率", "线索转化率"]
}
```

### 3. 查看历史工作流

```http
GET /api/workflows
GET /api/workflows/{workflow_id}
```

## 协作机制说明

每个 Agent 都会读取上游 Agent 输出，并把自己的结果写回共享内存：

- 策略 Agent 决定渠道优先级、预算分配和内容主线
- 内容 Agent 按策略产出内容日历和示例文案
- 渠道 Agent 按内容计划设置自动化触达和 CRM 链路
- 合规 Agent 审核并修订文案，给后续执行添加风控边界
- 数据 Agent 结合策略和渠道结果搭建监控指标与实验计划

这套结构适合继续扩展成：

- 对接真实 LLM 或企业内部模型
- 接入 CRM、企微、邮件、短信平台
- 增加审批流、定时任务、消息通知
- 引入异步队列和数据库，支持大规模执行

## 下一步建议

如果你想把它升级成生产版，优先建议补这几块：

- 增加用户认证与权限体系
- 把 JSON 文件存储替换为 MySQL / PostgreSQL
- 把 Agent 执行改为异步任务队列
- 接入真实投放、消息和线索系统
- 为每个 Agent 增加 Prompt 模板和模型调用适配层
