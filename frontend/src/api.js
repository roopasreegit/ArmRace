const API_BASE = "http://127.0.0.1:8000";

export async function startBatch(limit, maxRealLinks) {
  const res = await fetch(`${API_BASE}/run-batch`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ limit, max_real_links: maxRealLinks }),
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `Request failed: ${res.status}`);
  }
  return res.json();
}

export async function getStatus() {
  const res = await fetch(`${API_BASE}/status`);
  return res.json();
}

export async function getBanditState() {
  const res = await fetch(`${API_BASE}/bandit-state`);
  return res.json();
}

export async function getMetrics() {
  const res = await fetch(`${API_BASE}/metrics`);
  return res.json();
}

export async function getAuditLog() {
  const res = await fetch(`${API_BASE}/audit-log`);
  return res.json();
}
