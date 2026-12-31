# Architecture et API
```mermaid
flowchart LR
  C[Client] -->|CSV| A[API FastAPI] --> G[Agent]
  G <-->|profil et résultats| L[LLM]
  G --> T[Contrôles] --> G
  G -->|décision| A
  A --> P[Prometheus] --> F[Grafana]
  A --> J[Jaeger]
```
| Fichier | Rôle |
|---|---|
| `app/main.py` | Routes, taille maximale (5 Mo), métriques |
| `app/agent.py` | Choix des outils et décision |
| `app/tools.py` | Trois contrôles de qualité |
| `app/observability.py` | Logs JSON et tracing |

## Routes
| Route | Réponses |
|---|---|
| `GET /health` | 200 |
| `POST /validate` (champ `file`) | 200, 400 (CSV invalide ou vide), 413 (trop gros), 422 (champ absent) |
| `GET /metrics/` | métriques Prometheus |

## Choix et limites
- Seuls le profil (nombre de lignes, noms et types de colonnes) et les statistiques sont envoyés au LLM, pas les lignes.
- Si le LLM échoue, la décision est `human_review` : un fichier n'est jamais accepté par défaut.
- Les réponses d'un LLM peuvent varier, même avec `temperature: 0`.
- Les anomalies demandent au moins 10 lignes numériques complètes.
- `human_review` est un statut retourné : il n'y a pas d'interface de validation.
- L'API n'a pas d'authentification.
