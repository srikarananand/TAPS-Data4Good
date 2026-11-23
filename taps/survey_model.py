"""Phase classifier trained on survey answers (mock surveys here)."""
import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .phases import QIDS, QMAX


def features(df_or_dict):
    """Nine answers scaled to 0-1, plus one engineered composite (their mean). The composite is this repo's choice, not the original's."""
    import pandas as pd
    df = df_or_dict if isinstance(df_or_dict, pd.DataFrame) else pd.DataFrame([df_or_dict])
    x = np.column_stack([df[q].astype(float) / QMAX[q] for q in QIDS])
    return np.column_stack([x, x.mean(axis=1)])


def make_rf(seed=0):
    return RandomForestClassifier(n_estimators=300, min_samples_leaf=2, random_state=seed, n_jobs=-1)


def cross_validate(surveys, seed=0):
    """5-fold weighted F1 for the random forest, a logistic regression, and a majority-class baseline."""
    X, y = features(surveys), surveys["phase"].to_numpy()
    cv = StratifiedKFold(5, shuffle=True, random_state=seed)
    models = {"Random forest": make_rf(seed),
              "Logistic regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)),
              "Majority class": DummyClassifier(strategy="most_frequent")}
    out = {}
    for name, m in models.items():
        pred = cross_val_predict(m, X, y, cv=cv)
        out[name] = round(float(f1_score(y, pred, average="weighted")), 3)
    return out


def fit(surveys, seed=0):
    return make_rf(seed).fit(features(surveys), surveys["phase"].to_numpy())
