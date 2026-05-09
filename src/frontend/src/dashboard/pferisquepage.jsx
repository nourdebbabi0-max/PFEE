import { useCallback, useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  LabelList,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { getAtRisk, getMetricsSummary } from "../api/pfe.api.js";
import { pfeConfigured } from "../api/pfeClient.js";

/** Même logique que dashboard/streamlit_app.py (risque croissant → couleur plus chaude). */
const RISK_LABEL_ORDER = ["Sans risque", "Normal", "A risque", "Haut risque", "Critique"];
const RISK_LABEL_COLORS = {
  "Sans risque": "#0d9488",
  Normal: "#0284c7",
  "A risque": "#d97706",
  "Haut risque": "#dc2626",
  Critique: "#7f1d1d",
};

const TIER_COLORS = { low: "#10b981", medium: "#f59e0b", high: "#f43f5e" };
const CLUSTER_PALETTE = ["#6366f1", "#8b5cf6", "#a855f7", "#7c3aed", "#4f46e5", "#818cf8", "#c084fc"];

const CHART_ANIMATION = { isAnimationActive: true, animationDuration: 550, animationBegin: 0 };

const TOOLTIP_PROPS = {
  contentStyle: {
    background: "rgba(15, 23, 42, 0.96)",
    border: "1px solid rgba(148, 163, 184, 0.35)",
    borderRadius: 12,
    padding: "10px 14px",
    boxShadow: "0 12px 40px rgba(0, 0, 0, 0.35)",
  },
  labelStyle: { color: "#f1f5f9", fontWeight: 600 },
  itemStyle: { color: "#e2e8f0" },
  formatter: (value) => [`${Number(value).toLocaleString()} client(s)`, ""],
};

const LABEL_LIST_STYLE = { fill: "#94a3b8", fontSize: 11, fontWeight: 600 };

function riskLabelFill(name) {
  if (RISK_LABEL_COLORS[name]) return RISK_LABEL_COLORS[name];
  let h = 0;
  for (let i = 0; i < String(name).length; i += 1) {
    h = (h + String(name).charCodeAt(i) * (i + 1)) % 360;
  }
  return `hsl(${h}, 55%, 52%)`;
}

function sortRiskRows(rows) {
  const rank = (name) => {
    const i = RISK_LABEL_ORDER.indexOf(name);
    return i === -1 ? 999 : i;
  };
  return [...rows].sort((a, b) => rank(a.name) - rank(b.name) || b.value - a.value);
}

function tierClass(t) {
  const x = (t || "").toLowerCase();
  if (x === "high") return "high";
  if (x === "medium") return "medium";
  return "low";
}

function exportCsv(rows, filenameBase) {
  const headers = ["msisdn", "cluster_name", "risk_label", "risk_tier", "final_risk_score", "is_anomaly"];
  const esc = (v) => {
    const s = v == null ? "" : String(v);
    if (/[",\n]/.test(s)) return `"${s.replace(/"/g, '""')}"`;
    return s;
  };
  const lines = [
    headers.join(","),
    ...rows.map((row) =>
      headers.map((h) => esc(h === "is_anomaly" ? (row[h] ? "1" : "0") : row[h])).join(",")
    ),
  ];
  const blob = new Blob([lines.join("\n")], { type: "text/csv;charset=utf-8" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `${filenameBase}.csv`;
  a.click();
  URL.revokeObjectURL(a.href);
}

function SortTh({ label, sortKey, activeKey, dir, onSort }) {
  const active = activeKey === sortKey;
  return (
    <th scope="col" className="pfe-th-sort" onClick={() => onSort(sortKey)} title="Trier">
      {label}
      <span className="pfe-th-sort-pill" aria-hidden>
        {active ? (dir === "asc" ? "↑" : "↓") : "⇅"}
      </span>
    </th>
  );
}

export default function PfeRisquePage() {
  const [summary, setSummary] = useState(null);
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState("");

  const [tier, setTier] = useState("");
  const [riskLabel, setRiskLabel] = useState("");
  const [clusterName, setClusterName] = useState("");

  const [sortKey, setSortKey] = useState("score");
  const [sortDir, setSortDir] = useState("desc");

  const load = useCallback(async () => {
    if (!pfeConfigured()) {
      setErr(
        "Définissez VITE_PFE_API_URL dans .env du frontend (même URL que le backend FastAPI, ex. http://127.0.0.1:8000) puis relancez Vite."
      );
      setLoading(false);
      return;
    }
    setErr("");
    setLoading(true);
    try {
      const s = await getMetricsSummary();
      setSummary(s);
      const r = await getAtRisk({
        tier: tier || undefined,
        risk_label: riskLabel || undefined,
        cluster_name: clusterName || undefined,
        page: 1,
        page_size: 400,
      });
      setItems(r.items || []);
      setTotal(r.total ?? 0);
    } catch (e) {
      setErr(e?.message || String(e));
    } finally {
      setLoading(false);
    }
  }, [tier, riskLabel, clusterName]);

  useEffect(() => {
    load();
  }, [load]);

  const onSort = (key) => {
    if (key === sortKey) {
      setSortDir((d) => (d === "asc" ? "desc" : "asc"));
    } else {
      setSortKey(key);
      setSortDir(key === "msisdn" || key === "risk_label" || key === "cluster" ? "asc" : "desc");
    }
  };

  const sortedItems = useMemo(() => {
    const list = [...items];
    const mul = sortDir === "asc" ? 1 : -1;
    list.sort((a, b) => {
      if (sortKey === "msisdn") return mul * String(a.msisdn).localeCompare(String(b.msisdn));
      if (sortKey === "cluster")
        return mul * String(a.cluster_name || "").localeCompare(String(b.cluster_name || ""));
      if (sortKey === "risk_label")
        return mul * String(a.risk_label || "").localeCompare(String(b.risk_label || ""));
      if (sortKey === "tier")
        return mul * String(a.risk_tier || "").localeCompare(String(b.risk_tier || ""));
      if (sortKey === "anomaly") return mul * ((a.is_anomaly === b.is_anomaly ? 0 : a.is_anomaly ? 1 : -1));
      const sa = a.final_risk_score != null ? Number(a.final_risk_score) : -1;
      const sb = b.final_risk_score != null ? Number(b.final_risk_score) : -1;
      return mul * (sa - sb);
    });
    return list;
  }, [items, sortKey, sortDir]);

  const byRl = summary?.by_risk_label || {};
  const byCn = summary?.by_cluster_name || {};
  const bt = summary?.by_tier || {};

  const dataTier = useMemo(
    () => [
      { name: "Faible", key: "low", value: Number(bt.low || 0), fill: TIER_COLORS.low },
      { name: "Moyen", key: "medium", value: Number(bt.medium || 0), fill: TIER_COLORS.medium },
      { name: "Élevé", key: "high", value: Number(bt.high || 0), fill: TIER_COLORS.high },
    ],
    [bt.high, bt.low, bt.medium]
  );

  const tierTotal = useMemo(() => dataTier.reduce((s, d) => s + d.value, 0), [dataTier]);

  const dataRisk = useMemo(() => {
    const rows = Object.entries(byRl).map(([name, value]) => ({
      name,
      value: Number(value),
      fill: riskLabelFill(name),
    }));
    return sortRiskRows(rows);
  }, [byRl]);

  const dataCluster = useMemo(() => {
    const rows = Object.entries(byCn)
      .map(([name, value]) => ({ name, value: Number(value) }))
      .sort((a, b) => a.value - b.value);
    return rows.map((row, i) => ({
      ...row,
      fill: CLUSTER_PALETTE[i % CLUSTER_PALETTE.length],
    }));
  }, [byCn]);

  const rlOptions = Object.keys(byRl).sort();
  const cnOptions = Object.keys(byCn).sort();

  const atRiskPct =
    summary && summary.total_clients_scored > 0
      ? ((100 * (summary.at_risk_count ?? 0)) / summary.total_clients_scored).toFixed(1)
      : null;

  const anomalyPct =
    summary && summary.total_clients_scored > 0
      ? ((100 * (summary.anomaly_count ?? 0)) / summary.total_clients_scored).toFixed(1)
      : null;

  const stripSummary = useMemo(() => {
    if (!tierTotal) return "";
    return dataTier
      .filter((d) => d.value > 0)
      .map((d) => `${d.name} ${((100 * d.value) / tierTotal).toFixed(1)} %`)
      .join(" · ");
  }, [dataTier, tierTotal]);

  const csvName = `pfe_clients_${new Date().toISOString().slice(0, 10)}`;

  return (
    <div className="pfe-page content-grid">
      <section className="card dashboard-card pfe-hero" style={{ width: "100%" }}>
        <p className="pfe-hero-eyebrow">Machine learning · scoring &amp; segmentation</p>
        <h2 className="pfe-hero-title">Consulter les résultats du machine learning</h2>
        <p className="pfe-hint pfe-hero-lead">
          Synthèse des scores (<code>clients_segmented</code> → base churn SQLite) exposée par le même backend FastAPI
          que l’authentification. Assurez-vous que <code>VITE_PFE_API_URL</code> pointe vers ce serveur (ex.{" "}
          <code>http://127.0.0.1:8000</code>) et que les données sont importées (<code>import_segmented.py</code>).
        </p>
      </section>

      {err ? <div className="pfe-error">{err}</div> : null}

      {loading && !summary ? (
        <div className="pfe-skeleton-grid" aria-busy="true" aria-label="Chargement des métriques">
          {[1, 2, 3, 4].map((k) => (
            <div key={k} className="pfe-skeleton-block" />
          ))}
        </div>
      ) : null}

      {loading && !summary ? (
        <div className="pfe-charts-row">
          <div className="pfe-skeleton-chart" />
          <div className="pfe-skeleton-chart" />
        </div>
      ) : null}

      {summary && (
        <>
          <div className="pfe-kpi-row">
            <div className="pfe-kpi">
              <div className="label">Clients scorés</div>
              <div className="value">{(summary.total_clients_scored ?? 0).toLocaleString()}</div>
              {summary.date ? <div className="pfe-kpi-sub">Batch {summary.date}</div> : null}
            </div>
            <div className="pfe-kpi pfe-kpi--accent">
              <div className="label">À risque (moy. + élevé)</div>
              <div className="value">{(summary.at_risk_count ?? 0).toLocaleString()}</div>
              {atRiskPct != null ? <div className="pfe-kpi-sub">{atRiskPct} % du parc scoré</div> : null}
            </div>
            <div className="pfe-kpi">
              <div className="label">Anomalies (Isolation Forest)</div>
              <div className="value">{(summary.anomaly_count ?? 0).toLocaleString()}</div>
              {anomalyPct != null ? <div className="pfe-kpi-sub">{anomalyPct} % du parc</div> : null}
            </div>
            <div className="pfe-kpi">
              <div className="label">Messages enregistrés</div>
              <div className="value">{(summary.messages_sent ?? 0).toLocaleString()}</div>
              <div className="pfe-kpi-sub">Actions liées au parc (API)</div>
            </div>
          </div>

          {tierTotal > 0 ? (
            <div className="pfe-chart-card" style={{ minHeight: 0, paddingBottom: 20 }}>
              <h3 style={{ marginBottom: 4 }}>Vue compacte — répartition par tier</h3>
              <p className="pfe-chart-caption">Proportion visuelle (même donnée que le donut)</p>
              <div
                className="pfe-tier-strip"
                role="img"
                aria-label={`Répartition par tier : ${stripSummary}`}
              >
                {dataTier.map((d) =>
                  d.value > 0 ? (
                    <div
                      key={d.key}
                      className="pfe-tier-strip-seg"
                      style={{ flexGrow: d.value, background: d.fill }}
                      title={`${d.name}: ${d.value.toLocaleString()} (${((100 * d.value) / tierTotal).toFixed(1)} %)`}
                    />
                  ) : null
                )}
              </div>
              <div className="pfe-tier-strip-legend">
                {dataTier.map((d) => (
                  <span key={d.key}>
                    <span className="pfe-tier-strip-dot" style={{ background: d.fill }} />
                    {d.name} · {d.value.toLocaleString()}
                    {tierTotal ? ` (${((100 * d.value) / tierTotal).toFixed(1)} %)` : ""}
                  </span>
                ))}
              </div>
            </div>
          ) : null}

          <div className="pfe-section-label">Répartition</div>
          <div className="pfe-charts-row">
            <div className="pfe-chart-card">
              <h3>Tiers de risque (low / medium / high)</h3>
              <p className="pfe-chart-caption">Part des clients par classe agrégée du modèle</p>
              <div className="pfe-donut-wrap">
                <ResponsiveContainer width="100%" height={268}>
                  <PieChart>
                    <Pie
                      data={dataTier}
                      dataKey="value"
                      nameKey="name"
                      cx="50%"
                      cy="48%"
                      innerRadius={68}
                      outerRadius={100}
                      paddingAngle={2}
                      stroke="rgba(15, 23, 42, 0.88)"
                      strokeWidth={2}
                      label={false}
                      {...CHART_ANIMATION}
                    >
                      {dataTier.map((entry) => (
                        <Cell key={entry.key} fill={entry.fill} />
                      ))}
                    </Pie>
                    <Tooltip {...TOOLTIP_PROPS} />
                    <Legend
                      verticalAlign="bottom"
                      height={28}
                      formatter={(value) => <span style={{ color: "#cbd5e1" }}>{value}</span>}
                    />
                  </PieChart>
                </ResponsiveContainer>
                <div className="pfe-donut-center">
                  <span className="pfe-donut-center-value">{tierTotal.toLocaleString()}</span>
                  <span className="pfe-donut-center-label">clients (tiers)</span>
                </div>
              </div>
            </div>
            <div className="pfe-chart-card">
              <h3>Libellés de risque (échelle ML)</h3>
              <p className="pfe-chart-caption">Effectifs par catégorie (export segmenté)</p>
              {dataRisk.length > 0 ? (
                <ResponsiveContainer width="100%" height={268}>
                  <BarChart data={dataRisk} margin={{ top: 28, right: 12, left: 4, bottom: 56 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(148, 163, 184, 0.12)" vertical={false} />
                    <XAxis
                      dataKey="name"
                      tick={{ fontSize: 10, fill: "#94a3b8" }}
                      interval={0}
                      angle={-28}
                      textAnchor="end"
                      height={72}
                    />
                    <YAxis tick={{ fontSize: 11, fill: "#94a3b8" }} allowDecimals={false} width={42} />
                    <Tooltip {...TOOLTIP_PROPS} />
                    <Bar dataKey="value" name="Clients" radius={[8, 8, 0, 0]} maxBarSize={50} {...CHART_ANIMATION}>
                      <LabelList
                        dataKey="value"
                        position="top"
                        formatter={(v) => (v > 0 ? String(v) : "")}
                        style={LABEL_LIST_STYLE}
                      />
                      {dataRisk.map((entry) => (
                        <Cell key={entry.name} fill={entry.fill} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              ) : (
                <p className="pfe-hint" style={{ marginTop: 48 }}>
                  Aucun libellé <code>risk_label</code> — importez les résultats (<code>import_segmented.py</code>).
                </p>
              )}
            </div>
          </div>

          {dataCluster.length > 0 ? (
            <>
              <div className="pfe-section-label">Segments</div>
              <div className="pfe-chart-card pfe-chart-card--wide">
                <h3>Clusters nommés (<code>cluster_name</code>)</h3>
                <p className="pfe-chart-caption">Volumes par segment issu du clustering</p>
                <ResponsiveContainer width="100%" height={Math.max(248, dataCluster.length * 42)}>
                  <BarChart
                    layout="vertical"
                    data={dataCluster}
                    margin={{ top: 8, right: 36, left: 8, bottom: 8 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(148, 163, 184, 0.12)" horizontal={false} />
                    <XAxis type="number" allowDecimals={false} tick={{ fontSize: 11, fill: "#94a3b8" }} />
                    <YAxis
                      type="category"
                      dataKey="name"
                      width={140}
                      tick={{ fontSize: 10, fill: "#94a3b8" }}
                      tickFormatter={(v) => (String(v).length > 22 ? `${String(v).slice(0, 20)}…` : v)}
                    />
                    <Tooltip {...TOOLTIP_PROPS} />
                    <Bar dataKey="value" name="Clients" radius={[0, 8, 8, 0]} maxBarSize={32} {...CHART_ANIMATION}>
                      <LabelList
                        dataKey="value"
                        position="right"
                        formatter={(v) => (v > 0 ? String(v) : "")}
                        style={LABEL_LIST_STYLE}
                      />
                      {dataCluster.map((entry) => (
                        <Cell key={entry.name} fill={entry.fill} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </>
          ) : null}
        </>
      )}

      <section className="card dashboard-card" style={{ width: "100%" }}>
        <div className="pfe-toolbar">
          <h3>Filtres &amp; liste</h3>
          <button
            type="button"
            className="pfe-secondary-btn"
            disabled={!sortedItems.length || loading}
            onClick={() => exportCsv(sortedItems, csvName)}
          >
            Exporter CSV ({sortedItems.length})
          </button>
        </div>
        <div className="pfe-filters">
          <div>
            <label>Tier</label>
            <select value={tier} onChange={(e) => setTier(e.target.value)}>
              <option value="">Tous</option>
              <option value="low">low</option>
              <option value="medium">medium</option>
              <option value="high">high</option>
            </select>
          </div>
          <div>
            <label>Libellé de risque (ML)</label>
            <select value={riskLabel} onChange={(e) => setRiskLabel(e.target.value)}>
              <option value="">Tous</option>
              {rlOptions.map((o) => (
                <option key={o} value={o}>
                  {o}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label>Segment</label>
            <select value={clusterName} onChange={(e) => setClusterName(e.target.value)}>
              <option value="">Tous</option>
              {cnOptions.map((o) => (
                <option key={o} value={o}>
                  {o}
                </option>
              ))}
            </select>
          </div>
          <div>
            <button type="button" className="primary-btn" onClick={load} disabled={loading} style={{ width: "100%" }}>
              {loading ? "Actualisation…" : "Rafraîchir"}
            </button>
          </div>
        </div>
        <p className="pfe-hint" style={{ marginTop: 12 }}>
          {total.toLocaleString()} client(s) correspondant(s)
          {loading && summary ? " — mise à jour…" : ""}
        </p>

        <div className="pfe-table-wrap" style={{ marginTop: 16 }}>
          <table className="pfe-table">
            <thead>
              <tr>
                <SortTh label="MSISDN" sortKey="msisdn" activeKey={sortKey} dir={sortDir} onSort={onSort} />
                <SortTh label="Segment" sortKey="cluster" activeKey={sortKey} dir={sortDir} onSort={onSort} />
                <SortTh label="Risque (5 niv.)" sortKey="risk_label" activeKey={sortKey} dir={sortDir} onSort={onSort} />
                <SortTh label="Tier" sortKey="tier" activeKey={sortKey} dir={sortDir} onSort={onSort} />
                <SortTh label="Score" sortKey="score" activeKey={sortKey} dir={sortDir} onSort={onSort} />
                <SortTh label="Anomalie" sortKey="anomaly" activeKey={sortKey} dir={sortDir} onSort={onSort} />
              </tr>
            </thead>
            <tbody>
              {sortedItems.length === 0 ? (
                <tr>
                  <td colSpan={6} className="pfe-hint" style={{ textAlign: "center", padding: "24px" }}>
                    Aucune ligne (import ou filtres).
                  </td>
                </tr>
              ) : (
                sortedItems.map((row) => {
                  const score = row.final_risk_score != null ? Number(row.final_risk_score) : null;
                  const barPct = score != null && score >= 0 ? Math.min(100, Math.max(0, score * 100)) : 0;
                  const rl = row.risk_label || "";
                  return (
                    <tr key={row.msisdn}>
                      <td>
                        <Link to={`/app/pfe/client/${encodeURIComponent(row.msisdn)}`}>{row.msisdn}</Link>
                      </td>
                      <td>{row.cluster_name || "—"}</td>
                      <td>
                        {rl ? (
                          <span className="pfe-risk-cell">
                            <span
                              className="pfe-risk-dot"
                              style={{ background: riskLabelFill(rl) }}
                              title={rl}
                            />
                            {rl}
                          </span>
                        ) : (
                          "—"
                        )}
                      </td>
                      <td>
                        <span className={`pfe-badge ${tierClass(row.risk_tier)}`}>{row.risk_tier}</span>
                      </td>
                      <td className="pfe-score-bar-cell">
                        <div>{score != null ? score.toFixed(4) : "—"}</div>
                        {score != null ? (
                          <div className="pfe-score-bar-track" aria-hidden>
                            <div className="pfe-score-bar-fill" style={{ width: `${barPct}%` }} />
                          </div>
                        ) : null}
                      </td>
                      <td>
                        {row.is_anomaly ? (
                          <span className="pfe-badge high" style={{ fontSize: "0.7rem" }}>
                            Oui
                          </span>
                        ) : (
                          <span className="pfe-hint">Non</span>
                        )}
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
