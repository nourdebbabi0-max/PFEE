# Twilio (SMS / WhatsApp via Twilio)

Pour envoyer via **Twilio** plutot que **Meta Cloud API**, reproduire la boucle du workflow `workflow_whatsapp_at_risk.json` : **HTTP GET** `clients/at-risk`, puis pour chaque `msisdn` un **POST** Twilio (`api.twilio.com`) avec `From=whatsapp:+...` et `To=whatsapp:+<indicatif><numero>`.

Credentials : **jamais** dans le depot ; variables d’environnement ou credentials n8n.

Details WhatsApp Meta : **`WHATSAPP.md`**.
