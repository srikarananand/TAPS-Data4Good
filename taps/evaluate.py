"""Run every experiment on mock data and write outputs/results.json.

    python -m taps.evaluate
"""
import json
from pathlib import Path

from . import mockdata as M, pipeline as P, survey_model as S
from .raters import LexiconRater

ROOT = Path(__file__).resolve().parent.parent
# Reported in the team's Data4Good deck on REAL data, which cannot be shared. Not reproducible here.
REPORTED = {
    "survey_weighted_f1": 0.94,
    "real_log_sample": {"logs": 30, "correct": 19, "accuracy": 0.633, "misses": 11, "misses_one_phase_off": 7,
                        "of_which_too_high": 5, "of_which_too_low": 2},
    "real_rows": {"example_surveys": 50, "test_surveys": 2950, "logs": 24707},
    "source": "Data4Good team poster (real data; private)",
}


def run():
    surveys = M.mock_surveys(3000, seed=0)
    model = S.fit(surveys, seed=0)
    rater = LexiconRater()
    logs = M.mock_survivors(400, signal=0.6, leak=0.15, seed=1)
    j = P.classify_journey(logs, rater, model, window=3)
    res = {
        "data": {"mock_surveys": len(surveys), "mock_survivors": int(logs.survivor_id.nunique()), "mock_log_entries": len(logs),
                 "admin_share_actual": round(float(logs.text.isin(M.ADMIN).mean()), 3)},
        "survey_cv": S.cross_validate(surveys),
        "logs": P.score(j), "majority_baseline": P.majority_baseline(j), "confusion": P.confusion(j),
        "rater": rater.name, "window": 3,
    }
    tr, te = P.split_survivors(j)
    rf_logs = P.fit_on_logs(tr)
    te_a = te.assign(pred_phase=rf_logs.predict(S.features(te)))
    te_t = te.assign(pred_phase=P.fit_text_reference(tr).predict(te["window_text"]))
    te_s = te.assign(pred_phase=model.predict(S.features(te)))
    res["held_out_survivors"] = {
        "n_survivors_test": int(te.survivor_id.nunique()),
        "survey_trained": P.score(te_s), "log_trained": P.score(te_a), "text_reference": P.score(te_t),
        "majority_baseline": P.majority_baseline(te), "confusion_log_trained": P.confusion(te_a)}
    res["signal_sweep"] = []
    for sig in (0.2, 0.4, 0.6, 0.8, 1.0):
        jj = P.classify_journey(M.mock_survivors(300, signal=sig, leak=0.15, seed=2), rater, model, 3)
        res["signal_sweep"].append({"signal": sig,
                                    "survey_trained": P.score(jj),
                                    "log_trained": P.score(jj.assign(pred_phase=rf_logs.predict(S.features(jj))))})
    pj = P.classify_journey(M.persona_logs(), rater, model, 3)
    pj["pred_log_trained"] = rf_logs.predict(S.features(pj))
    res["persona"] = pj[["date", "idx", "pred_phase", "pred_log_trained", "true_phase"]].to_dict("records")
    res["reported"] = REPORTED
    out = ROOT / "outputs"
    out.mkdir(exist_ok=True)
    (out / "results.json").write_text(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    r = run()
    print(json.dumps({k: r[k] for k in ("data", "survey_cv", "logs", "majority_baseline")}, indent=1))
    print("held out:", {k: (v["accuracy"], v["within_one"]) for k, v in r["held_out_survivors"].items() if isinstance(v, dict)})
    print("signal sweep:", [(s["signal"], s["survey_trained"]["accuracy"], s["log_trained"]["accuracy"]) for s in r["signal_sweep"]])
    print("persona:", [(p["true_phase"], p["pred_phase"], p["pred_log_trained"]) for p in r["persona"]])
