// Shared utilities

function formatDuration(seconds) {
  if (!seconds) return "—";
  const m = Math.floor(seconds / 60);
  const s = Math.floor(seconds % 60);
  return `${m}m ${s}s`;
}

function sentimentBadge(sentiment) {
  if (!sentiment) return '<span class="badge badge-pending">—</span>';
  return `<span class="badge badge-${sentiment}">${sentiment}</span>`;
}

function statusBadge(status) {
  return `<span class="badge badge-${status}">${status}</span>`;
}
