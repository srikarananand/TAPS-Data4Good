"""Synthetic survey answers and communication logs. No real person, call or message is used or imitated.

Both generators are seeded and deliberately imperfect: survey answers overlap across neighbouring phases,
and many log entries are administrative with no emotional signal, which is how real case logs behave.
Any score computed on this data describes the generator as much as the model. See README.
"""
import datetime as dt

import numpy as np
import pandas as pd

from .phases import QIDS, QMAX

# Mean answer, as a fraction of the scale maximum, for each phase. Order follows QIDS.
# Written from the journey-map descriptions: e.g. phase 2 is low on connection (family tension),
# phase 3 jumps on connection (peers and mentor), phase 4 keeps fear up (renewed grief), phase 6 is highest.
PROFILE = {
    1: [0.15, 0.20, 0.15, 0.15, 0.15, 0.35, 0.15, 0.10, 0.15],
    2: [0.30, 0.35, 0.30, 0.25, 0.30, 0.35, 0.30, 0.25, 0.30],
    3: [0.70, 0.60, 0.45, 0.55, 0.45, 0.45, 0.40, 0.40, 0.45],
    4: [0.60, 0.60, 0.55, 0.50, 0.55, 0.50, 0.30, 0.50, 0.55],
    5: [0.85, 0.75, 0.75, 0.80, 0.70, 0.60, 0.65, 0.70, 0.75],
    6: [0.90, 0.85, 0.90, 0.85, 0.85, 0.70, 0.80, 0.90, 0.85],
}


# Noise levels were fixed once, before any log experiment, to give neighbouring phases visible overlap. They were not
# tuned to reach the 0.94 F1 reported on real surveys, so the mock survey task is harder than the real one.
OFFSET_SD, ITEM_SD = 0.05, 0.11


def mock_surveys(n=3000, seed=0):
    """n synthetic survey responses with a known phase. A shared person-level offset makes answers correlate."""
    rng = np.random.default_rng(seed)
    phase = rng.choice(list(PROFILE), size=n, p=[0.17, 0.17, 0.2, 0.14, 0.17, 0.15])
    rows = []
    for p in phase:
        mu = np.array(PROFILE[p])
        offset = rng.normal(0, OFFSET_SD)
        noise = rng.normal(0, ITEM_SD if p != 4 else ITEM_SD * 1.3, size=len(QIDS))   # phase 4 swings more
        frac = np.clip(mu + offset + noise, 0, 1)
        rows.append([int(round(f * QMAX[q])) for f, q in zip(frac, QIDS)])
    df = pd.DataFrame(rows, columns=QIDS)
    df.insert(0, "survey_id", [f"SV-{i:05d}" for i in range(n)])
    df["phase"] = phase
    return df


# ---- log text (all invented). Each phase has emotional lines; ADMIN lines carry no emotional signal. ----
EMOTIONAL = {
    1: [
        "I can't think straight and I feel so alone in this house.",
        "Everything feels like too much. I am scared about how I will manage the bills and the kids.",
        "I don't know what to do next. I feel lost and I can barely get through the day.",
        "Nobody around me understands. I am overwhelmed and I can't sleep.",
        "I am afraid of what happens next and I have no direction right now.",
        "It all happened so fast. I feel numb and disconnected from everyone.",
        "I keep forgetting what I started. I am struggling and I don't see any way forward.",
        "I'm not sure I understand what I'm feeling. It just hurts.",
    ],
    2: [
        "My kids and I are grieving in very different ways and we keep arguing.",
        "My in-laws do not get how I am coping and it has made things tense at home.",
        "Our family roles have changed and I feel unsupported by my relatives.",
        "My teenager shuts down while I want to talk about it. It is hard to find a way to talk.",
        "I am worried about the family splitting apart. Everyone seems to be on their own track.",
        "I feel a little less alone since I called, but things at home are still strained.",
        "My sister thinks I should be over it by now. I feel judged and distant from her.",
        "I want to keep the family together but I am not sure how to start the conversation.",
    ],
    3: [
        "I joined a peer group and it helped to hear that others feel the same way.",
        "My mentor listened and I felt seen for the first time in months. I am ready for more support.",
        "I am starting to understand my grief a little better. Talking to other survivors helps.",
        "I asked for help this week and it felt like a relief. I felt connected to the group.",
        "It is still hard, but I have people who understand now. I am not as alone.",
        "My mentor suggested a seminar and I signed up. I am nervous but open to it.",
        "I am learning that my feelings are normal. I want to keep going to the group.",
        "I said his name out loud in the group and nobody flinched. That meant a lot to me.",
    ],
    4: [
        "His birthday is next week and the sadness came back, but I shared some good memories at camp.",
        "The holidays are hard again. I am glad the kids have something to look forward to.",
        "My son graduated and I wished so much he was there. I cried and then I smiled.",
        "The anniversary is coming up. I feel the loss again, but I have people to lean on.",
        "At camp I told stories about the happy times. The grief is back, yet it feels different.",
        "I dreaded the date, but I went to the memorial event and it helped. I am worried about next year.",
        "A song came on and I had to leave the room. Later I talked about it with my mentor.",
        "My daughter's first game since the loss was hard. We went anyway and we got through it.",
    ],
    5: [
        "My son and I are coming to terms with it. We go to events whenever we can.",
        "I have new goals for this year and I feel I belong in this community.",
        "I feel hopeful. I am meeting more families and my circle keeps growing.",
        "Each day has something good in it now. I have a plan for the spring.",
        "I am more at peace and I can talk about him without breaking down. I feel connected here.",
        "I'm planning to take a class again. It feels like I have a direction.",
        "I still miss him every day, but I see possibilities for us that I could not before.",
        "I brought a friend to the last event. I am not afraid of the future the way I was.",
    ],
    6: [
        "I volunteered at my first event and I want to give back to others who are where I was.",
        "I feel ready to be a mentor. I have a clear purpose and I am grateful for the support I got.",
        "Life is good again in new ways. I look forward to the next event and to helping new survivors.",
        "My faith and this community brought me through. I want to help others find their way.",
        "I have a sense of direction and I am excited about what is ahead. I am not afraid anymore.",
        "I led a small group this month. Helping others gives each day a point.",
        "I am hopeful and I feel at home here. I want to do more to give back.",
        "I told my story at the survivor seminar and people thanked me. I felt connected and useful.",
    ],
}
ADMIN = [
    "Calling to confirm the date of the regional event.",
    "Please send the registration form for the seminar again.",
    "Following up on the paperwork you mailed last week.",
    "Left a voicemail about rescheduling our call.",
    "Can you update the mailing address on my file?",
    "Thanks for sending the event schedule.",
    "Asking about travel reimbursement for the seminar.",
    "Confirming my son's camp registration.",
    "Email address changed, please use the new one.",
    "Checking whether the care team received my forms.",
    "Calling back as requested.",
    "Please resend the link to the virtual event.",
]
CHANNELS = ["call", "email", "text"]


