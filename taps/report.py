"""Render docs/index.html from outputs/results.json (answer-first report, mock data)."""
import html
import json
import math
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
esc = html.escape
BLUE, MID, PALE, GREY = "#1f4e79", "#6c9bc9", "#cfe0f1", "#9aa3ab"
DASH = 'stroke-dasharray="5 4"'


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)


def bars(items, width=640):
    """Horizontal bars: items = [(label, value 0-1, colour, note)]."""
    h = 34 * len(items) + 10
    out = [f'<svg viewBox="0 0 {width} {h}" role="img" aria-label="Accuracy by method" style="width:100%;max-width:{width}px">']
    for i, (lab, v, col, note) in enumerate(items):
        y = 6 + i * 34
        bw = (width - 400) * v
        out.append(f'<text x="0" y="{y + 15}" font-size="13" fill="#1c1c1c">{esc(lab)}</text>')
        out.append(f'<rect x="235" y="{y}" width="{bw:.1f}" height="20" fill="{col}"/>')
        out.append(f'<text x="{241 + bw:.1f}" y="{y + 15}" font-size="13" font-weight="600" fill="#1c1c1c">{v * 100:.0f}%</text>')
        if note:
            out.append(f'<text x="{width}" y="{y + 15}" font-size="11" fill="#666" text-anchor="end">{esc(note)}</text>')
    return "".join(out) + "</svg>"


def lines(xs, series, width=640, height=250, xlab="", ylab=""):
    """Line chart. series = [(label, [y...], colour, dashed)] with y in 0-1."""
    L, R, T, B = 48, 20, 14, 46
    pw, ph = width - L - R, height - T - B
    sx = lambda i: L + pw * i / (len(xs) - 1)
    sy = lambda v: T + ph * (1 - v)
    o = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="{esc(ylab)} by {esc(xlab)}" style="width:100%;max-width:{width}px">']
    for g in (0, 0.25, 0.5, 0.75, 1):
        o.append(f'<line x1="{L}" x2="{width - R}" y1="{sy(g):.1f}" y2="{sy(g):.1f}" stroke="#e3e3e3"/>'
                 f'<text x="{L - 6}" y="{sy(g) + 4:.1f}" font-size="11" fill="#666" text-anchor="end">{int(g * 100)}%</text>')
    for i, x in enumerate(xs):
        o.append(f'<text x="{sx(i):.1f}" y="{height - 26}" font-size="11" fill="#666" text-anchor="middle">{esc(str(x))}</text>')
    o.append(f'<text x="{L + pw / 2}" y="{height - 8}" font-size="11" fill="#444" text-anchor="middle">{esc(xlab)}</text>')
    for lab, ys, col, dash in series:
        pts = " ".join(f"{sx(i):.1f},{sy(v):.1f}" for i, v in enumerate(ys))
        o.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2.5" {DASH if dash else ""}/>')
        for i, v in enumerate(ys):
            o.append(f'<circle cx="{sx(i):.1f}" cy="{sy(v):.1f}" r="3.5" fill="{col}"/>')
        o.append(f'<text x="{sx(len(ys) - 1) - 4:.1f}" y="{sy(ys[-1]) - 9:.1f}" font-size="12" fill="{col}" text-anchor="end" font-weight="600">{esc(lab)} {ys[-1] * 100:.0f}%</text>')
    return "".join(o) + "</svg>"


def phase_chart(persona, width=640, height=260):
    L, R, T, B = 60, 20, 30, 46
    n = len(persona)
    pw, ph = width - L - R, height - T - B
    sx = lambda i: L + pw * i / (n - 1)
    sy = lambda p: T + ph * (6 - p) / 5
    o = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="Phase over time for a fictional survivor: true phase, log-trained prediction and survey-trained prediction" style="width:100%;max-width:{width}px">']
    for p in range(1, 7):
        o.append(f'<line x1="{L}" x2="{width - R}" y1="{sy(p):.1f}" y2="{sy(p):.1f}" stroke="#e3e3e3"/>'
                 f'<text x="{L - 8}" y="{sy(p) + 4:.1f}" font-size="11" fill="#666" text-anchor="end">Phase {p}</text>')
    for i, p in enumerate(persona):
        o.append(f'<text x="{sx(i):.1f}" y="{height - 26}" font-size="10.5" fill="#666" text-anchor="middle">{esc(p["date"][5:7])}/{esc(p["date"][2:4])}</text>')
    o.append(f'<text x="{L + pw / 2}" y="{height - 8}" font-size="11" fill="#444" text-anchor="middle">Month and year of log entry</text>')
    series = [("true_phase", "True phase", BLUE, False), ("pred_log_trained", "Log-trained prediction", MID, False),
              ("pred_phase", "Survey-trained prediction", GREY, True)]
    for key, lab, col, dash in series:
        pts = " ".join(f"{sx(i):.1f},{sy(p[key]):.1f}" for i, p in enumerate(persona))
        o.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2.4" {DASH if dash else ""}/>')
        for i, p in enumerate(persona):
            o.append(f'<circle cx="{sx(i):.1f}" cy="{sy(p[key]):.1f}" r="3.2" fill="{col}"/>')
    o.append("".join(f'<g transform="translate({L + k * 190},14)"><rect width="12" height="4" y="-2" fill="{c}"/>'
                      f'<text x="18" y="4" font-size="11" fill="#333">{esc(l)}</text></g>' for k, (_, l, c, _) in enumerate(series)))
    return "".join(o) + "</svg>"


