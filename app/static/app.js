const currentTableBody = document.querySelector("#currentTable tbody");
const message = document.querySelector("#message");
const form = document.querySelector("#addModelForm");
const repoInput = document.querySelector("#repoInput");

function setMessage(text, isError = false) {
  message.textContent = text;
  message.style.color = isError ? "#d1242f" : "#4f607b";
}

async function fetchJSON(url, options = {}) {
  const res = await fetch(url, options);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || `${res.status} ${res.statusText}`);
  }
  return data;
}

function renderCurrent(items) {
  currentTableBody.innerHTML = "";
  for (const item of items) {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${item.repo_id}</td>
      <td>${item.likes}</td>
      <td>${item.downloads}</td>
      <td>${item.fetched_at}</td>
    `;
    currentTableBody.appendChild(tr);
  }
}

async function refreshCurrent() {
  const data = await fetchJSON("/api/metrics/current");
  renderCurrent(data.items || []);
}

async function tick() {
  try {
    await refreshCurrent();
    setMessage("");
  } catch (err) {
    setMessage(`刷新失败: ${err.message}`, true);
  }
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const repo = repoInput.value.trim();
  if (!repo) return;
  try {
    await fetchJSON("/api/models", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ repo_id: repo }),
    });
    repoInput.value = "";
    setMessage(`已添加监控模型: ${repo}`);
    await tick();
  } catch (err) {
    setMessage(`新增失败: ${err.message}`, true);
  }
});

tick();
setInterval(tick, 10_000);
