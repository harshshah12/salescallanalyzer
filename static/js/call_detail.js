async function loadCall() {
  try {
    const res = await fetch(`/api/calls/${CALL_ID}`);
    if (!res.ok) {
      document.getElementById("call-loading").textContent = "Call not found.";
      return;
    }
    const call = await res.json();

    document.getElementById("call-loading").style.display = "none";
    document.getElementById("call-content").style.display = "block";

    // Status badge
    document.getElementById("call-status-badge").innerHTML = statusBadge(call.status);

    if (call.status !== "complete") {
      document.getElementById("call-loading").style.display = "block";
      document.getElementById("call-loading").innerHTML = `
        <div style="margin-bottom:1rem">Status: <strong>${call.status}</strong></div>
        <div class="progress-track" style="width:200px;margin:0 auto 0.5rem">
          <div class="progress-fill progress-anim"></div>
        </div>
        <div class="progress-label" style="text-align:center">${
          call.status === "transcribing" ? "Transcribing audio…" :
          call.status === "analyzing"    ? "Analyzing transcript…" :
          "Processing…"
        }</div>`;
      document.getElementById("call-content").style.display = "none";
      // Keep polling until done
      setTimeout(loadCall, 2500);
      return;
    }

    const a = call.analysis;
    const m = call.metadata;
    const t = call.transcript;

    // Summary
    document.getElementById("call-summary").textContent = a?.summary || "No summary available.";
    document.getElementById("meta-agent").textContent = m?.agent_name || "—";
    document.getElementById("meta-customer").textContent = m?.customer_name || "—";
    document.getElementById("meta-duration").textContent = formatDuration(m?.duration_seconds);

    // Score & sentiment
    document.getElementById("overall-score").textContent = a?.overall_score?.toFixed(1) ?? "—";
    document.getElementById("sentiment-badge").innerHTML = sentimentBadge(a?.sentiment);

    // Audio player
    if (m?.file_name) {
      const audioCard = document.getElementById("audio-card");
      audioCard.style.display = "block";
      document.getElementById("audio-player").src = `/static/uploads/${m.file_name}`;
    }

    // Talk time
    const agentPct = t?.agent_talk_time_pct ?? 50;
    const custPct = t?.customer_talk_time_pct ?? 50;
    document.getElementById("talk-agent-bar").style.width = `${agentPct}%`;
    document.getElementById("talk-customer-bar").style.width = `${custPct}%`;
    document.getElementById("talk-agent-pct").textContent = `${agentPct}%`;
    document.getElementById("talk-customer-pct").textContent = `${custPct}%`;

    // Agent scores
    const scores = a?.agent_scores;
    const scoreLabels = {
      communication_clarity: "Communication",
      politeness: "Politeness",
      business_knowledge: "Business Knowledge",
      problem_handling: "Problem Handling",
      listening_ability: "Listening",
    };
    document.getElementById("agent-scores").innerHTML = Object.entries(scoreLabels).map(([key, label]) => {
      const val = scores?.[key] ?? 0;
      return `<div class="score-row">
        <span class="label">${label}</span>
        <div class="bar-track"><div class="bar-fill" style="width:${val * 10}%"></div></div>
        <span class="val">${val}</span>
      </div>`;
    }).join("");

    // Keywords
    const kw = a?.keywords ?? [];
    document.getElementById("keywords-tags").innerHTML = kw.length
      ? kw.map(k => `<span class="keyword-tag">${k}</span>`).join("")
      : "No keywords extracted.";

    // Questionnaire
    const q = a?.questionnaire ?? [];
    document.getElementById("questionnaire-list").innerHTML = q.map(item =>
      `<li><span class="check-icon">${item.asked ? "✅" : "⬜"}</span>${item.question}</li>`
    ).join("") || "<li>No questionnaire data.</li>";

    // Action items
    const actions = a?.action_items ?? [];
    document.getElementById("action-items-list").innerHTML = actions.map(item =>
      `<li>${item}</li>`
    ).join("") || "<li>No action items identified.</li>";

    // Observations
    const obs = a?.observations;
    document.getElementById("obs-positive-list").innerHTML = (obs?.positive ?? []).map(o => `<li>✓ ${o}</li>`).join("") || "<li>None noted.</li>";
    document.getElementById("obs-negative-list").innerHTML = (obs?.negative ?? []).map(o => `<li>✗ ${o}</li>`).join("") || "<li>None noted.</li>";

    // Transcript
    const segments = t?.segments ?? [];
    document.getElementById("transcript-segments").innerHTML = segments.length
      ? segments.map(seg => `
          <div class="segment segment-${seg.speaker}">
            <div class="segment-speaker">${seg.speaker} <span class="segment-time">${seg.start_time.toFixed(1)}s</span></div>
            <div>${seg.text}</div>
          </div>
        `).join("")
      : `<div class="segment segment-unknown"><div>${t?.full_text || "No transcript available."}</div></div>`;

  } catch (e) {
    document.getElementById("call-loading").textContent = "Error loading call data.";
    console.error(e);
  }
}

loadCall();
