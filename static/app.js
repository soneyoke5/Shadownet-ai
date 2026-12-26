function showError(target, message) {
  const box = document.getElementById(target);
  const heading = document.createElement("div");
  const description = document.createElement("p");

  box.replaceChildren();
  box.className = "result error";
  heading.className = "status";
  heading.textContent = "CHECK NOT COMPLETED";
  description.className = "result-message";
  description.textContent = message;
  box.append(heading, description);
}

function renderResult(target, data) {
  if (!Number.isFinite(data.score) || !Array.isArray(data.findings)) {
    throw new Error("The scanner returned an unexpected response.");
  }

  const box = document.getElementById(target);
  const score = Math.max(0, Math.min(100, Math.round(data.score)));
  const risk = score >= 60 ? "high" : score >= 30 ? "medium" : "low";
  const color = risk === "high" ? "var(--red)" : risk === "medium" ? "var(--yellow)" : "var(--green)";
  const top = document.createElement("div");
  const status = document.createElement("span");
  const scoreLabel = document.createElement("span");
  const scoreValue = document.createTextNode(String(score));
  const scoreScale = document.createElement("small");
  const meter = document.createElement("div");
  const meterFill = document.createElement("span");
  const findings = document.createElement("ul");

  box.replaceChildren();
  box.className = "result";
  top.className = "result-top";
  status.className = "status";
  status.style.color = color;
  status.textContent = data.status || "CHECK COMPLETE";
  scoreLabel.className = "score";
  scoreScale.textContent = "/100";
  scoreLabel.append(scoreValue, scoreScale);
  top.append(status, scoreLabel);
  meter.className = "meter";
  meter.setAttribute("role", "progressbar");
  meter.setAttribute("aria-label", "Risk indicator");
  meter.setAttribute("aria-valuemin", "0");
  meter.setAttribute("aria-valuemax", "100");
  meter.setAttribute("aria-valuenow", String(score));
  meterFill.style.width = `${score}%`;
  meterFill.style.background = color;
  meter.append(meterFill);
  if (Number.isFinite(data.ai_score) && Number.isFinite(data.rule_score)) {
    const aiSummary = document.createElement("p");
    aiSummary.className = "ai-summary";
    aiSummary.textContent = `AI model: ${Math.round(data.ai_score)} / 100 · Rule checks: ${Math.round(data.rule_score)} / 100`;
    box.append(top, meter, aiSummary);
  } else {
    box.append(top, meter);
  }
  findings.append(...data.findings.map(item => {
    const finding = document.createElement("li");
    finding.textContent = String(item);
    return finding;
  }));
  box.append(findings);
}

async function scan(endpoint, payload, buttonId, resultId, input) {
  const button = document.getElementById(buttonId);
  const label = button.querySelector("span");
  const originalLabel = label.textContent;
  const value = input.value.trim();

  if (!value) {
    showError(resultId, "Add a link or message above to start a check.");
    input.focus();
    return;
  }

  button.disabled = true;
  button.setAttribute("aria-busy", "true");
  label.textContent = "CHECKING...";

  try {
    const response = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ [payload]: value })
    });
    if (!response.ok) {
      throw new Error("The check could not be completed. Please try again.");
    }

    renderResult(resultId, await response.json());
  } catch (error) {
    showError(resultId, error instanceof Error ? error.message : "The check could not be completed. Please try again.");
  } finally {
    button.disabled = false;
    button.removeAttribute("aria-busy");
    label.textContent = originalLabel;
  }
}

const urlInput = document.getElementById("urlInput");
const smsInput = document.getElementById("smsInput");

document.getElementById("urlForm").addEventListener("submit", event => {
  event.preventDefault();
  scan("/api/scan-url", "url", "urlButton", "urlResult", urlInput);
});

document.getElementById("smsForm").addEventListener("submit", event => {
  event.preventDefault();
  scan("/api/scan-sms", "message", "smsButton", "smsResult", smsInput);
});

document.querySelector('[data-example="url"]').addEventListener("click", () => {
  urlInput.value = "http://192.0.2.1/verify-account";
  urlInput.focus();
  document.getElementById("urlResult").className = "result hidden";
});

document.querySelector('[data-example="sms"]').addEventListener("click", () => {
  smsInput.value = "Urgent: your account will be blocked today. Verify now at http://example.test";
  smsInput.focus();
  document.getElementById("smsResult").className = "result hidden";
});
