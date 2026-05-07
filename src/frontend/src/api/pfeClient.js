/**
 * Client HTTP vers les routes churn de l’API FastAPI (`/api/v1/...`).
 * Avec le backend fusionné : même serveur que l’auth — ex. VITE_PFE_API_URL=http://127.0.0.1:8000
 * VITE_PFE_API_KEY optionnel (POST /run-agents, /actions si CHURN_API_KEY est défini côté serveur).
 */

const PFE_BASE = (import.meta.env.VITE_PFE_API_URL || "").replace(/\/$/, "");
const PFE_KEY = import.meta.env.VITE_PFE_API_KEY || "";

async function parseBody(response) {
  const ct = response.headers.get("content-type") || "";
  if (ct.includes("application/json")) {
    return await response.json();
  }
  return await response.text();
}

export function pfeConfigured() {
  return Boolean(PFE_BASE);
}

export async function pfeGet(path) {
  if (!PFE_BASE) {
    throw new Error("VITE_PFE_API_URL n'est pas défini (ex. http://127.0.0.1:8000).");
  }
  const url = `${PFE_BASE}${path.startsWith("/") ? path : `/${path}`}`;
  const headers = { Accept: "application/json" };
  if (PFE_KEY) headers["X-API-Key"] = PFE_KEY;
  const res = await fetch(url, { method: "GET", headers });
  const data = await parseBody(res);
  if (!res.ok) {
    const msg = typeof data === "object" && data?.detail ? data.detail : res.statusText;
    throw new Error(typeof msg === "string" ? msg : JSON.stringify(msg));
  }
  return data;
}

export async function pfePost(path, body) {
  if (!PFE_BASE) {
    throw new Error("VITE_PFE_API_URL n'est pas défini.");
  }
  const url = `${PFE_BASE}${path.startsWith("/") ? path : `/${path}`}`;
  const headers = { Accept: "application/json", "Content-Type": "application/json" };
  if (PFE_KEY) headers["X-API-Key"] = PFE_KEY;
  const res = await fetch(url, {
    method: "POST",
    headers,
    body: body != null ? JSON.stringify(body) : undefined,
  });
  const data = await parseBody(res);
  if (!res.ok) {
    const msg = typeof data === "object" && data?.detail ? data.detail : res.statusText;
    throw new Error(typeof msg === "string" ? msg : JSON.stringify(msg));
  }
  return data;
}
