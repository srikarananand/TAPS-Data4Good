"""Turn log text into survey-style ratings.

LexiconRater is an offline stand-in that runs without any model, so the pipeline can be tested end to end.
LLMRater sends the real prompt to an OpenAI-compatible chat endpoint (the original project used Azure).
Only the lexicon rater is run in this repository's published results.
"""
import re

import numpy as np

from .phases import QIDS, QMAX
from .prompt import build_prompt, parse_ratings

# (positive cues, negative cues) per question. Deliberately small: it stands in for a model, it is not one.
LEX = {
    "q3": (r"connected|community|peer|mentor|belong|group|seen|events? whenever", r"disconnected|distant|withdraw|shuts? down|unsupported"),
    "q5": (r"understand my grief|coming to terms|learning|feelings are normal|process", r"overwhelmed|confus|don't understand|not sure i understand"),
    "q6": (r"hopeful|look(ing)? forward|better days|excited", r"hopeless|no point|nothing will"),
    "q11": (r"not as alone|not alone|surrounded|people who understand|belong", r"\balone\b|isolated|nobody|no one|numb|disconnected"),
    "q12": (r"possibilit|new goals|opportunit|new chapter|helps? to hear", r"stuck|can't see|no way forward|lost"),
    "q13": (r"faith|pray|church", r"lost my faith"),
    "q14": (r"not afraid|no longer afraid|ready", r"scared|afraid|terrified|worried|worry|dread|nervous"),
    "q18": (r"purpose|plan|goal|direction|volunteer|give back|mentor|helping others", r"lost|don't know what to do|no direction|can't think"),
    "q19": (r"each day|good in it|something to look forward|good again|point", r"get through the day|barely|can't sleep|every day is the same"),
}
_LEX = {q: (re.compile(p, re.I), re.compile(n, re.I)) for q, (p, n) in LEX.items()}


class LexiconRater:
    """Cue present: top or bottom of the scale. No cue: the middle of the scale (the same neutral default the real prompt asks for)."""
    name = "lexicon (offline stand-in)"

    def rate_log(self, text):
        out = {}
        for q in QIDS:
            pos, neg = _LEX[q]
            p, n = bool(pos.search(text)), bool(neg.search(text))
            out[q] = QMAX[q] if p and not n else 0.0 if n and not p else QMAX[q] / 2
        return out

    def rate_window(self, texts):
        """Average the per-log ratings over a window of recent logs."""
        rows = [self.rate_log(t) for t in texts]
        return {q: float(np.mean([r[q] for r in rows])) for q in QIDS}


class LLMRater:
    """OpenAI-compatible chat endpoint. Not run for the published results; tests use a fake client."""
    name = "LLM"

    def __init__(self, client, model="gpt-4o-mini"):
        self.client, self.model = client, model
        self.invalid = 0

    def rate_log(self, text):
        raw = self.client.complete(self.model, build_prompt(text))
        out, bad = parse_ratings(raw)
        self.invalid += len(bad)
        return out

    def rate_window(self, texts):
        return self.rate_log("\n---\n".join(texts))


class ChatClient:
    """Minimal client for any OpenAI-compatible /chat/completions endpoint. Set base_url and key for your provider (Azure OpenAI included)."""

    def __init__(self, base_url, api_key, session=None, timeout=60):
        import requests
        self.url, self.key, self.http, self.timeout = base_url.rstrip("/") + "/chat/completions", api_key, session or requests, timeout

    def complete(self, model, prompt):
        r = self.http.post(self.url, headers={"Authorization": f"Bearer {self.key}"}, timeout=self.timeout,
                           json={"model": model, "temperature": 0, "messages": [{"role": "user", "content": prompt}]})
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]
