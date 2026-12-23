"""API de prédiction : charge la dernière version du modèle au démarrage."""

from contextlib import asynccontextmanager
from pathlib import Path

import mlflow
import pandas as pd
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel, NonNegativeFloat

MODEL_NAME = "wine-quality"
PAGE = Path(__file__).with_name("index.html")


class Wine(BaseModel):
    fixed_acidity: NonNegativeFloat
    volatile_acidity: NonNegativeFloat
    citric_acid: NonNegativeFloat
    residual_sugar: NonNegativeFloat
    chlorides: NonNegativeFloat
    free_sulfur_dioxide: NonNegativeFloat
    total_sulfur_dioxide: NonNegativeFloat
    density: NonNegativeFloat
    pH: NonNegativeFloat
    sulphates: NonNegativeFloat
    alcohol: NonNegativeFloat


def load_latest_model():
    load_dotenv()
    versions = mlflow.MlflowClient().search_model_versions(f"name='{MODEL_NAME}'")
    latest = max(versions, key=lambda v: int(v.version)).version
    return mlflow.sklearn.load_model(f"models:/{MODEL_NAME}/{latest}"), latest


def create_app(load_model=load_latest_model):
    state = {}

    @asynccontextmanager
    async def lifespan(app):
        state["model"], state["version"] = load_model()
        yield

    app = FastAPI(title="Wine quality", lifespan=lifespan)

    @app.get("/")
    def home():
        return FileResponse(PAGE)

    @app.get("/health")
    def health():
        return {"status": "ok", "model_version": state["version"]}

    @app.post("/predict")
    def predict(wine: Wine):
        columns = {k.replace("_", " "): [v] for k, v in wine.model_dump().items()}
        probability = float(state["model"].predict_proba(pd.DataFrame(columns))[0][1])
        return {
            "good": probability >= 0.5,
            "probability": round(probability, 3),
            "model_version": state["version"],
        }

    return app


app = create_app()
