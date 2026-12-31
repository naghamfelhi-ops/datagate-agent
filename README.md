# DataGate Agent
API REST qui contrôle un fichier CSV avant son entrée dans un pipeline de données. Un agent LLM choisit les contrôles
(valeurs manquantes, doublons, anomalies par Isolation Forest) puis décide : `accept`, `reject` ou `human_review`.

## Documentation
- [Architecture et API](docs/architecture.md)
- [Observabilité](docs/observabilite.md)
- [CI/CD, sécurité et déploiement](docs/devops.md)

## Prérequis
Python 3.11 ou 3.12, Docker Desktop, kind, kubectl et une clé d'API LLM.

## Configuration
Copier `.env.example` vers `.env`, puis renseigner `LLM_API_KEY`, `LLM_BASE_URL` et `LLM_MODEL`.
Le fichier `.env` ne doit jamais être commité.

## Lancement local
    python -m venv .venv
    .venv\Scripts\activate          # Linux/macOS : source .venv/bin/activate
    python -m pip install -r requirements-dev.txt
    python -m pytest
    python -m uvicorn app.main:app --reload --env-file .env

## Docker Compose
    docker compose up --build

| Service | Adresse |
|---|---|
| API (Swagger) | http://localhost:8000/docs |
| Prometheus | http://localhost:9090 |
| Grafana (admin/admin) | http://localhost:3000 |
| Jaeger | http://localhost:16686 |

## Exemple d'appel
    curl -F "file=@docs/example.csv" http://localhost:8000/validate       # PowerShell : curl.exe

## Kubernetes (kind)
    kind create cluster --name datagate
    docker build -t datagate-agent:latest .
    kind load docker-image datagate-agent:latest --name datagate
    kubectl create secret generic datagate-secret --from-env-file=.env
    kubectl apply -f k8s/
    kubectl rollout status deployment/datagate
    kubectl port-forward service/datagate 8000:8000
