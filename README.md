# Ce vin est-il bon ?

J'aime boire du bon vin et découvrir les différentes régions viticoles. Cette application prédit, à partir de l'analyse chimique d'un vin, s'il serait noté au moins 7 sur 10.

Projet de rattrapage du cours *Machine Learning in Production*.

## Architecture

```
git push ──> GitHub Actions : tests ──> build + push (Docker Hub) ──> POST /deploy
                                                                          │ ngrok
                                                                          v
DagsHub (données DVC, modèles MLflow)        PC local : webhook.py ──> docker compose
             │                                                            │
             └───── dernière version du modèle, au démarrage ──> application :8000
```

| Fichier | Rôle |
|---|---|
| `train.py` | entraîne un RandomForest, enregistre métriques et nouvelle version du modèle |
| `app.py`, `index.html` | API FastAPI (`/predict`, `/health`) et formulaire |
| `tests/` | tests sans réseau ni secret |
| `Dockerfile`, `docker-compose.yml` | conteneurisation ; ni modèle ni secret dans l'image |
| `.github/workflows/ci.yml` | pipeline CI/CD |
| `webhook.py` | redéploie l'application sur le PC quand la CI l'appelle |

## Données et modèle

Vins rouges et blancs du jeu *Wine Quality* (UCI) : 6 497 lignes, 5 318 après suppression des doublons, dont 19 % de « bons » vins. Les données sont versionnées avec DVC, et chaque entraînement enregistre leur empreinte (`data_md5`).

Version 1 du modèle : accuracy 0,835, F1 0,589, ROC AUC 0,869. Les classes étant déséquilibrées, le F1 et le ROC AUC sont plus parlants que l'accuracy.

## Installation

Il faut Python 3.12, Docker et un accès au dépôt DagsHub.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt dvc
copy .env.example .env      # puis remplir
dvc remote modify --local origin auth basic
dvc remote modify --local origin user <user dagshub>
dvc remote modify --local origin password <token dagshub>
dvc pull
```

## Utilisation

```powershell
pytest                        # tests
python train.py               # nouvelle version du modèle
docker compose up -d --build  # application sur http://127.0.0.1:8000
```

L'application charge le modèle au démarrage. Après un entraînement : `docker compose restart`.

## Déploiement automatique

Sur le PC, dans deux terminaux :

```powershell
python webhook.py
ngrok http 9000 --url <domaine ngrok>
```

Secrets à créer dans GitHub (*Settings > Secrets and variables > Actions*) :

| Secret | Valeur |
|---|---|
| `DOCKERHUB_USERNAME` | utilisateur Docker Hub |
| `DOCKERHUB_TOKEN` | token Read & Write |
| `WEBHOOK_URL` | `https://<domaine ngrok>` |
| `WEBHOOK_TOKEN` | même valeur que dans `.env` |

Chaque push sur `main` teste, construit, publie puis déploie. Sur une pull request, seuls les tests tournent.
