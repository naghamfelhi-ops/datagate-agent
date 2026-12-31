# CI/CD, sécurité et déploiement
## Gestion de version
Une issue et une branche courte par tâche, Pull Request vers `main`, commits `feat:`, `fix:`, `docs:`.

## Pipeline (.github/workflows/ci-cd.yml)
1. **secrets-scan** : Gitleaks.
2. **test-sast** : flake8, pytest (couverture minimale 70 %), Bandit.
3. **deploy-dast** : image Docker, cluster kind temporaire, déploiement, scan OWASP ZAP, publication sur Docker Hub
   (branche `main` uniquement).

Secrets GitHub requis : `DOCKERHUB_USERNAME`, `DOCKERHUB_TOKEN`. Les rapports sont dans les artefacts du run.
Dependabot propose chaque semaine les mises à jour de dépendances.

## Sécurité
Clé API dans un Secret Kubernetes, `.env` ignoré par Git, conteneur sans utilisateur root, fichiers limités à 5 Mo.

## Kubernetes
Deployment à 2 réplicas, Service, readiness et liveness sur `/health`, limites CPU et mémoire.
Stratégie **rolling update** (`maxSurge: 1`, `maxUnavailable: 0`) : mise à jour sans interruption visée.
Retour arrière : `kubectl rollout undo deployment/datagate`.
Blue/Green et Canary ne sont pas utilisés : plus coûteux ou nécessitant des outils en plus pour ce petit service.
