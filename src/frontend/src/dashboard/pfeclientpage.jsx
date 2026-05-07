import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { getClientDetail, runAgents } from "../api/pfe.api.js";
import { pfeConfigured } from "../api/pfeClient.js";

export default function PfeClientPage() {
  const { msisdn = "" } = useParams();
  const [data, setData] = useState(null);
  const [err, setErr] = useState("");
  const [loading, setLoading] = useState(true);
  const [agentResult, setAgentResult] = useState(null);
  const [agentLoading, setAgentLoading] = useState(false);
  const [agentErr, setAgentErr] = useState("");

  useEffect(() => {
    if (!pfeConfigured() || !msisdn) {
      setErr(!pfeConfigured() ? "VITE_PFE_API_URL manquant dans .env du frontend." : "MSISDN manquant.");
      setLoading(false);
      return;
    }
    (async () => {
      setErr("");
      setLoading(true);
      setAgentResult(null);
      setAgentErr("");
      try {
        const d = await getClientDetail(msisdn);
        setData(d);
      } catch (e) {
        setErr(e?.message || String(e));
        setData(null);
      } finally {
        setLoading(false);
      }
    })();
  }, [msisdn]);

  async function onRunAgents() {
    if (!msisdn) return;
    setAgentLoading(true);
    setAgentErr("");
    setAgentResult(null);
    try {
      const r = await runAgents(msisdn);
      setAgentResult(r);
    } catch (e) {
      setAgentErr(e?.message || String(e));
    } finally {
      setAgentLoading(false);
    }
  }

  const latest = data?.latest;

  return (
    <div className="pfe-page content-grid">
      <div className="pfe-btn-row" style={{ marginBottom: 8 }}>
        <Link to="/app/pfe" className="link-btn" style={{ display: "inline-block" }}>
          ← Retour liste PFE
        </Link>
      </div>

      <section className="card dashboard-card" style={{ width: "100%" }}>
        <h2>Détail client — {msisdn}</h2>
        {loading ? <p className="pfe-hint">Chargement…</p> : null}
        {err ? <div className="pfe-error">{err}</div> : null}
      </section>

      {latest && (
        <>
          <div className="pfe-kpi-row">
            <div className="pfe-kpi">
              <div className="label">Segment (notebook)</div>
              <div className="value" style={{ fontSize: "1.1rem" }}>
                {latest.cluster_name || "—"}
              </div>
            </div>
            <div className="pfe-kpi">
              <div className="label">Risque (5 niv.)</div>
              <div className="value" style={{ fontSize: "1.1rem" }}>
                {latest.risk_label || "—"}
              </div>
            </div>
            <div className="pfe-kpi">
              <div className="label">Tier</div>
              <div className="value">{String(latest.risk_tier || "—")}</div>
            </div>
            <div className="pfe-kpi">
              <div className="label">Score final</div>
              <div className="value">
                {latest.final_risk_score != null ? Number(latest.final_risk_score).toFixed(4) : "—"}
              </div>
            </div>
            <div className="pfe-kpi">
              <div className="label">Anomalie IF</div>
              <div className="value">{latest.is_anomaly ? "Oui" : "Non"}</div>
            </div>
          </div>

          <section className="card dashboard-card" style={{ width: "100%" }}>
            <h3>Top drivers (z-scores)</h3>
            {Array.isArray(latest.top_drivers) && latest.top_drivers.length > 0 ? (
              <div className="pfe-table-wrap">
                <table className="pfe-table">
                  <thead>
                    <tr>
                      <th>Variable</th>
                      <th>Valeur</th>
                      <th>z</th>
                    </tr>
                  </thead>
                  <tbody>
                    {latest.top_drivers.map((d, i) => (
                      <tr key={i}>
                        <td>{d.feature}</td>
                        <td>{d.value != null ? String(d.value) : "—"}</td>
                        <td>{d.z_score != null ? Number(d.z_score).toFixed(3) : "—"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <p className="pfe-hint">Aucun driver.</p>
            )}
          </section>

          <section className="card dashboard-card" style={{ width: "100%" }}>
            <h3>Multi-agents (LangGraph)</h3>
            <p className="pfe-hint">
              Lance profiling, explicabilité, décision et message (clé API requise si{" "}
              <code>API_KEY</code> est défini côté API).
            </p>
            <div className="pfe-btn-row" style={{ marginTop: 12 }}>
              <button
                type="button"
                className="primary-btn"
                onClick={onRunAgents}
                disabled={agentLoading}
              >
                {agentLoading ? "Exécution…" : "Lancer les agents"}
              </button>
            </div>
            {agentErr ? <div className="pfe-error" style={{ marginTop: 12 }}>{agentErr}</div> : null}
            {agentResult ? (
              <div style={{ marginTop: 16, fontSize: "0.9rem", color: "var(--muted)" }}>
                <p>
                  <strong>Run</strong> : {agentResult.run_id}
                </p>
                <p>
                  <strong>Action</strong> : {agentResult.decision?.recommended_action}
                </p>
                {agentResult.message?.message_text ? (
                  <p style={{ marginTop: 8, whiteSpace: "pre-wrap", color: "var(--text)" }}>
                    {agentResult.message.message_text}
                  </p>
                ) : null}
              </div>
            ) : null}
          </section>
        </>
      )}
    </div>
  );
}
