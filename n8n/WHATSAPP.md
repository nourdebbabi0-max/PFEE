# WhatsApp — envoi aux clients a risque (n8n)

Le workflow **`workflow_whatsapp_at_risk.json`** envoie, pour chaque ligne retournee par `GET /api/v1/clients/at-risk`, un message **WhatsApp** via l’**API Cloud Meta** (WhatsApp Business).

Dans le nœud **Code**, n8n n’expose pas `process` : les variables viennent de **`$env`** (ex. `$env.PFE_WHATSAPP_MAX_PER_RUN`), comme dans le JSON du dépôt.

## Obligations Meta (indispensable)

1. **Compte Meta Business** + **application** + **numero WhatsApp Business** provisionne.
2. Les **premiers messages** a des clients (hors fenetre 24 h) passent par un **modele (template)** **approuve** par Meta. Creer et valider un template dans Business Manager (ex. `risk_alert_fr`, langue `fr`) avant utilisation.
3. Le champ API `to` attend le numero en **chiffres internationaux sans +** (ex. Tunisie `216XXXXXXXX`). Le `msisdn` en base doit suivre ce format (sinon adapter le nœud Code dans n8n).

## Variables d’environnement (ex. `n8n/stack.env`)

Secrets **jamais** dans Git — uniquement dans `stack.env` local.

| Variable | Exemple | Role |
|----------|---------|------|
| `PFE_API_URL` | `http://host.docker.internal:8010` | API FastAPI (GET at-risk). |
| `PFE_AT_RISK_TIER` | `high` | Filtre `tier`. |
| `PFE_AT_RISK_PAGE_SIZE` | `50` | Max lignes recuperees. |
| `PFE_WHATSAPP_MAX_PER_RUN` | `50` | Plafond d’**envois** par execution. |
| `WHATSAPP_CLOUD_API_TOKEN` | *(token Meta)* | Bearer. |
| `WHATSAPP_PHONE_NUMBER_ID` | *(ID numero envoi)* | Segment URL Graph API. |
| `WHATSAPP_GRAPH_VERSION` | `v21.0` | Optionnel. |
| `WHATSAPP_TEMPLATE_NAME` | `hello_world` ou ton template | **Approuve** chez Meta. |
| `WHATSAPP_TEMPLATE_LANG` | `fr` | Code langue du template. |
| `WHATSAPP_TEMPLATE_BODY_PARAMS` | `Alice|alerte` | Optionnel : variables corps du template, separees par `|`. |

## Import dans n8n

1. Importer `workflow_whatsapp_at_risk.json`.
2. Renseigner les variables (Docker : `stack.env` + `docker compose up`).
3. **Desactiver** le workflow tant que tokens / templates ne sont pas valides ; tester avec **Execute Workflow** sur un numero de test Meta autorise.
4. Ajuster le **cron** (defaut **10:00**) dans le nœud Schedule.

## Conformite

- **Opt-in** et regles Meta + droit local.
- Ne pas monter `PFE_WHATSAPP_MAX_PER_RUN` sans politique interne (quota, couts).

## Alternative Twilio

Voir **`TWILIO.md`** ; meme principe boucle `at-risk`, nœud Twilio ou HTTP vers `api.twilio.com`.
