"""The rating prompt. Wording is adapted from the team's Data4Good prompt (initial instructions, phase context, nine questions, JSON-only output)."""
import json
import re

from .phases import PHASES, QIDS, QMAX

INITIAL = (
    "You are an AI assistant trained to analyze text communications and understand human emotions and needs. "
    "You will be provided with email and phone call logs of an individual who has contacted a nonprofit that supports "
    "people grieving the death of a loved one.\n\n"
    "Your task is to analyze the provided communication logs and answer the following questions, simulating how a human "
    "might respond to a survey. Please use the rating scales provided and be as objective and consistent as possible. "
    "If the logs say nothing about a question, give the middle rating rather than guessing."
)

QUESTION_TEXT = {
    "q3": 'Social Connectedness (q3): Does this person feel socially connected? (Scale: 0 to 2, where 0 is "Disagree", 1 is "Neither agree nor disagree", and 2 is "Agree")',
    "q5": "Grief Understanding (q5): Does this person understand their grief? (Scale: 0 to 2)",
    "q6": "Hope for the Future (q6): Does this person feel hopeful? (Scale: 0 to 2)",
    "q11": "Loneliness (q11): To what extent does this person express loneliness, isolation or disconnection? (Scale: 0 to 3, reverse coded: strong loneliness is 0, no loneliness is 3)",
    "q12": "Ability to See Possibilities (q12): To what extent does this person express hope or a belief in positive change? (Scale: 0 to 3)",
    "q13": "Faith that Gives Comfort (q13): To what extent does this person express faith that gives them comfort? (Scale: 0 to 3)",
    "q14": "Fear About the Future (q14): To what extent does this person express fear or anxiety about the future? (Scale: 0 to 3, reverse coded: strong fear is 0)",
    "q18": "Sense of Direction (q18): To what extent does this person express purpose, direction or meaning? (Scale: 0 to 3)",
    "q19": "Belief in Each Day's Potential (q19): To what extent does this person express a belief in the potential for positive experiences each day? (Scale: 0 to 3)",
}


def build_prompt(log_text):
    ctx = "\n".join(f"Phase {k}: {t}. {d}" for k, (t, d) in PHASES.items())
    qs = "\n".join(QUESTION_TEXT[q] for q in QIDS)
    example = json.dumps({q: QMAX[q] // 2 for q in QIDS})
    return (f"{INITIAL}\n\nContextual information (phases of the grief journey):\n{ctx}\n\nQuestions:\n{qs}\n\n"
            f"Respond with only one JSON object, with the question ids as keys and the numeric ratings as values, "
            f"for example {example}. No comments.\n\nHere is the log:\n{log_text}")


def parse_ratings(raw):
    """Parse a model reply into {qid: rating}. Missing or out-of-range answers become the middle rating, never an error."""
    out = {q: QMAX[q] / 2 for q in QIDS}
    bad = []
    try:
        m = re.search(r"\{.*\}", raw, re.S)
        data = json.loads(m.group(0)) if m else {}
        if isinstance(data, list) and data:
            data = data[0]
    except Exception:
        data = {}
    for q in QIDS:
        v = data.get(q) if isinstance(data, dict) else None
        try:
            v = float(v)
        except (TypeError, ValueError):
            bad.append(q)
            continue
        if 0 <= v <= QMAX[q]:
            out[q] = v
        else:
            bad.append(q)
    return out, bad
