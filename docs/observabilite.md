# Observabilité
## Trois signaux
- **Métriques** (`/metrics/`) : `http_requests_total` (counter), `http_request_duration_seconds` (histogram),
  `datagate_decisions_total` (counter).
- **Logs** : JSON avec horodatage, niveau (INFO, ERROR) et message, sur la sortie standard.
- **Traces** : spans `agent.choose_tools`, `tool.*` et `agent.decide`, visibles dans Jaeger (avec Docker Compose).

## SLI et SLO (objectifs visés, non mesurés)
| SLI | SLO |
|---|---|
| Part des requêtes sans erreur 5xx | au moins 99 % sur 30 jours |
| Latence p95 de `/validate` | moins de 5 s |

## Alertes et dashboard
`monitoring/alerts.yml` définit deux alertes sur les symptômes (erreurs, latence), maintenues 10 minutes (`for`).
Elles sont visibles dans Prometheus, onglet Alerts ; aucune notification n'est envoyée (pas d'Alertmanager).
Le dashboard Grafana « DataGate Agent » est chargé automatiquement.
