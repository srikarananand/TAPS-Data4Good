# Survivor journey map and staff recommendations

TAPS describes each survivor's path through grief with a six-phase journey map. This page shows the map as a process view for care staff, what the team's pipeline adds to it, and the actions recommended to TAPS. Phase titles and the nine survey items come from the team's Data4Good poster. All data in this repository is synthetic.

## 1. The business problem

Care staff place a survivor on the journey map using a survey, but survivors rarely complete surveys. They do write and call often. If staff could read a survivor's phase from those messages, they could reach out at the right moment instead of waiting for a survey that may never come.

## 2. The journey map

```mermaid
flowchart LR
  P1["1. Immediate grief, shock and emotion"] --> P2["2. Navigating family relationships"]
  P2 --> P3["3. Learning to process grief"]
  P3 --> P4["4. Moments that matter"]
  P4 --> P5["5. Feeling immersed, connected and seen"]
  P5 --> P6["6. New growth and purpose"]
```

| Phase | What the survivor is going through | What staff can do (illustrative) |
|---|---|---|
| 1. Immediate grief, shock and emotion | Overwhelmed, loss of purpose, shock and trauma; struggling with family responsibilities | Frequent, practical check-ins |
| 2. Navigating family relationships | Tension in the family; members grieve differently and roles are changing | Family-focused resources |
| 3. Learning to process grief | Ready to ask for help; peers and a mentor help the person feel seen | Peer mentor match, seminars |
| 4. Moments that matter | Anniversaries, holidays and milestones bring renewed grief and shared memories | Outreach ahead of known dates |
| 5. Feeling immersed, connected and seen | Coming to terms with the loss; new purpose; a wider circle of support | Community events |
| 6. New growth and purpose | A healthy point in the journey; ready to give back to the community | Invite to become a peer mentor |

The "what staff can do" column is an illustration of how the map could drive outreach. It is not TAPS policy.

## 3. How a survivor is placed on the map

```mermaid
flowchart LR
  A[Emails, calls and texts, in date order] --> B[Rate 9 survey items from recent messages]
  B --> C[Classify the 9 ratings into one of 6 phases]
  C --> D[Phase over time, per survivor]
  D --> E[Care staff decide on outreach]
```

The nine items are: feels socially connected, understands their grief, has hope for the future, not lonely, sees possibilities, faith gives comfort, not afraid of the future, has a sense of direction, and believes each day has potential.

## 4. What the evidence supports

- On real data (team result, from the poster): the survey classifier scored a weighted F1 of 0.94, and 19 of 30 hand-checked message windows were placed in the right phase. Seven of the 11 misses were one phase away.
- On mock data (this rebuild): accuracy depends on how many messages carry emotional content. A classifier trained on labeled messages, not surveys, did much better.
- The phase is a planning aid for staff. It is not a diagnosis and not a crisis detector.

## 5. Recommendations to TAPS

| Action | Owner | When |
|---|---|---|
| Have care staff label a few hundred message windows with a phase, and train the classifier on them alongside the survey data | TAPS care team with an analyst | First quarter |
| Run the language-model reader inside TAPS's own environment on real messages and compare it with the keyword stand-in | Analyst | First quarter |
| Add one prompt question to routine logging, so more entries say how the person is doing | TAPS care team | Next process review |
| Monitor the share of neutral ratings and invalid model replies, and investigate when either rises | Analyst | Ongoing |

Team: Bennett Frohock, Edgar Castillo, Srikaran Anand and Josias Hernandez Perez (BESH Consulting, Oklahoma State University). National Champion, Purdue Data4Good Datathon 2024.
