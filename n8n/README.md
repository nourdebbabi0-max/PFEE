# n8n — PFEE remote

## Démarrage Docker (recommandé)

Depuis le dossier `n8n/` :

```powershell
cd n8n
copy stack.env.example stack.env
# Éditer stack.env : PFE_API_URL, puis cles WhatsApp si tu utilises workflow_whatsapp_at_risk.json
docker compose up -d
```

UI : **http://localhost:5678**

Importer les JSON voulus (rapport quotidien, **WhatsApp clients a risque**, optionnel digest interne). Les variables du `stack.env` sont injectées dans le conteneur.

Arrêt : `docker compose down` (donnees n8n dans le volume `n8n_data`).

**Erreur « accès aux variables d’environnement refusé »** dans un nœud : depuis n8n récent, `$env` est bloqué par défaut. Le `docker-compose.yml` du dépôt définit `N8N_BLOCK_ENV_ACCESS_IN_NODE=false` pour autoriser `{{$env.PFE_API_URL}}`, etc. Après modification : `docker compose up -d` (recréer le conteneur si besoin).

---

## Prérequis côté API

- Backend PFEE demarre ; donnees churn : `python scripts/import_segmented.py` depuis `src/backend`.
- Smoke test : `GET /api/v1/health` (depuis le navigateur ou un node HTTP n8n vers `{{$env.PFE_API_URL}}/api/v1/health`).
- **GET** `/api/v1/clients/at-risk` : pas de cle. **POST** `run-agents` / `actions` : cle si `CHURN_API_KEY` definie.

## Docker — joindre l’API sur l’hôte

`PFE_API_URL=http://host.docker.internal:PORT` (compose inclut `extra_hosts`). Sous Linux pur : passerelle Docker ou `--add-host=host.docker.internal:host-gateway`.

---

## Workflow principal — `workflow_whatsapp_at_risk.json`

Envoie un **WhatsApp** (API **Meta Cloud**) vers le **numero** de chaque client listé en **at-risk** (un message par client, limite `PFE_WHATSAPP_MAX_PER_RUN`). **Template WhatsApp approuve obligatoire** pour les prises de contact hors session 24 h.

**Documentation obligatoire : `WHATSAPP.md`** (tokens, `WHATSAPP_PHONE_NUMBER_ID`, template, format `msisdn`, conformite).

- Cron par defaut : **10:00** (timezone `Africa/Tunis`).

---

## Workflow — `workflow_daily_email.json`

E-mail **interne** : synthese `GET /api/v1/metrics/summary` (08:30). Variables : `PFE_API_URL`, `PFE_DASHBOARD_URL`, `PFE_REPORT_EMAIL`. SMTP sur le nœud envoi.

---

## Workflow optionnel — `workflow_at_risk_digest.json`

E-mail **interne** avec **tableau** des clients a risque (pas WhatsApp). Desactive-le si tu n’en as plus besoin.

---

## Import et tests

1. **Import from File** → choisir le JSON.
2. Variables dans `stack.env` (ou UI n8n).
3. WhatsApp : lire `WHATSAPP.md` ; **ne pas activer** le workflow sans compte Meta + template valide ; tester sur numero autorise.
4. E-mails : configurer **SMTP** sur les nœuds concernes.