def mock_survivors(n=400, signal=0.6, leak=0.15, seed=1, start=None):
    """n synthetic survivors, each with 6 to 12 dated log entries and a true phase for every entry.

    signal: share of entries that carry emotional content (the rest are administrative).
    leak:   share of emotional entries written in the voice of a neighbouring phase.
    """
    rng = np.random.default_rng(seed)
    start = start or dt.date(2024, 1, 8)
    rows = []
    for i in range(n):
        sid = f"S-{i:04d}"
        phase = int(rng.choice([1, 2, 3], p=[0.4, 0.35, 0.25]))
        day = start + dt.timedelta(days=int(rng.integers(0, 60)))
        for k in range(int(rng.integers(6, 13))):
            r = rng.random()
            phase = max(1, min(6, phase + (1 if r < 0.2 else -1 if r > 0.9 else 0)))
            if rng.random() < signal:
                voice = phase
                if rng.random() < leak:
                    voice = max(1, min(6, phase + int(rng.choice([-1, 1]))))
                text = str(rng.choice(EMOTIONAL[voice]))
            else:
                text = str(rng.choice(ADMIN))
            rows.append({"survivor_id": sid, "date": day.isoformat(), "channel": str(rng.choice(CHANNELS)),
                         "text": text, "true_phase": phase})
            day += dt.timedelta(days=int(rng.integers(10, 35)))
    return pd.DataFrame(rows)


# A fictional composite for the report: not a real person. The arc mirrors the poster's story (a setback, then growth).
PERSONA = [
    ("2024-02-05", "call", "I can't think straight and I feel so alone. I am scared about the bills and the kids.", 1),
    ("2024-02-26", "email", "Please send the registration form for the seminar again.", 1),
    ("2024-03-25", "call", "My kids and I are grieving in very different ways and we keep arguing at home.", 2),
    ("2024-04-22", "text", "My mentor listened and I felt seen. I am ready for more support.", 3),
    ("2024-05-20", "email", "I joined a peer group and it helped to hear that others feel the same way.", 3),
    ("2024-06-24", "call", "Our family roles have changed and I feel unsupported by my relatives. I feel alone again.", 2),
    ("2024-07-22", "email", "Confirming my son's camp registration.", 2),
    ("2024-08-26", "call", "I am learning that my feelings are normal. I want to keep going to the group. I am not as alone.", 3),
    ("2024-10-07", "text", "I have new goals for this year and I feel I belong in this community. I feel hopeful.", 5),
    ("2024-11-18", "email", "I volunteered at my first event and I want to give back to others who are where I was.", 6),
]


def persona_logs():
    return pd.DataFrame([{"survivor_id": "S-PERSONA", "date": d, "channel": c, "text": t, "true_phase": p}
                         for d, c, t, p in PERSONA])
