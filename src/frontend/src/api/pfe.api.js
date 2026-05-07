import { pfeGet, pfePost } from "./pfeClient.js";

const PREFIX = "/api/v1";

export function getMetricsSummary(date) {
  const q = date ? `?date=${encodeURIComponent(date)}` : "";
  return pfeGet(`${PREFIX}/metrics/summary${q}`);
}

export function getAtRisk(params) {
  const p = new URLSearchParams();
  if (params.tier) p.set("tier", params.tier);
  if (params.risk_label) p.set("risk_label", params.risk_label);
  if (params.cluster_name) p.set("cluster_name", params.cluster_name);
  if (params.date) p.set("date", params.date);
  p.set("page", String(params.page || 1));
  p.set("page_size", String(params.page_size || 200));
  const q = p.toString();
  return pfeGet(`${PREFIX}/clients/at-risk?${q}`);
}

export function getClientDetail(msisdn) {
  return pfeGet(`${PREFIX}/clients/${encodeURIComponent(msisdn)}`);
}

export function runAgents(msisdn) {
  return pfePost(`${PREFIX}/clients/${encodeURIComponent(msisdn)}/run-agents`, {});
}

export function getDashboardLinkPfe() {
  return pfeGet(`${PREFIX}/dashboard/link`);
}
