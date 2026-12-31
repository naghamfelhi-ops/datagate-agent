# DataGate Agent
API REST qui contrôle un fichier CSV avant son entrée dans un pipeline de données.

## Fonctionnement
1. Le LLM choisit les contrôles à partir du nombre de lignes et des types de colonnes.
2. Les contrôles s'exécutent en Python : valeurs manquantes, doublons, anomalies (Isolation Forest).
3. Le LLM décide : `accept`, `reject` ou `human_review`.

## API
| Route | Rôle |
|---|---|
| `POST /validate` | Contrôle un CSV (champ `file`, 5 000 000 octets maximum) |
| `GET /health` | État du service |
| `GET /metrics/` | Métriques Prometheus |

Codes d'erreur de `/validate` : 400 (CSV invalide ou vide), 413 (fichier trop volumineux), 422 (fichier absent).

## Tests et qualité
    pytest --cov=app --cov-fail-under=70
    flake8 app tests
    bandit -r app

## Confidentialité et limites
- Les noms et types de colonnes, ainsi que les statistiques des contrôles, sont envoyés au LLM externe configuré.
- `/validate` et `/metrics/` n'ont pas d'authentification : ne pas les exposer publiquement.
- Le LLM peut écarter un contrôle : la décision `accept` ne garantit pas que tous ont été exécutés.

## Lancement local
    python -m venv .venv && source .venv/bin/activate   # Windows : .venv\Scripts\activate
    pip install -r requirements-dev.txt
    pytest
    uvicorn app.main:app --reload

## Docker Compose
    cp .env.example .env      # puis renseigner la clé, l'URL et le modèle
    docker compose up --build
API : http://localhost:8000/docs · Prometheus : :9090 · Grafana : :3000 (admin/admin) · Jaeger : :16686

## Exemple d'appel
    curl -F "file=@docs/example.csv" http://localhost:8000/validate

Sans variables LLM, tous les contrôles sont exécutés et la décision est `human_review`.

## Kubernetes (kind)
    kind create cluster --name datagate
    docker build -t datagate-agent:latest .
    kind load docker-image datagate-agent:latest --name datagate
    kubectl create secret generic datagate-secret --from-env-file=.env
    kubectl apply -f k8s/
    kubectl port-forward service/datagate 8000:8000