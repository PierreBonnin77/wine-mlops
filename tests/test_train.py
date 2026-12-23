import numpy as np
import pandas as pd

from train import load_data, train_model


def make_wines(n=200):
    rng = np.random.default_rng(0)
    alcohol = rng.uniform(8, 14, n)
    return pd.DataFrame(
        {
            "alcohol": alcohol,
            "pH": rng.uniform(2.8, 3.8, n),
            "quality": np.where(alcohol > 12, 7, 5),
        }
    )


def test_load_data_removes_duplicates_and_labels_good_wines(tmp_path):
    path = tmp_path / "wine.csv"
    pd.DataFrame(
        {"alcohol": [9.0, 9.0, 12.0, 13.0], "quality": [6, 6, 7, 8]}
    ).to_csv(path, index=False)

    X, y = load_data(path)

    assert list(X.columns) == ["alcohol"]
    assert list(y) == [0, 1, 1]


def test_train_model_learns_and_reports_metrics():
    wines = make_wines()
    X, y = wines.drop(columns="quality"), (wines["quality"] >= 7).astype(int)

    model, metrics = train_model(X, y)

    assert set(metrics) == {"accuracy", "f1", "roc_auc"}
    assert metrics["roc_auc"] > 0.9
    assert model.predict(pd.DataFrame({"alcohol": [13.5], "pH": [3.2]}))[0] == 1
