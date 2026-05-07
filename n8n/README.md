# n8n — rapport quotidien (PFEE remote)

Workflow identique au monolithe `zeinebMLfinal/n8n/workflow_daily_email.json`, adapté à une API **unifiée** : les métriques churn sont sur le **même** hôte que le backend PFEE (ex. `http://127.0.0.1:8000`).

## Import

1. n8n → **Workflows** → importer `workflow_daily_email.json`.
2. Définir les variables d’environnement n8n (sans slash final sur l’URL de base) :

| Variable | Exemple | Rôle |
|----------|---------|------|
| `PFE_API_URL` | `http://127.0.0.1:8000` | Base URL FastAPI ; le workflow appelle `GET {PFE_API_URL}/api/v1/metrics/summary`. |
| `PFE_DASHBOARD_URL` | `http://localhost:8501` | Lien dans l’e-mail (Streamlit ou autre ; peut rester vide si non utilisé). |
| `PFE_REPORT_EMAIL` | `toi@example.com` | Destinataire du rapport. |

3. Configurer le nœud **Send_Email** (SMTP / credentials n8n) selon ton instance.

Le déclencheur est paramétré sur **08:30** chaque jour (cron dans le JSON).
