const form = document.getElementById("workflowForm");
const templateButton = document.getElementById("templateButton");
const statusBadge = document.getElementById("statusBadge");
const emptyState = document.getElementById("emptyState");
const resultContainer = document.getElementById("resultContainer");
const recommendationList = document.getElementById("recommendationList");
const traceList = document.getElementById("traceList");
const resultJson = document.getElementById("resultJson");

let templates = [];
let templateCursor = 0;

async function loadTemplates() {
  const response = await fetch("/api/templates");
  templates = await response.json();
  if (templates.length > 0) {
    applyTemplate(templates[0].request);
  }
}

function splitByComma(value) {
  return value
    .split(",")
    .map((item) => item.trim())
    .filter(Boolean);
}

function applyTemplate(template) {
  form.campaign_name.value = template.campaign_name || "";
  form.objective.value = template.objective || "";
  form.product.value = template.product || "";
  form.audience.value = template.audience || "";
  form.budget.value = template.budget || 0;
  form.duration_days.value = template.duration_days || 7;
  form.channels.value = (template.channels || []).join(",");
  form.tone.value = template.tone || "";
  form.constraints.value = (template.constraints || []).join(",");
  form.success_metrics.value = (template.success_metrics || []).join(",");
}

function setStatus(text) {
  statusBadge.textContent = text;
}

function renderList(element, items) {
  element.innerHTML = "";
  items.forEach((item) => {
    const li = document.createElement("li");
    li.textContent = item;
    element.appendChild(li);
  });
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  setStatus("运行中");
  emptyState.classList.add("hidden");
  resultContainer.classList.remove("hidden");
  recommendationList.innerHTML = "";
  traceList.innerHTML = "";
  resultJson.textContent = "系统正在编排 Agent，请稍候...";

  const payload = {
    campaign_name: form.campaign_name.value.trim(),
    objective: form.objective.value.trim(),
    product: form.product.value.trim(),
    audience: form.audience.value.trim(),
    budget: Number(form.budget.value),
    duration_days: Number(form.duration_days.value),
    channels: splitByComma(form.channels.value),
    tone: form.tone.value.trim() || "专业、可信、增长导向",
    constraints: splitByComma(form.constraints.value),
    success_metrics: splitByComma(form.success_metrics.value || "线索数,激活率,转化率"),
  };

  try {
    const response = await fetch("/api/workflows/run", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      throw new Error(`请求失败: ${response.status}`);
    }

    const result = await response.json();
    setStatus(result.status === "completed" ? "已完成" : result.status);
    renderList(recommendationList, result.final_recommendations || []);
    renderList(traceList, result.collaboration_trace || []);
    resultJson.textContent = JSON.stringify(result, null, 2);
  } catch (error) {
    setStatus("执行失败");
    resultJson.textContent = `运行失败: ${error.message}`;
  }
});

templateButton.addEventListener("click", () => {
  if (templates.length === 0) {
    return;
  }
  templateCursor = (templateCursor + 1) % templates.length;
  applyTemplate(templates[templateCursor].request);
});

loadTemplates().catch((error) => {
  setStatus("模板加载失败");
  emptyState.textContent = `模板加载失败: ${error.message}`;
});