def heat(conf):
    rows = ""
    for t, r in enumerate(conf, 1):
        tot = sum(r) or 1
        cells = ""
        for v in r:
            a = v / tot
            cells += f"<td style='background:rgba(31,78,121,{0.08 + 0.85 * a:.2f});color:{'#fff' if a > 0.45 else '#111'};text-align:center'>{a * 100:.0f}%</td>"
        rows += f"<tr><th scope='row'>True {t}</th>{cells}<td class='num'>{tot}</td></tr>"
    head = "".join(f"<th scope='col'>Pred. {p}</th>" for p in range(1, 7))
    return f"<table><thead><tr><th></th>{head}<th>Windows</th></tr></thead><tbody>{rows}</tbody></table>"


def build(res=None):
    r = res or json.loads((REPO / "outputs/results.json").read_text())
    h, rep = r["held_out_survivors"], r["reported"]
    real = rep["real_log_sample"]
    lo, hi = wilson(real["correct"], real["logs"])
    st, lt, tx, mb = h["survey_trained"], h["log_trained"], h["text_reference"], h["majority_baseline"]
    cv, sw, pers, d = r["survey_cv"], r["signal_sweep"], r["persona"], r["data"]
    p_exact = sum(p["pred_log_trained"] == p["true_phase"] for p in pers)
    p_exact_s = sum(p["pred_phase"] == p["true_phase"] for p in pers)
    p_one = sum(abs(p["pred_log_trained"] - p["true_phase"]) <= 1 for p in pers)
    bar_items = [("Survey-trained (original design)", st["accuracy"], GREY, f"within one phase: {st['within_one'] * 100:.0f}%"),
                 ("Always guess the most common phase", mb["accuracy"], PALE, f"within one phase: {mb['within_one'] * 100:.0f}%"),
                 ("Log-trained classifier", lt["accuracy"], BLUE, f"within one phase: {lt['within_one'] * 100:.0f}%"),
                 ("Reference: text model on raw words", tx["accuracy"], MID, f"within one phase: {tx['within_one'] * 100:.0f}%")]
    sweep = lines([int(s["signal"] * 100) for s in sw],
                  [("Log-trained", [s["log_trained"]["accuracy"] for s in sw], BLUE, False),
                   ("Survey-trained", [s["survey_trained"]["accuracy"] for s in sw], GREY, True)],
                  xlab="Share of log entries with emotional content (%)", ylab="Accuracy")
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Journey mapping from survivor logs: a mock-data rebuild of a Data4Good project</title>
<style>
body{{font:16px/1.55 system-ui,-apple-system,Segoe UI,sans-serif;color:#1c1c1c;max-width:1000px;margin:0 auto;padding:28px 18px 80px}}
h1{{font-size:27px;line-height:1.25;margin:0 0 8px}} h2{{font-size:20px;margin:36px 0 8px;border-top:2px solid #1f4e79;padding-top:12px}}
.sub{{color:#555;margin:0 0 10px}} .num{{text-align:right;font-variant-numeric:tabular-nums}} table{{border-collapse:collapse;width:100%;font-size:14px}}
th,td{{border:1px solid #ddd;padding:6px 8px;text-align:left;vertical-align:top}} thead th{{background:#f0f4f8;font-size:12.5px}}
.exh{{font-weight:600;margin:18px 0 4px}} .src{{color:#666;font-size:12.5px;margin:4px 0 0}}
.sowhat{{background:#eef4fa;border-left:4px solid #1f4e79;padding:10px 14px;margin:12px 0}}
.notice{{background:#fff7e6;border-left:4px solid #b4540a;padding:10px 14px;margin:14px 0}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;margin:14px 0}} .kpi{{border:1px solid #ddd;padding:10px 12px}}
.kpi b{{display:block;font-size:26px;color:#1f4e79}} .kpi small{{color:#555}} .flow{{display:flex;flex-wrap:wrap;gap:8px;align-items:stretch;margin:8px 0}}
.step{{flex:1 1 150px;border:1px solid #c9d6e3;background:#f7fafd;padding:8px 10px;font-size:13.5px}} .step b{{display:block;color:#1f4e79}}
</style></head><body>
<h1>Mock-data result: placing survivors on the grief journey from their logs works best when the classifier learns from labeled logs</h1>
<p class="sub">A mock-data rebuild of the TAPS journey-mapping project from the Purdue Data4Good Datathon &middot; team BESH Consulting (Bennett Frohock, Edgar Castillo, Srikaran Anand, Josias Hernandez Perez)</p>
<div class="notice"><b>Mock data only.</b> The original project used real survivor surveys and case logs from TAPS. Those contain personal information and cannot be shared, so every survey answer, log entry and survivor in this repository is synthetic. Results that come from the real data are quoted from the team's poster and cannot be reproduced here. Results labeled &ldquo;mock&rdquo; describe this synthetic setup, not real-world accuracy.</div>

<h2 style="border:0;padding:0;margin-top:14px">Executive summary</h2>
<p><b>Situation.</b> TAPS supports military families grieving a loved one and describes each survivor's path with a six-phase journey map. Staff placed survivors on it from a survey, but few survivors answer surveys often, while many write and call.</p>
<p><b>Complication.</b> Free text does not score itself, and the one measure that works, the survey, is sparse. Real data cannot be shared, so the design needs a way to be shown and tested without it.</p>
<p><b>Resolution.</b> The team's design has a language model read logs and answer the survey's nine items, and a random forest turn those answers into a phase. On the real data the team reported a {rep['survey_weighted_f1']:.2f} weighted F1 for the survey classifier and {real['correct']} of {real['logs']} hand-checked logs placed correctly. On mock data, the same design with a survey-trained classifier placed {st['accuracy'] * 100:.0f}% of held-out log windows correctly, below always guessing the most common phase ({mb['accuracy'] * 100:.0f}%). Training the classifier on labeled logs instead lifted that to {lt['accuracy'] * 100:.0f}%, and {lt['within_one'] * 100:.0f}% were within one phase.</p>

<div class="kpis">
<div class="kpi"><b>{rep['survey_weighted_f1']:.2f}</b>weighted F1 on real surveys<br><small>reported by the team; private data</small></div>
<div class="kpi"><b>{real['correct']} of {real['logs']}</b>real logs placed correctly<br><small>{real['accuracy'] * 100:.0f}%, 95% interval {lo:.0f}&ndash;{hi:.0f}%; reported</small></div>
<div class="kpi"><b>{st['accuracy'] * 100:.0f}% &rarr; {lt['accuracy'] * 100:.0f}%</b>mock accuracy, survey-trained vs log-trained<br><small>held-out mock survivors</small></div>
</div>

<h2>What the team did, and what this rebuild adds</h2>
<table><thead><tr><th></th><th>The team (Data4Good, real data)</th><th>This rebuild (mock data)</th></tr></thead><tbody>
<tr><td>Data</td><td>Real TAPS surveys and communication logs (private)</td><td>Synthetic surveys, logs and survivors from a generator</td></tr>
<tr><td>Reading the logs</td><td>A language model rated the survey items from each survivor's messages</td><td>An offline keyword reader stands in; the model code is included but was not run</td></tr>
<tr><td>Phase classifier</td><td>Random forest on 9 survey variables and one engineered feature</td><td>Random forest on the 9 variables plus a composite average</td></tr>
<tr><td>Evidence</td><td>Weighted F1 0.94; 19 of 30 hand-checked logs placed correctly</td><td>Weighted F1 0.73, a log-trained comparison, and held-out survivors</td></tr>
</tbody></table>
<p>The two columns are not comparable. The rebuild does not reproduce the team's results.</p>

<h2>1. The design: from an inbox to a journey map</h2>
<p class="exh">Exhibit 1: Pipeline</p>
<div class="flow">
<div class="step"><b>1. Read</b>Emails, calls and texts for each survivor, in date order</div>
<div class="step"><b>2. Rate</b>A reader answers nine survey items from the last few logs (a language model in the original; an offline stand-in here)</div>
<div class="step"><b>3. Classify</b>A random forest turns the nine ratings into one of six phases</div>
<div class="step"><b>4. Map</b>Each survivor's phase is plotted over time and refreshed as logs arrive</div>
</div>
<p class="src">Source: team poster; implementation in <code>taps/</code>. The nine items cover social connectedness, grief understanding, hope, loneliness, possibilities, faith, fear, direction and daily potential.</p>

<h2>2. Evidence: the hand-off between reader and classifier is the weak link</h2>
<p class="exh">Exhibit 2: Share of held-out mock log windows placed in the right phase</p>
{bars(bar_items)}
<p class="src">Source: mock data, {h['n_survivors_test']} held-out survivors never seen in training; <code>outputs/results.json</code>. Survey-trained means the classifier learned from {d['mock_surveys']:,} mock surveys, as in the original. Log-trained means it learned from mock logs with known phases. The text model is a reference for how much signal the mock text holds, not part of the design.</p>
<div class="sowhat"><b>So what.</b> A classifier taught on survey answers does not transfer cleanly to ratings produced from log text, because most log entries say nothing about most items and the reader returns the middle rating. A few hundred logs labeled by care staff would let the classifier learn what a log-derived rating pattern looks like. Whether this holds on real logs is untested here.</div>

<p class="exh">Exhibit 3: Accuracy rises as more log entries carry emotional content (mock)</p>
{sweep}
<p class="src">Source: mock data, 300 new survivors per setting; the log-trained model was trained once at 60%. In the main run about {d['admin_share_actual'] * 100:.0f}% of entries are administrative (scheduling, forms) with no emotional signal.</p>
<div class="sowhat"><b>So what.</b> Phase tracking is only as good as what survivors write. Care staff can raise it by logging a sentence about how the person is doing; the original team also recommended including survey questions in logs.</div>

<p class="exh">Exhibit 4: Where the log-trained classifier errs (share of each true phase, mock, held-out)</p>
{heat(h['confusion_log_trained'])}
<p class="src">Source: mock data. Rows sum to 100%. Errors cluster in neighbouring phases, as in the real log check: {real['misses_one_phase_off']} of {real['misses']} misses were one phase off (reported).</p>

<h2>3. A survivor's journey, end to end</h2>
<p class="exh">Exhibit 5: A fictional survivor through the pipeline</p>
{phase_chart(pers)}
<p class="src">Source: fictional composite with {len(pers)} hand-written mock log entries, not a real person. Log-trained prediction exact on {p_exact} of {len(pers)} entries ({p_one} within one phase); survey-trained exact on {p_exact_s}.</p>
<div class="sowhat"><b>So what.</b> The map shows both the climb and the setback (phase 3 falls back to 2 midway), the view staff lack when they see one survey at a time. The survey-trained line sits flat in the middle, the neutral default the original team also saw: it found the model sometimes too optimistic when logs carried little information.</div>

<h2>4. Limits you should know</h2>
<ul>
<li><b>Mock data.</b> The mock survey answers and log text were written for this repository, so their difficulty is set by the author, not by real survivors. The mock survey classifier scores {cv['Random forest']:.2f} weighted F1 against {rep['survey_weighted_f1']:.2f} reported on real surveys; the noise was fixed before any log experiment and not tuned to match.</li>
<li><b>Stand-in reader.</b> The published numbers use a keyword reader, not a language model. The prompt and a client for an OpenAI-compatible endpoint are included and tested with a fake client, but no model was called. The reader and the mock log phrases were written by the same person, so the mock log results are likely friendlier than real logs would be.</li>
<li><b>Real-data numbers.</b> The 0.94 F1 and the 19 of 30 check come from the team's poster. The 30-log sample is small (95% interval {lo:.0f}&ndash;{hi:.0f}%).</li>
<li><b>Engineered feature.</b> The original used nine selected variables plus an engineered feature. That feature is not published, so this repository adds a composite average and says so.</li>
<li><b>Not a crisis detector.</b> The phase is a planning aid for human staff. It is not a diagnosis, and it should never be the only way someone in distress is noticed.</li>
</ul>

<h2>5. Recommendations and next steps</h2>
<table><thead><tr><th>Action</th><th>Owner</th><th>When</th></tr></thead><tbody>
<tr><td>Have care staff label a few hundred log windows with a phase, and train the classifier on them alongside the survey data</td><td>TAPS care team with an analyst</td><td>First quarter</td></tr>
<tr><td>Run the language-model reader inside TAPS's own environment on real logs and compare it with the keyword stand-in</td><td>Analyst</td><td>First quarter</td></tr>
<tr><td>Monitor the share of neutral ratings and invalid model replies; investigate when either rises</td><td>Analyst</td><td>Ongoing</td></tr>
<tr><td>Add one prompt question to routine logging so more entries carry a signal</td><td>TAPS care team</td><td>Next process review</td></tr>
</tbody></table>
</body></html>"""


def main():
    out = REPO / "docs"
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(build(), encoding="utf-8")
    print("wrote docs/index.html")


if __name__ == "__main__":
    main()
