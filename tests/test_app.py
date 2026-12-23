"""Tests de l'API avec un faux modèle : ni réseau ni secret."""

import numpy as np
import pytest
from fastapi.testclient import TestClient

from app import create_app

WINE = {
    "fixed_acidity": 7.4,
    "volatile_acidity": 0.7,
    "citric_acid": 0.0,
    "residual_sugar": 1.9,
    "chlorides": 0.076,
    "free_sulfur_dioxide": 11,
    "total_sulfur_dioxide": 34,
    "density": 0.9978,
    "pH": 3.51,
    "sulphates": 0.56,
    "alcohol": 9.4,
}


class FakeModel:
    def predict_proba(self, X):
        # Mêmes noms et même ordre de colonnes qu'à l'entraînement
        assert list(X.columns) == [name.replace("_", " ") for name in WINE]
        return np.array([[0.2, 0.8]])


@pytest.fixture
def client():
    with TestClient(create_app(lambda: (FakeModel(), "3"))) as client:
        yield client


def test_health_gives_model_version(client):
    assert client.get("/health").json() == {"status": "ok", "model_version": "3"}


def test_predict_good_wine(client):
    response = client.post("/predict", json=WINE)

    assert response.json() == {"good": True, "probability": 0.8, "model_version": "3"}


def test_predict_rejects_missing_value(client):
    wine = {name: value for name, value in WINE.items() if name != "alcohol"}

    assert client.post("/predict", json=wine).status_code == 422


def test_predict_rejects_negative_value(client):
    assert client.post("/predict", json=WINE | {"alcohol": -1}).status_code == 422


def test_home_page_has_a_field_for_every_value(client):
    page = client.get("/").text

    assert all(f'name="{name}"' in page for name in WINE)
