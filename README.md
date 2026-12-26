# DataGate Agent
API REST qui contrôle un fichier CSV avant son entrée dans un pipeline de données.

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
