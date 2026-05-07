# PFEE remote — plateforme + ML / agents / n8n

Dépôt fusionné : **backend FastAPI PFEE** (PostgreSQL métier, Oracle, auth) + **couche churn** (SQLite, notebook, agents LangGraph) + **front React** (Vite).

Ce dépôt est **autonome** pour un clone Git : données ML, notebook, workflow n8n et dictionnaire sont inclus ; seuls `src/backend/.env` et `src/frontend/.env` restent à créer à partir des `.env.example` (non versionnés).

### Fichiers présents pour le ML / automatisation

| Élément | Emplacement |
|--------|-------------|
| Dataset fusionné | `merged_dataset_inner.csv` (racine) |
| Dictionnaire colonnes | `data/DATA_DICTIONARY.txt` |
| Export notebook (exemple) | `data/clients_segmented.csv` |
| Notebook | `notebooks/ml_clustering.ipynb` |
| Workflow n8n | `n8n/workflow_daily_email.json` + `n8n/README.md` |

Tests unitaires (optionnel) : à la racine, avec dépendances installées depuis `src/backend/requirements.txt` :

```powershell
cd <racine-du-depot>
pytest -q
```

## Chaîne ML (identique au monolithe `zeinebMLfinal`)

| Étape | Fichier / action |
|--------|------------------|
| Dataset fusionné | `merged_dataset_inner.csv` à la **racine** de ce dépôt |
| Notebook | `notebooks/ml_clustering.ipynb` — exécuter jusqu’à la **section 12** |
| Export | `data/clients_segmented.csv` (créé par le notebook) |
| Import BDD churn | `cd src/backend` puis `python scripts/import_segmented.py` |
| API | Même serveur que PFEE : préfixe `CHURN_API_PREFIX` (défaut `/api/v1`) |
| Front | Menu « Résultats du machine learning » → `/app/pfe` |

Pipeline optionnel **sans** notebook : `python scripts/run_batch.py --fit` utilise par défaut **`merged_dataset_inner.csv`** à la racine du dépôt (`DATA_CSV_PATH` dans `.env` si tu veux un autre fichier).

## Démarrage rapide

- Backend : `src/backend` — voir `src/backend/.env.example` et `COMMENT_TESTER.txt`.
- Front : `src/frontend` — `VITE_API_BASE_URL` et `VITE_PFE_API_URL` = URL du FastAPI (ex. `http://127.0.0.1:8000`).

## n8n

Importer `n8n/workflow_daily_email.json` et définir `PFE_API_URL`, `PFE_DASHBOARD_URL`, `PFE_REPORT_EMAIL` (détails : `n8n/README.md`).

---

Le template Vite d’origine a été remplacé par cette fiche projet ; la config ESLint/React reste dans `src/frontend`.
