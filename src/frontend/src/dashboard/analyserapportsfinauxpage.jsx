import { useEffect, useState } from "react";
import {
  getFinalReportsRequest,
  previewFinalReportRequest,
  getOracleTableRequest
} from "../api/reports.api";

function formatDate(timestamp) {
  if (!timestamp) return "-";

  return new Date(timestamp * 1000).toLocaleString("fr-FR", {
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit"
  });
}

function formatSize(bytes) {
  if (!bytes && bytes !== 0) return "-";

  if (bytes < 1024) return `${bytes} o`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} Ko`;

  return `${(bytes / (1024 * 1024)).toFixed(1)} Mo`;
}

export default function AnalyseRapportsFinauxPage() {
  const [reports, setReports] = useState([]);
  const [selectedReport, setSelectedReport] = useState(null);
  const [reportRows, setReportRows] = useState([]);

  const [oracleTable, setOracleTable] = useState("");
  const [oracleRows, setOracleRows] = useState([]);

  const [loading, setLoading] = useState(true);
  const [previewLoading, setPreviewLoading] = useState(false);
  const [oracleLoading, setOracleLoading] = useState(false);
  const [refreshing, setRefreshing] = useState(false);

  const [error, setError] = useState("");

  async function loadReports() {
    setLoading(true);
    setError("");

    try {
      const data = await getFinalReportsRequest();
      setReports(Array.isArray(data) ? data : []);
    } catch (error) {
      console.error(error);
      setError("Impossible de charger les rapports finaux.");
    } finally {
      setLoading(false);
    }
  }

  async function loadOracleTable(tableName, options = {}) {
    const { clearRows = true } = options;

    setOracleLoading(true);
    setError("");
    setOracleTable(tableName);

    if (clearRows) {
      setOracleRows([]);
    }

    try {
      const data = await getOracleTableRequest(tableName);
      setOracleRows(Array.isArray(data.rows) ? data.rows : []);
    } catch (error) {
      console.error(error);
      setError(`Impossible de charger la table Oracle ${tableName}.`);
    } finally {
      setOracleLoading(false);
    }
  }

  async function handlePreview(filename) {
    setPreviewLoading(true);
    setError("");

    try {
      const data = await previewFinalReportRequest(filename);

      setSelectedReport(data.filename);
      setReportRows(Array.isArray(data.rows) ? data.rows : []);
    } catch (error) {
      console.error(error);
      setError("Impossible d’afficher le contenu du rapport.");
    } finally {
      setPreviewLoading(false);
    }
  }

  async function handleOracleTablePreview(tableName) {
    await loadOracleTable(tableName, { clearRows: true });
  }

  async function handleRefreshAll() {
    setRefreshing(true);
    setError("");

    try {
      await loadReports();

      if (oracleTable) {
        await loadOracleTable(oracleTable, { clearRows: false });
      }

      if (selectedReport) {
        const data = await previewFinalReportRequest(selectedReport);
        setSelectedReport(data.filename);
        setReportRows(Array.isArray(data.rows) ? data.rows : []);
      }
    } catch (error) {
      console.error(error);
      setError("Impossible d’actualiser les données.");
    } finally {
      setRefreshing(false);
    }
  }

  useEffect(() => {
    loadReports();
  }, []);

  const columns = reportRows.length > 0 ? Object.keys(reportRows[0]) : [];
  const oracleColumns = oracleRows.length > 0 ? Object.keys(oracleRows[0]) : [];

  return (
    <div className="card dashboard-card">
      <div className="reports-header">
        <div>
          <h2>Rapports finaux ELT</h2>
          <p>
            Liste des fichiers CSV générés automatiquement par le pipeline ELT.
          </p>
        </div>

        <button
          className="reports-refresh-btn"
          type="button"
          onClick={handleRefreshAll}
          disabled={refreshing || loading || oracleLoading || previewLoading}
        >
          {refreshing ? "Actualisation..." : "Actualiser"}
        </button>
      </div>

      {error ? <p className="reports-error">{error}</p> : null}

      {loading ? (
        <p>Chargement des rapports...</p>
      ) : reports.length === 0 ? (
        <p>Aucun rapport CSV trouvé pour le moment.</p>
      ) : (
        <div className="reports-table-wrap">
          <table className="reports-table">
            <thead>
              <tr>
                <th>Nom du fichier</th>
                <th>Taille</th>
                <th>Dernière modification</th>
                <th>Action</th>
              </tr>
            </thead>

            <tbody>
              {reports.map((report) => (
                <tr key={report.filename}>
                  <td>{report.filename}</td>
                  <td>{formatSize(report.size)}</td>
                  <td>{formatDate(report.modified_at)}</td>
                  <td>
                    <button
                      className="reports-view-btn"
                      type="button"
                      onClick={() => handlePreview(report.filename)}
                      disabled={previewLoading}
                    >
                      Voir
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {previewLoading ? (
        <p className="reports-preview-loading">Chargement du contenu...</p>
      ) : selectedReport ? (
        <div className="reports-preview">
          <h3>Contenu du rapport : {selectedReport}</h3>

          {reportRows.length === 0 ? (
            <p>Ce rapport ne contient aucune ligne.</p>
          ) : (
            <div className="reports-table-wrap">
              <table className="reports-table reports-preview-table">
                <thead>
                  <tr>
                    {columns.map((column) => (
                      <th key={column}>{column}</th>
                    ))}
                  </tr>
                </thead>

                <tbody>
                  {reportRows.map((row, index) => (
                    <tr key={index}>
                      {columns.map((column) => (
                        <td key={column}>{row[column] ?? "-"}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      ) : null}

      <div className="reports-preview">
        <h3>Tables Oracle</h3>
        <p>
          Consultation directe des tables Oracle. Les données affichées sont
          chargées depuis Oracle à chaque clic.
        </p>

        <div className="oracle-actions">
          <button
            className="reports-view-btn"
            type="button"
            onClick={() => handleOracleTablePreview("ARCHIVE_ADV_TMP")}
            disabled={oracleLoading}
          >
            ARCHIVE_ADV_TMP
          </button>

          <button
            className="reports-view-btn"
            type="button"
            onClick={() => handleOracleTablePreview("ARCHIVE_REV_TMP")}
            disabled={oracleLoading}
          >
            ARCHIVE_REV_TMP
          </button>

          <button
            className="reports-view-btn"
            type="button"
            onClick={() => handleOracleTablePreview("PIPELINE_TASK_RUN")}
            disabled={oracleLoading}
          >
            PIPELINE_TASK_RUN
          </button>
        </div>
      </div>

      {oracleLoading ? (
        <p className="reports-preview-loading">
          Chargement de la table Oracle...
        </p>
      ) : oracleTable ? (
        <div className="reports-preview">
          <h3>Contenu Oracle : {oracleTable}</h3>

          {oracleRows.length === 0 ? (
            <p>Cette table ne contient aucune ligne.</p>
          ) : (
            <div className="reports-table-wrap">
              <table className="reports-table reports-preview-table">
                <thead>
                  <tr>
                    {oracleColumns.map((column) => (
                      <th key={column}>{column}</th>
                    ))}
                  </tr>
                </thead>

                <tbody>
                  {oracleRows.map((row, index) => (
                    <tr key={index}>
                      {oracleColumns.map((column) => (
                        <td key={column}>{row[column] ?? "-"}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      ) : null}
    </div>
  );
}