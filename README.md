# TAPS journey mapping: a mock-data rebuild

> **Mock data only.** The original project used real survivor surveys and case logs from TAPS, a national nonprofit for people grieving a military or veteran loved one. Those records contain personal information and cannot be shared. Every survey answer, log entry and survivor in this repository is synthetic. Numbers from the real data are quoted from our poster and cannot be reproduced here.

**Where this started:** the Purdue Data4Good Datathon, where our team (BESH Consulting: Bennett Frohock, Edgar Castillo, Srikaran Anand and Josias Hernandez Perez, M.S. Business Analytics and Data Science at Oklahoma State University) built an LLM-based journey-mapping pipeline for TAPS and won the national championship. This repository rebuilds the design so it can be run and tested without personal data.

**Report:** `docs/index.html` (enable GitHub Pages on `/docs`). **Portfolio:** https://srikarananand.github.io/

**Journey map and staff recommendations:** [`docs/journey-map.md`](docs/journey-map.md).

## What the team did, and what this rebuild adds

| | What the team did (Data4Good, real data) | What this rebuild adds (mock data) |
|---|---|---|
| Data | Real TAPS survey responses and communication logs (private) | Synthetic surveys, logs and survivors made by a generator in `taps/mockdata.py` |
| Reading the logs | A language model rated the survey items from each survivor's messages | An offline keyword reader (`LexiconRater`) stands in. The model code is included but was not run |
| Phase classifier | Random forest on 9 survey variables and one engineered feature | Random forest on the 9 variables plus a composite average. The original engineered feature is not published |
| Evidence | Weighted F1 of 0.94, and 19 of 30 hand-checked logs placed correctly | Weighted F1 of 0.73, a log-trained comparison, and results on survivors held out of training |
| Purpose | Win the datathon with a working approach for TAPS staff | Show the method end to end without personal data, and test where it breaks |

The numbers in the two columns are not comparable. The rebuild does not reproduce the team's results.

## The problem

TAPS describes each survivor's path with a six-phase journey map. Placing someone on it relied on a survey, but survivors rarely fill in surveys while they often write and call. The question: can a person's emails, calls and texts place them on the map, and update it over time?

## The design

1. **Read** each survivor's logs in date order.
2. **Rate** the nine survey items from the last few logs. The original used a language model (`taps/prompt.py` holds the prompt, adapted from ours). Here an offline keyword reader (`LexiconRater`) stands in so everything runs without a model.
3. **Classify** the nine ratings into one of six phases with a random forest.
4. **Map** each survivor's phase over time.

## What the runs show

| | Real data (from our poster; private) | Mock data (this repo) |
|---|---|---|
| Survey classifier, weighted F1 | 0.94 | 0.73 (mock surveys are harder by construction) |
| Logs placed in the correct phase | 19 of 30 hand-checked (63%; 95% interval 46-78%) | 27% survey-trained, 56% log-trained, held-out survivors |
| Misses one phase away | 7 of 11 | most errors fall in neighbouring phases |

- With a **survey-trained** classifier (the original design), the mock pipeline did worse than always guessing the most common phase (27% vs 33%). Most log entries say nothing about most survey items, so the reader returns middle ratings that a survey-trained model has not seen.
- Training the classifier on **labeled logs** raised accuracy to 56% (90% within one phase). Accuracy rises as more entries carry emotional content (40% at 20% of entries, 63% at 100%).
- These are properties of mock data and a keyword reader, written by the same author. They are not estimates of real-world accuracy.

## Limits

- No language model was called for any published number. `LLMRater` and `ChatClient` work with any OpenAI-compatible endpoint (Azure OpenAI was used originally) and are tested with a fake client.
- The original used nine variables plus an engineered feature that is not published; this repo adds a composite average and says so.
- The phase is a planning aid for human staff. It is not a diagnosis and not a crisis detector.

## Reproduce

```bash
pip install -r requirements.txt
PYTHONPATH=. python -m pytest -q tests         # 10 tests, no network
PYTHONPATH=. python -m taps.evaluate           # writes outputs/results.json
PYTHONPATH=. python -m taps.report             # writes docs/index.html
```

## Layout

| Path | Purpose |
|---|---|
| `taps/phases.py` | six phases, nine survey items |
| `taps/mockdata.py` | seeded synthetic surveys, logs and a fictional survivor |
| `taps/prompt.py`, `raters.py` | rating prompt, keyword reader, LLM reader and client |
| `taps/survey_model.py`, `pipeline.py` | classifier and the logs-to-phase pipeline |
| `taps/evaluate.py`, `report.py` | experiments and the answer-first report |
