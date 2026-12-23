"""Entraîne le modèle et l'enregistre dans le registre MLflow (DagsHub)."""

import mlflow
import pandas as pd
import yaml
from dotenv import load_dotenv
from mlflow.models import infer_signature
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
from sklearn.model_selection import train_test_split

DATA_PATH = "data/wine.csv"
MODEL_NAME = "wine-quality"
GOOD_QUALITY = 7  # un vin noté 7 ou plus est considéré comme « bon »
PARAMS = {"n_estimators": 200, "class_weight": "balanced", "random_state": 42}


def load_data(path=DATA_PATH):
    wines = pd.read_csv(path).drop_duplicates()
    X = wines.drop(columns="quality")
    y = (wines["quality"] >= GOOD_QUALITY).astype(int)
    return X, y


def train_model(X, y):
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42
    )
    model = RandomForestClassifier(**PARAMS).fit(X_train, y_train)
    predicted = model.predict(X_test)
    metrics = {
        "accuracy": accuracy_score(y_test, predicted),
        "f1": f1_score(y_test, predicted),
        "roc_auc": roc_auc_score(y_test, model.predict_proba(X_test)[:, 1]),
    }
    return model, metrics


def data_version():
    """Empreinte DVC des données, pour relier chaque modèle à ses données."""
    with open(f"{DATA_PATH}.dvc", encoding="utf-8") as file:
        return yaml.safe_load(file)["outs"][0]["md5"]


def main():
    load_dotenv()  # MLFLOW_TRACKING_URI, USERNAME et PASSWORD
    X, y = load_data()
    model, metrics = train_model(X, y)

    mlflow.set_experiment(MODEL_NAME)
    with mlflow.start_run():
        mlflow.log_params(PARAMS)
        mlflow.log_metrics(metrics)
        mlflow.set_tag("data_md5", data_version())
        mlflow.sklearn.log_model(
            model,
            "model",
            signature=infer_signature(X, model.predict(X)),
            registered_model_name=MODEL_NAME,
        )
    print({name: round(value, 3) for name, value in metrics.items()})



if __name__ == "__main__":
    main()
