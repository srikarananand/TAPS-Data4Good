"""Logs -> survey-style ratings -> phase, over time."""
import numpy as np
import pandas as pd
from sklearn.metrics import f1_score

from .phases import QIDS
from .survey_model import features


def classify_journey(logs, rater, model, window=3):
    """For each survivor and each log entry, rate the last `window` entries and predict the phase at that point."""
    rows = []
    for sid, g in logs.sort_values(["survivor_id", "date"]).groupby("survivor_id", sort=False):
        texts = g["text"].tolist()
        for i in range(len(g)):
            win = texts[max(0, i - window + 1): i + 1]
            r = rater.rate_window(win)
            rows.append({"survivor_id": sid, "date": g["date"].iloc[i], "idx": i, "window_text": " ".join(win), **{q: r[q] for q in QIDS}})
    out = pd.DataFrame(rows)
    out["pred_phase"] = model.predict(features(out)) if len(out) else []
    out["true_phase"] = logs.sort_values(["survivor_id", "date"]).groupby("survivor_id", sort=False)["true_phase"].apply(list).explode().to_numpy()
    out["true_phase"] = out["true_phase"].astype(int)
    return out


def score(j):
    """Accuracy, within-one-phase rate, weighted F1 and error direction for a classified journey table."""
    d = (j["pred_phase"] - j["true_phase"]).to_numpy()
    wrong = d != 0
    return {
        "n": int(len(j)),
        "accuracy": round(float((d == 0).mean()), 3),
        "within_one": round(float((np.abs(d) <= 1).mean()), 3),
        "weighted_f1": round(float(f1_score(j["true_phase"], j["pred_phase"], average="weighted", zero_division=0)), 3),
        "errors": int(wrong.sum()),
        "errors_too_high_share": round(float((d[wrong] > 0).mean()), 3) if wrong.any() else None,
        "errors_too_low_share": round(float((d[wrong] < 0).mean()), 3) if wrong.any() else None,
    }


def confusion(j):
    m = np.zeros((6, 6), dtype=int)
    for t, p in zip(j["true_phase"], j["pred_phase"]):
        m[t - 1, p - 1] += 1
    return m.tolist()


def majority_baseline(j):
    top = int(j["true_phase"].mode().iloc[0])
    d = j["true_phase"] - top
    return {"phase": top, "accuracy": round(float((d == 0).mean()), 3), "within_one": round(float((d.abs() <= 1).mean()), 3)}


def split_survivors(j, test_share=0.3, seed=0):
    """Survivor-disjoint split: no person appears in both train and test."""
    ids = sorted(j["survivor_id"].unique())
    rng = np.random.default_rng(seed)
    test = set(rng.choice(ids, size=int(len(ids) * test_share), replace=False))
    m = j["survivor_id"].isin(test)
    return j[~m].reset_index(drop=True), j[m].reset_index(drop=True)


def fit_on_logs(train, seed=0):
    """Random forest trained on rater outputs of logs with known phases (needs labelled logs, which the real project did not have)."""
    from .survey_model import make_rf
    return make_rf(seed).fit(features(train), train["true_phase"].to_numpy())


def fit_text_reference(train, seed=0):
    """Reference only: a TF-IDF logistic regression on raw window text. Shows how much phase signal the mock text holds."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    return make_pipeline(TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True),
                         LogisticRegression(max_iter=3000, C=3.0)).fit(train["window_text"], train["true_phase"])
