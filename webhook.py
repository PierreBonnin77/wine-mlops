"""Webhook local, exposé par ngrok : la CI l'appelle pour redéployer l'application.

Lancement : python webhook.py
"""

import os
import secrets
import subprocess
import threading
from pathlib import Path

import uvicorn
from dotenv import load_dotenv
from fastapi import BackgroundTasks, FastAPI, Header, HTTPException

PROJECT = Path(__file__).parent
PORT = 9000
lock = threading.Lock()  # un seul déploiement à la fois


def deploy():
    """Récupère la dernière image ; au redémarrage, l'app charge le dernier modèle."""
    with lock:
        for command in (["pull"], ["up", "-d", "--no-build", "--force-recreate"]):
            subprocess.run(["docker", "compose", *command], cwd=PROJECT, check=True)
        print("Déploiement terminé : http://127.0.0.1:8000", flush=True)


def create_webhook(token, deploy=deploy):
    if not token:
        raise ValueError("WEBHOOK_TOKEN est vide : remplir le fichier .env")
    app = FastAPI()

    @app.post("/deploy", status_code=202)
    def receive(tasks: BackgroundTasks, x_token: str = Header("")):
        if not secrets.compare_digest(x_token.encode(), token.encode()):
            raise HTTPException(401, "Token invalide")
        tasks.add_task(deploy)  # réponse immédiate, la CI n'attend pas Docker
        return {"status": "déploiement lancé"}

    return app


if __name__ == "__main__":
    load_dotenv(PROJECT / ".env")
    uvicorn.run(create_webhook(os.getenv("WEBHOOK_TOKEN")), host="127.0.0.1", port=PORT)
