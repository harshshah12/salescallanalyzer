async function loadDashboard() {
  try {
    const [summary, calls] = await Promise.all([
      fetch("/api/dashboard/summary").then(r => r.json()),
      fetch("/api/calls?limit=50").then(r => r.json()),
    ]);

    document.getElementById("stat-total").textContent = summary.total_calls ?? 0;
    document.getElementById("stat-score").textContent = summary.average_score?.toFixed(1) ?? "—";
    document.getElementById("stat-duration").textContent = formatDuration(summary.avg_duration_seconds);
    document.getElementById("stat-actions").textContent = summary.total_action_items ?? 0;

    const total = summary.total_calls || 1;
    const s = summary.sentiment;
    document.getElementById("sentiment-bars").innerHTML = [
      { label: "Positive", key: "positive", cls: "bar-positive" },
      { label: "Neutral", key: "neutral", cls: "bar-neutral" },
      { label: "Negative", key: "negative", cls: "bar-negative" },
    ].map(({ label, key, cls }) => {
      const count = s[key] ?? 0;
      const pct = Math.round(count / total * 100);
      return `<div class="sentiment-row">
        <span class="label">${label}</span>
        <div class="bar-track"><div class="bar-fill ${cls}" style="width:${pct}%"></div></div>
        <span class="count">${count}</span>
      </div>`;
    }).join("");

    const kw = summary.top_keywords ?? [];
    document.getElementById("keywords-list").innerHTML = kw.length
      ? kw.map(k => `<span class="keyword-tag">${k.keyword} <small>(${k.count})</small></span>`).join("")
      : '<span class="loading">No keywords yet</span>';

    renderCallsTable(calls);
  } catch (e) {
    console.error("Dashboard load error:", e);
  }
}

function renderCallsTable(calls) {
  const tbody = document.getElementById("calls-tbody");
  if (!calls.length) {
    tbody.innerHTML = '<tr><td colspan="8" class="loading">No calls yet. Upload one to get started.</td></tr>';
    return;
  }
  tbody.innerHTML = calls.map(c => buildRow(c)).join("");
}

function buildRow(c) {
  const isProcessing = c.status === "transcribing" || c.status === "analyzing" || c.status === "pending";
  const progressHtml = isProcessing ? buildProgressBar(c.status) : "";
  return `<tr id="row-${c.id}">
    <td>${c.agent_name || "—"}</td>
    <td>${c.customer_name || "—"}</td>
    <td>${formatDuration(c.duration_seconds)}</td>
    <td>${c.overall_score != null ? c.overall_score.toFixed(1) : "—"}</td>
    <td>${sentimentBadge(c.sentiment)}</td>
    <td>
      ${statusBadge(c.status)}
      ${progressHtml}
    </td>
    <td>${new Date(c.created_at).toLocaleDateString()}</td>
    <td>
      ${c.status === "complete" ? `<a href="/calls/${c.id}">View</a>` : ""}
      <button class="btn btn-secondary" style="padding:0.2rem 0.6rem;font-size:0.75rem;margin-left:0.5rem" onclick="deleteCall('${c.id}')">Delete</button>
    </td>
  </tr>`;
}

function buildProgressBar(status) {
  const steps = ["pending", "transcribing", "analyzing"];
  const labels = { pending: "Queued", transcribing: "Transcribing…", analyzing: "Analyzing…" };
  const idx = steps.indexOf(status);
  // indeterminate animated bar width cycles via CSS animation
  return `<div class="progress-wrap">
    <div class="progress-track"><div class="progress-fill progress-anim"></div></div>
    <div class="progress-label">${labels[status] || status}</div>
  </div>`;
}

// Poll a single call until complete/failed, then refresh its row
function pollCall(callId) {
  const interval = setInterval(async () => {
    try {
      const res = await fetch(`/api/calls/${callId}/status`);
      if (!res.ok) { clearInterval(interval); return; }
      const c = await res.json();

      const row = document.getElementById(`row-${callId}`);
      if (row) row.outerHTML = buildRow(c);

      if (c.status === "complete" || c.status === "failed") {
        clearInterval(interval);
        loadDashboard(); // refresh stats too
        if (c.status === "complete") {
          window.location.href = `/calls/${callId}`;
        }
      }
    } catch { clearInterval(interval); }
  }, 2000);
}

async function deleteCall(id) {
  if (!confirm("Delete this call?")) return;
  await fetch(`/api/calls/${id}`, { method: "DELETE" });
  loadDashboard();
}

function openUploadModal() {
  document.getElementById("upload-modal").style.display = "flex";
}

function closeUploadModal() {
  document.getElementById("upload-modal").style.display = "none";
  document.getElementById("upload-status").textContent = "";
  document.getElementById("upload-form").reset();
}

document.getElementById("upload-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const statusEl = document.getElementById("upload-status");
  const btn = e.target.querySelector('[type="submit"]');
  btn.disabled = true;
  statusEl.className = "upload-status";
  statusEl.textContent = "Uploading…";

  try {
    const formData = new FormData(e.target);
    const res = await fetch("/api/upload", { method: "POST", body: formData });
    const data = await res.json();

    if (!res.ok) {
      statusEl.className = "upload-status error";
      statusEl.textContent = data.detail || "Upload failed";
      btn.disabled = false;
    } else {
      closeUploadModal();
      // Immediately inject a pending row and start polling
      const tbody = document.getElementById("calls-tbody");
      const tempRow = document.createElement("tr");
      tempRow.id = `row-${data.call_id}`;
      tempRow.innerHTML = `
        <td>—</td><td>—</td><td>—</td><td>—</td>
        <td>${sentimentBadge(null)}</td>
        <td>${statusBadge("transcribing")}${buildProgressBar("transcribing")}</td>
        <td>${new Date().toLocaleDateString()}</td>
        <td><button class="btn btn-secondary" style="padding:0.2rem 0.6rem;font-size:0.75rem" onclick="deleteCall('${data.call_id}')">Delete</button></td>
      `;
      // Prepend to table
      if (tbody.firstChild) tbody.insertBefore(tempRow, tbody.firstChild);
      else tbody.appendChild(tempRow);

      pollCall(data.call_id);
    }
  } catch (err) {
    statusEl.className = "upload-status error";
    statusEl.textContent = "Network error. Please try again.";
    btn.disabled = false;
  }
});

loadDashboard();
setInterval(loadDashboard, 30000);
