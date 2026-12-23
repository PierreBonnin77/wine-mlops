# Présentation (15 minutes)

## Déroulé

| Durée | Sujet |
|---|---|
| 2 min | L'idée : j'aime boire du bon vin et découvrir les différentes régions viticoles |
| 3 min | Données et modèle : DVC, expériences et versions sur DagsHub |
| 3 min | Architecture, tests et Docker |
| 5 min | Démo : un push jusqu'à l'application mise à jour |
| 2 min | Limites et questions |

## Avant la démo

1. Démarrer Docker Desktop.
2. `python webhook.py`
3. `ngrok http 9000 --url barstool-pendant-iron.ngrok-free.dev`
4. Ouvrir http://127.0.0.1:8000, l'onglet *Actions* de GitHub et DagsHub.

## Démo

1. Faire une prédiction dans l'application.
2. Changer le titre `<h1>` de `index.html`, puis `git commit` et `git push`.
3. Montrer les trois jobs dans *Actions* pendant qu'ils tournent.
4. Recharger l'application : le nouveau titre apparaît.
5. Pour le modèle : `python train.py`, pousser un commit, puis montrer que le numéro de version a changé.

## Limites à citer

- Le modèle ne connaît que l'analyse chimique : ni région, ni cépage, ni millésime.
- F1 de 0,589 : beaucoup de bons vins restent difficiles à reconnaître.
- Le déploiement dépend du PC allumé, avec Docker, le webhook et ngrok lancés.
- La dernière version du modèle est déployée sans contrôle de qualité préalable.
- Les inscriptions DagsHub étant fermées, le dépôt DagsHub est hébergé sur le compte d'un ami.
