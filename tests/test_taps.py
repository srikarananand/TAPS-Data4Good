import json
import re

import pytest

from taps import mockdata as M, pipeline as P, survey_model as S
from taps.phases import PHASES, QIDS, QMAX
from taps.prompt import build_prompt, parse_ratings
from taps.raters import LLMRater, LexiconRater


def test_nine_questions_and_six_phases():
    assert len(QIDS) == 9 and set(PHASES) == {1, 2, 3, 4, 5, 6}
    assert QMAX["q3"] == 2 and QMAX["q11"] == 3


def test_prompt_lists_every_question_and_phase():
    p = build_prompt("hello")
    assert all(f"({q})" in p for q in QIDS)
    assert all(f"Phase {k}:" in p for k in PHASES) and p.endswith("hello")


def test_parse_ratings_is_forgiving():
    ok, bad = parse_ratings('{"q3": 1, "q5": 2, "q6": 0, "q11": 3, "q12": 1, "q13": 0, "q14": 2, "q18": 3, "q19": 1}')
    assert bad == [] and ok["q11"] == 3
    out, bad = parse_ratings('[{"q3": 5, "q5": "x"}]')      # out of range and non-numeric
    assert set(bad) >= {"q3", "q5"} and out["q3"] == QMAX["q3"] / 2
    out, bad = parse_ratings("not json at all")
    assert len(bad) == 9 and all(out[q] == QMAX[q] / 2 for q in QIDS)


def test_llm_rater_uses_client_and_counts_invalid():
    class Fake:
        def complete(self, model, prompt):
            assert "Here is the log" in prompt
            return '{"q3": 2, "q5": 9}'
    r = LLMRater(Fake())
    out = r.rate_log("text")
    assert out["q3"] == 2 and r.invalid >= 1


def test_mock_data_is_deterministic_and_in_range():
    a, b = M.mock_surveys(200, seed=5), M.mock_surveys(200, seed=5)
    assert a.equals(b)
    assert all(a[q].between(0, QMAX[q]).all() for q in QIDS) and a.phase.between(1, 6).all()
    logs = M.mock_survivors(20, seed=3)
    assert logs.true_phase.between(1, 6).all() and logs.groupby("survivor_id").size().between(6, 12).all()


def test_mock_text_has_no_personal_identifiers():
    texts = [t for v in M.EMOTIONAL.values() for t in v] + M.ADMIN + [p[2] for p in M.PERSONA]
    for t in texts:
        assert not re.search(r"\d{3}[-. ]\d{3,4}|@|https?://", t)
    assert not re.search(r"\b[A-Z][a-z]+ [A-Z][a-z]+\b", " ".join(M.ADMIN))   # no "First Last" names in admin lines


def test_lexicon_is_neutral_without_cues_and_directional_with_them():
    r = LexiconRater()
    neutral = r.rate_log("Please send the registration form again.")
    assert all(neutral[q] == QMAX[q] / 2 for q in QIDS)
    low, high = r.rate_log("I feel so alone and scared."), r.rate_log("I feel hopeful and not alone, I have a plan.")
    assert low["q11"] < high["q11"] and low["q14"] < high["q14"]


def test_journey_has_one_row_per_log_and_split_is_survivor_disjoint():
    surveys = M.mock_surveys(600, seed=0)
    model = S.fit(surveys)
    logs = M.mock_survivors(30, seed=4)
    j = P.classify_journey(logs, LexiconRater(), model, window=3)
    assert len(j) == len(logs) and j.pred_phase.between(1, 6).all()
    tr, te = P.split_survivors(j, 0.3)
    assert set(tr.survivor_id).isdisjoint(set(te.survivor_id)) and len(te) > 0


def test_score_error_direction():
    import pandas as pd
    j = pd.DataFrame({"true_phase": [2, 2, 3, 4], "pred_phase": [2, 3, 3, 3]})
    s = P.score(j)
    assert s["accuracy"] == 0.5 and s["errors"] == 2 and s["errors_too_high_share"] == 0.5


def test_published_results_beat_the_baseline_and_label_reported_numbers():
    res = json.load(open("outputs/results.json"))
    h = res["held_out_survivors"]
    assert h["log_trained"]["accuracy"] > h["majority_baseline"]["accuracy"]
    assert res["reported"]["source"].endswith("(real data; private)")
