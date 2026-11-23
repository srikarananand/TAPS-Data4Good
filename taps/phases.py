"""The six phases of the TAPS grief journey map, and the nine survey items used to classify them.

Phase titles and the nine items come from the team's Data4Good poster. Everything else in this
repository (survey answers, log text, survivors) is synthetic.
"""

PHASES = {
    1: ("Immediate grief, shock and emotion", "Overwhelmed, loss of purpose, shock and trauma; struggling with family responsibilities."),
    2: ("Navigating family relationships", "Tension in the family; members grieve differently and roles are changing."),
    3: ("Learning to process grief", "Ready to ask for help; peers and a mentor help the person feel seen."),
    4: ("Moments that matter", "Anniversaries, holidays and milestones bring renewed grief and shared memories."),
    5: ("Feeling immersed, connected and seen", "Coming to terms with the loss; new purpose; a wider circle of support."),
    6: ("New growth and purpose", "A healthy point in the journey; ready to give back to the community."),
}

# id, short label, maximum rating, group. All ratings are stored so that HIGHER = BETTER:
# loneliness (q11) and fear about the future (q14) are reverse coded, as in the team's prompt.
QUESTIONS = [
    ("q3", "Feels socially connected", 2, "seminar impact"),
    ("q5", "Understands their grief", 2, "seminar impact"),
    ("q6", "Has hope for the future", 2, "seminar impact"),
    ("q11", "Not lonely (reverse coded)", 3, "emotional state"),
    ("q12", "Sees possibilities", 3, "outlook"),
    ("q13", "Faith gives comfort", 3, "inner strength and faith"),
    ("q14", "Not afraid of the future (reverse coded)", 3, "emotional state"),
    ("q18", "Has a sense of direction", 3, "outlook"),
    ("q19", "Believes each day has potential", 3, "outlook"),
]
QIDS = [q[0] for q in QUESTIONS]
QMAX = {q[0]: q[2] for q in QUESTIONS}
QLABEL = {q[0]: q[1] for q in QUESTIONS}
