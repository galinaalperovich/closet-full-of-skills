"""SVG figures for the post, computed from analysis/derived (run analysis/analyze.py first). Writes figs.json."""
import csv, json, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "analysis", "derived")
B = os.path.dirname(os.path.abspath(__file__))
rd = lambda f: list(csv.DictReader(open(os.path.join(D, f))))
FONT = 'font-family="IBM Plex Sans, system-ui, sans-serif"'; MONO = 'font-family="IBM Plex Mono, ui-monospace, monospace"'
COL = {"Haiku": "var(--s-haiku)", "Sonnet": "var(--s-sonnet)", "Fable": "var(--s-fable)", "Opus": "var(--s-opus)", "GPT": "var(--s-gpt)", "GPT-6 Astra": "var(--s-gpt)", "GPT-6 Sol": "var(--s-gpt)"}
ALLM = ("haiku", "sonnet", "opus", "fable", "gpt", "gpt_sol")
F = lambda x: float(x)
out = {}

def line_chart(series, xlabels, aria, w=720, h=330, legend_note="", title=""):
    L, R, T, Bm = 56, 150, 44, 54
    pw, ph = w - L - R, h - T - Bm
    X = lambda i: L + pw * i / (len(xlabels) - 1)
    Y = lambda v: T + ph * (1 - v / 100)
    g = []
    for v in (0, 25, 50, 75, 100):
        g.append(f'<line x1="{L}" y1="{Y(v):.1f}" x2="{L+pw}" y2="{Y(v):.1f}" stroke="currentColor" stroke-opacity="{.35 if v==0 else .12}"/>'
                 f'<text x="{L-8}" y="{Y(v)+4:.1f}" text-anchor="end" font-size="11.5" fill="currentColor" fill-opacity=".7">{v}%</text>')
    for i, lab in enumerate(xlabels):
        anchor = "start" if i == 0 else ("end" if i == len(xlabels) - 1 else "middle")
        g.append(f'<text x="{X(i):.1f}" y="{T+ph+22}" text-anchor="{anchor}" font-size="12" fill="currentColor" fill-opacity=".8">{lab}</text>')
    lg = []; lx = L
    for s in series:
        if s.get("nolegend"): continue
        da = ' stroke-dasharray="6 5"' if s.get("dash") else ""
        lg.append(f'<line x1="{lx}" y1="16" x2="{lx+22}" y2="16" stroke="{s["color"]}" stroke-width="2.5"{da}/><text x="{lx+28}" y="20" font-size="12" fill="currentColor">{s["name"]}</text>')
        lx += 36 + 7.2 * len(s["name"])
    lines, ends = [], []
    for s in series:
        pts = [(X(i), Y(v), v, i) for i, v in enumerate(s["values"]) if v is not None]
        da = ' stroke-dasharray="6 5"' if s.get("dash") else ""
        if s.get("cls"): lines.append(f'<g class="{s["cls"]}">')   # a series can be shown or hidden as a group
        lines.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x,y,_,_ in pts)}" fill="none" stroke="{s["color"]}" stroke-width="2.2"{da}/>')
        for (x, y, v, i) in pts:
            if s.get("ci"):
                lo, hi = s["ci"][i]
                lines.append(f'<line x1="{x:.1f}" y1="{Y(lo):.1f}" x2="{x:.1f}" y2="{Y(hi):.1f}" stroke="{s["color"]}" stroke-opacity=".45" stroke-width="1.5"/>')
            ci_txt = f" (95% CI {s['ci'][i][0]:.0f}–{s['ci'][i][1]:.0f}%)" if s.get("ci") else ""
            lines.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{"var(--surface)" if s.get("dash") else s["color"]}" stroke="{s["color"]}" stroke-width="2"><title>{s.get("tip", s["name"])}, {xlabels[i]}: {v:.1f}%{ci_txt}</title></circle>')
        if s.get("cls"): lines.append('</g>')
        x, y, v, _ = pts[-1]; ends.append([y, s, v])
    ends.sort(key=lambda e: e[0])
    for k in range(1, len(ends)):
        if ends[k][0] - ends[k-1][0] < 15: ends[k][0] = ends[k-1][0] + 15
    for y, s, v in ends:
        cl = f' class="{s["cls"]}"' if s.get("cls") else ""
        lines.append(f'<text{cl} x="{L+pw+12}" y="{y+4:.1f}" font-size="12" fill="currentColor"><tspan font-weight="600">{v:.0f}%</tspan> {s["short"]}</text>')
    dy = 24 if title else 0
    ttl = f'<text x="{L}" y="15" font-size="13" font-weight="600" fill="currentColor">{title}</text>' if title else ""
    return f'<svg viewBox="0 0 {w} {h+dy}" role="img" aria-label="{aria}"><g {FONT}>{ttl}<g transform="translate(0,{dy})">{"".join(g)}{"".join(lg)}{"".join(lines)}</g></g></svg>'

# --- Hero image (top of the post, also the link-preview card): the same skill among more and more others
import math, random
def hero_dots(x, y, s, n, r):
    # n-1 grey dots on a jittered grid inside an s-by-s square, plus the target at a fixed spot (same spot in every square)
    if n == 1: return []
    cols = math.ceil(math.sqrt(n)); rows_ = math.ceil(n / cols); d = s / cols
    cells = [(i, j) for j in range(rows_) for i in range(cols)]
    ti, tj = round(.62 * (cols - 1)), round(.42 * (rows_ - 1))
    cells.remove((ti, tj)); rnd = random.Random(n); rnd.shuffle(cells)
    o = []
    for i, j in cells[:n - 1]:
        jx, jy = (rnd.random() - .5) * d * .45, (rnd.random() - .5) * d * .45
        o.append(f'<circle cx="{x + d * (i + .5) + jx:.1f}" cy="{y + (s - rows_ * d) / 2 + d * (j + .5) + jy:.1f}" r="{r}"/>')
    return o, (x + d * (ti + .5), y + (s - rows_ * d) / 2 + d * (tj + .5))
e1h = {(r["model"], r["setup"]): r for r in rd("e1_rates.csv")}
# A line chart whose x-axis ticks are the closets: the same skill alone, then among 20, 220 and 1,020 others. One line per
# model, labelled at its end. A shaded band marks the step where the harness starts cutting the listing, and a note on
# the left points at the early slip of the smaller models.
HSET = [(1, "1 skill", "alone", 0), (20, "20 skills", "pack20", 2.9), (220, "~200 skills", "crowd200", 1.6), (1020, "~1,000 skills", "crowd1000", 1.0)]
HMOD = [("fable", "Fable 5.2", "var(--s-fable)", False), ("opus", "Opus 5.5", "var(--s-opus)", False), ("sonnet", "Sonnet", "var(--s-sonnet)", False), ("haiku", "Haiku", "var(--s-haiku)", False),
        ("gpt_sol", "GPT-6 Sol", "var(--s-gpt)", False), ("gpt", "GPT-6 Astra", "var(--s-gpt)", True)]
_hv = lambda m, s: round(100 * F(e1h[(m, s)]["rate"]))
HS = 84
HXC = [150, 390, 630, 870]                                  # column centres, shared by the chart and the closets under it
CT, CB = 192, 440                                           # chart: y of 100% and of 0%
CY = lambda v: CB - (CB - CT) * v / 100
hero = []
bx0, bx1 = HXC[2] - 60, HXC[3] + 90                         # the band: the listing is already trimmed at ~220 skills, and cut hard at 1,020
hero.append(f'<defs><linearGradient id="heroCut" x1="0" x2="1" y1="0" y2="0"><stop offset="0" style="stop-color:var(--band-lo);stop-opacity:.03"/>'
            f'<stop offset="1" style="stop-color:var(--band-lo);stop-opacity:.16"/></linearGradient>'
            f'<linearGradient id="heroOk" x1="0" x2="1" y1="0" y2="0"><stop offset="0" style="stop-color:var(--band-hi);stop-opacity:.15"/>'
            f'<stop offset="1" style="stop-color:var(--band-hi);stop-opacity:.02"/></linearGradient></defs>'
            f'<rect x="{bx0}" y="110" width="{bx1 - bx0}" height="{CB - 110}" fill="url(#heroCut)"/>'
            f'<text x="{(bx0 + bx1) / 2:.0f}" y="136" text-anchor="middle" font-size="17" font-weight="600" fill="currentColor" fill-opacity=".72">The harness cuts the skills,</text>'
            f'<text x="{(bx0 + bx1) / 2:.0f}" y="157" text-anchor="middle" font-size="17" font-weight="600" fill="currentColor" fill-opacity=".72">and strong models drop too</text>'
            f'<rect x="{HXC[0] - 52}" y="110" width="104" height="{CB - 110}" fill="var(--band-hi)" fill-opacity=".1"/>'
            f'<text x="{HXC[0]}" y="136" text-anchor="middle" font-size="17" font-weight="600" fill="currentColor" fill-opacity=".72">Alone,</text>'
            f'<text x="{HXC[0]}" y="157" text-anchor="middle" font-size="17" font-weight="600" fill="currentColor" fill-opacity=".72">mostly fine</text>')
for v in (0, 50, 100):
    hero.append(f'<line x1="{HXC[0] - 50}" y1="{CY(v):.1f}" x2="{bx1}" y2="{CY(v):.1f}" stroke="currentColor" stroke-opacity="{.4 if v == 0 else .13}"/>'
                f'<text x="{HXC[0] - 58}" y="{CY(v) + 6:.1f}" text-anchor="end" font-size="17" fill="currentColor" fill-opacity=".65">{v}%</text>')
for k, (n, lab, s, r) in enumerate(HSET):                  # the closets, as x-axis ticks
    cx = HXC[k]; x = cx - HS / 2; y0 = CB + 16
    hero.append(f'<line x1="{cx}" y1="{CB}" x2="{cx}" y2="{y0}" stroke="currentColor" stroke-opacity=".4"/>'
                f'<rect x="{x:.1f}" y="{y0}" width="{HS}" height="{HS}" rx="8" fill="var(--surface)" stroke="currentColor" stroke-opacity=".35" stroke-width="1.5"/>')
    if n == 1: tx, ty = cx, y0 + HS / 2
    else:
        dl, (tx, ty) = hero_dots(x + 7, y0 + 7, HS - 14, n, r)
        hero.append(f'<g fill="currentColor" fill-opacity=".32">{"".join(dl)}</g>')
    hero.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="9" fill="var(--accent)" fill-opacity=".22"/>'
                f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="5" fill="var(--accent)" stroke="var(--surface)" stroke-width="2"/>')
    hero.append(f'<text x="{cx}" y="{y0 + HS + 28}" text-anchor="middle" font-size="21" font-weight="600" fill="currentColor">{lab}</text>')
hero.append(f'<text x="{HXC[1]}" y="136" text-anchor="middle" font-size="17" font-weight="600" fill="currentColor" fill-opacity=".72">Some models slip</text>'
            f'<text x="{HXC[1]}" y="157" text-anchor="middle" font-size="17" font-weight="600" fill="currentColor" fill-opacity=".72">with just 20 skills</text>')
ends = []
for m, name, col, dash in HMOD:
    pts = [(HXC[k], CY(_hv(m, s)), _hv(m, s), lab) for k, (_, lab, s, _) in enumerate(HSET)]
    da = ' stroke-dasharray="7 5"' if dash else ""
    hero.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y, _, _ in pts)}" fill="none" stroke="{col}" stroke-width="3"{da}/>')
    for x, y, v, lab in pts:
        hero.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="{"var(--surface)" if dash else col}" stroke="{col}" stroke-width="2.5"><title>{name}, {lab}: {v}%</title></circle>')
    ends.append([pts[-1][1], name, pts[-1][2], col, pts[-1][1]])
ends.sort(key=lambda e: e[0])
for i in range(1, len(ends)):
    if ends[i][0] - ends[i - 1][0] < 23: ends[i][0] = ends[i - 1][0] + 23
if ends[-1][0] > CB - 10:                                   # keep the lowest label above the axis: push the bottom cluster up
    ends[-1][0] = CB - 10
    for i in range(len(ends) - 2, -1, -1):
        if ends[i + 1][0] - ends[i][0] < 23: ends[i][0] = ends[i + 1][0] - 23
for y, name, v, col, py in ends:
    hero.append(f'<line x1="{HXC[3] + 9}" y1="{py:.1f}" x2="{bx1 + 8}" y2="{y:.1f}" stroke="{col}" stroke-opacity=".55" stroke-width="1.4" stroke-dasharray="2 3"/>')
    hero.append(f'<text x="{bx1 + 14}" y="{y + 7:.1f}" font-size="20" fill="currentColor"><tspan font-weight="700">{v}%</tspan> {name}</text>')
_ser = lambda m: ", ".join(f"{_hv(m, s)}%" for _, _, s, _ in HSET)
out["fig_hero"] = (f'<svg viewBox="36 12 1104 570" role="img" aria-label="Headline image. A line chart of how often the agent picked the skill a request was written for, with that skill installed alone and then among 20, 220 and 1,020 skills: '
                   f'Claude Fable 5.2 {_ser("fable")}; Opus 5.5 {_ser("opus")}; Sonnet {_ser("sonnet")}; Haiku {_ser("haiku")} (Claude Code); GPT-6 Sol {_ser("gpt_sol")}; GPT-6 Astra {_ser("gpt")} (Codex). '
                   f'Some models slip with just 20 skills; alone, the skill is picked most of the time; from about 220 skills the harness starts cutting the skill listing, and the strong models drop too.">'
                   f'<g {FONT}><text x="561" y="47" text-anchor="end" font-size="32" font-weight="600" fill="currentColor">How often the agent picks the skill</text>'
                   f'<circle cx="582" cy="36" r="14" fill="var(--accent)" fill-opacity=".22"/><circle cx="582" cy="36" r="7.5" fill="var(--accent)" stroke="var(--surface)" stroke-width="2.5"/>'
                   f'<text x="603" y="47" font-size="32" font-weight="600" fill="currentColor">a request was written for</text>'
                   f'<text x="50" y="76" font-size="16" fill="currentColor" fill-opacity=".6">120 requests per point. Claude models in Claude Code, GPT models in Codex.</text>'
                   f'{"".join(hero)}'
                   f'</g></svg>')

# --- Fig: how selection works (skills vs MCP tools)
DASH = ' stroke-dasharray="5 4"'
_box = lambda x, y, w, h, col, dash=False, strong=False: (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" stroke="{col}" fill="{col}" '
                                                         f'fill-opacity="{.14 if strong else .07}" stroke-width="{2 if strong else 1.5}"{DASH if dash else ""}/>')
_t2 = lambda x, y, a, b, anchor="middle": (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="14" font-weight="600">{a}</text>'
                                          f'<text x="{x}" y="{y + 19}" text-anchor="{anchor}" font-size="12" fill-opacity=".72">{b}</text>')
out["fig_how"] = f'''<svg viewBox="0 0 900 250" role="img" aria-label="Diagram. The model gets the request together with the skill listing, which holds every skill's name and description within a capped budget, and the MCP tools, which Claude Code lists by name and loads in full on demand. The model then loads a skill, which is a tool call that returns instructions, calls an MCP tool, or uses only built-in tools such as search, read and shell.">
<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="currentColor"/></marker></defs>
{_box(8, 96, 150, 58, "var(--accent)", strong=True)}
{_box(200, 12, 232, 64, "var(--s-sonnet)")}{_box(200, 174, 232, 64, "var(--s-haiku)")}
{_box(476, 96, 118, 58, "currentColor", strong=True)}
{_box(640, 14, 252, 60, "var(--s-sonnet)", strong=True)}{_box(640, 95, 252, 60, "var(--s-haiku)", strong=True)}{_box(640, 176, 252, 60, "var(--band-mid)", dash=True)}
<g {FONT} fill="currentColor">
<text x="83" y="130" text-anchor="middle" font-size="14" font-weight="600">Your request</text>
{_t2(316, 39, "Skill listing", "every name + description, capped")}
{_t2(316, 201, "MCP tools", "names only, details on demand")}
<text x="535" y="122" text-anchor="middle" font-size="14" font-weight="600">Model</text><text x="535" y="140" text-anchor="middle" font-size="12" fill-opacity=".72">decides</text>
{_t2(766, 39, "Load a skill", "a tool call that returns instructions")}
{_t2(766, 120, "Call an MCP tool", "does the job, returns a result")}
{_t2(766, 201, "Neither", "built-in tools: search, read, shell")}
</g>
<g stroke="currentColor" stroke-width="1.5" fill="none" marker-end="url(#ah)">
<line x1="158" y1="125" x2="472" y2="125"/>
<path d="M432,52 C460,52 470,70 500,92"/><path d="M432,198 C460,198 470,180 500,158"/>
<line x1="594" y1="110" x2="636" y2="50"/><line x1="594" y1="125" x2="636" y2="125"/><line x1="594" y1="140" x2="636" y2="200"/>
</g>
</svg>'''

# --- Fig: the experiment in one picture
def dots(x, y, w, h, n, r=2.2):
    # n grey dots in a grid inside the box, the first one replaced by the highlighted target
    import math
    cols = max(1, int(math.ceil(math.sqrt(n * w / h)))); rows_ = int(math.ceil(n / cols))
    dx, dy = w / (cols + 1), h / (rows_ + 1); o = []
    for k in range(n):
        cx, cy = x + dx * (k % cols + 1), y + dy * (k // cols + 1)
        o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="currentColor" fill-opacity=".28"/>')
    return "".join(o)
boxes = [("Alone", "1", 1, 3.2), ("20", "20", 20, 3.0), ("~220", "220", 220, 1.6), ("All", "1,020 skills / 791 tools", 900, 0.9)]
bx = []; X0 = 250; BW = 128; GAP = 14
for k, (lab, sub, n, r) in enumerate(boxes):
    x = X0 + k * (BW + GAP)
    bx.append(f'<rect x="{x}" y="58" width="{BW}" height="112" rx="6" fill="var(--surface)" stroke="currentColor" stroke-opacity=".45" stroke-width="1.3"/>')
    bx.append(dots(x + 4, 62, BW - 8, 104, n - 1, r) if n > 1 else "")   # the target is one of the n
    bx.append(f'<circle cx="{x + BW/2:.1f}" cy="114" r="7" fill="var(--accent)" stroke="var(--surface)" stroke-width="2"/>')
    bx.append(f'<text x="{x + BW/2:.1f}" y="192" text-anchor="middle" font-size="13" font-weight="600" fill="currentColor">{k+1}. {lab}</text>')
    bx.append(f'<text x="{x + BW/2:.1f}" y="209" text-anchor="middle" font-size="11" fill="currentColor" fill-opacity=".7">{sub}</text>')
out["fig_setup"] = f'''<svg viewBox="0 0 980 250" role="img" aria-label="Diagram of the experiment. One request, written for one target skill or tool, is sent in four setups: the target alone, the 20 targets together, about 220 installed, and all of them (1,020 skills or 791 tools). Each run goes to Claude Code with Haiku, Sonnet, Opus or Fable, or to Codex with GPT-6 Astra or GPT-6 Sol. The score is the share of requests where the agent picked the target.">
<defs><marker id="ah2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="currentColor"/></marker></defs>
<g {FONT}>
<rect x="2" y="70" width="210" height="88" rx="6" fill="var(--accent)" fill-opacity=".10" stroke="var(--accent)" stroke-width="2"/>
<text x="107" y="94" text-anchor="middle" font-size="13" font-weight="600" fill="currentColor">1 request</text>
<text x="107" y="114" text-anchor="middle" font-size="11.5" fill="currentColor">“Merge these two PDFs”</text>
<text x="107" y="134" text-anchor="middle" font-size="11" fill="currentColor" fill-opacity=".75">written for one target:</text>
<text x="107" y="150" text-anchor="middle" font-size="11" fill="currentColor" fill-opacity=".75"><tspan fill="var(--accent)" font-weight="600">●</tspan> the pdf skill</text>
<text x="{X0 + 2*(BW+GAP) - GAP/2:.0f}" y="40" text-anchor="middle" font-size="13" font-weight="600" fill="currentColor">the same request in 4 setups</text>
{"".join(bx)}
<rect x="822" y="70" width="156" height="88" rx="6" fill="var(--band-hi)" fill-opacity=".10" stroke="var(--band-hi)" stroke-width="1.6"/>
<text x="900" y="96" text-anchor="middle" font-size="13" font-weight="600" fill="currentColor">Picked the target?</text>
<text x="900" y="118" text-anchor="middle" font-size="12" fill="currentColor"><tspan fill="var(--band-hi)" font-weight="600">yes</tspan> / <tspan fill="var(--band-lo)" font-weight="600">no</tspan></text>
<text x="900" y="142" text-anchor="middle" font-size="11" fill="currentColor" fill-opacity=".75">score = share of yes</text>
<text x="{X0 + 2*(BW+GAP) - GAP/2:.0f}" y="236" text-anchor="middle" font-size="11.5" fill="currentColor" fill-opacity=".75">each run: Claude Code (Haiku, Sonnet, Opus, Fable) or Codex (GPT-6 Astra, GPT-6 Sol)</text>
</g>
<g stroke="currentColor" stroke-width="1.5" fill="none" marker-end="url(#ah2)">
<line x1="212" y1="114" x2="246" y2="114"/>
<line x1="{X0 + 4*BW + 3*GAP}" y1="114" x2="818" y2="114"/>
</g>
</svg>'''

# --- Fig: skills curve (E1)
e1 = {(r["model"], r["setup"]): r for r in rd("e1_rates.csv")}
S = ["alone", "pack20", "crowd200", "crowd1000"]
ser = []
MN = (("fable", "Fable"), ("opus", "Opus"), ("sonnet", "Sonnet"), ("haiku", "Haiku"), ("gpt", "GPT-6 Astra"), ("gpt_sol", "GPT-6 Sol"))
def e1ci(m, s):   # request-cluster interval; Wilson where every run succeeded (resampling cannot produce a failure there)
    r = e1[(m, s)]; k = ("wilson_lo", "wilson_hi") if r["target_selected"] == r["n"] else ("req_boot_lo", "req_boot_hi")
    return (100 * F(r[k[0]]), 100 * F(r[k[1]]))
for m, nm in MN:
    ser.append(dict(name=nm, tip=f"{nm} ({'Codex' if m.startswith('gpt') else 'Claude Code'})", short=nm, color=COL[nm], dash=(m == "gpt_sol"),
                    values=[100 * F(e1[(m, s)]["rate"]) for s in S], ci=[e1ci(m, s) for s in S]))
out["fig_skills"] = line_chart(ser, ["Target alone", "20 skills", "220 skills", "1,020 skills"],
    "Line chart: share of requests where the designated skill was selected, for the target alone, 20, 220 and 1,020 skills installed. "
    + ", ".join(f"{nm} " + ", ".join(f"{100 * F(e1[(m, s)]['rate']):.0f}" for s in S) for m, nm in MN) + " percent.")

# --- Fig: skills fade, tools bend (Claude, non-browser tools)
e2 = {(r["model"], r["setup"]): r for r in rd("e2_mcp_rates.csv")}
M = ["mcp_alone", "mcp_pack20", "mcp_crowd200", "mcp_crowdall"]
ser = []
CL3 = (("fable", "Fable"), ("opus", "Opus"), ("sonnet", "Sonnet"), ("haiku", "Haiku"), ("gpt_sol", "GPT-6 Sol"))
for m, nm in CL3:
    ser.append(dict(name=nm, tip=f"{nm} skills", short=f"{nm} skills", color=COL[nm], cls="s-skill", values=[100 * F(e1[(m, s)]["rate"]) for s in S],
                    ci=[e1ci(m, s) for s in S]))
    ser.append(dict(name=f"{nm} MCP tools", short=f"{nm} tools", color=COL[nm], dash=True, nolegend=True, cls="s-tool",
                    values=[100 * F(e2[(m, s)]["nonbrowser_rate"]) for s in M],
                    ci=[(100 * F(e2[(m, s)]["nonbrowser_req_lo"]), 100 * F(e2[(m, s)]["nonbrowser_req_hi"])) for s in M]))
_tl = lambda m: ", ".join(f"{100 * F(e2[(m, s)]['nonbrowser_rate']):.0f}" for s in M)
out["fig_fade"] = line_chart(ser, ["Alone", "20 installed", "~220 installed", "All installed"], title="Skills (solid) vs single-step MCP tools (dashed)", aria=
    "Line chart for the target alone, 20, about 220 and all installed. Skills, solid lines: "
    + ", ".join(f"{nm} " + ", ".join(f"{100 * F(e1[(m, s)]['rate']):.0f}" for s in S) for m, nm in CL3) + " percent. Single-step MCP tools, dashed: "
    + ", ".join(f"{nm} {_tl(m)}" for m, nm in CL3) + " percent.")

# --- Fig: what happened on misses at 1,020 skills
segs = [("Designated skill", "target"), ("Equivalent alternative", "eq"), ("Other alternative", "alt"), ("No skill detected, finished", "none"), ("No skill detected, hit turn limit", "cap")]
rows = []
for m, nm in (("haiku", "Haiku"), ("sonnet", "Sonnet"), ("opus", "Opus"), ("fable", "Fable"), ("gpt", "GPT-6 Astra"), ("gpt_sol", "GPT-6 Sol")):
    r = e1[(m, "crowd1000")]; n = F(r["n"])
    vals = [F(r["target_selected"]), F(r["miss_alt_equivalent"]), F(r["miss_alt_related"]) + F(r["miss_alt_inappropriate"]) + F(r["miss_alt_unassessable"]),
            F(r["miss_no_skill_completed"]), F(r["miss_no_skill_turn_limit"])]
    rows.append((nm, [100 * v / n for v in vals], int(n)))
x0, x1 = 112, 690; bw = x1 - x0; parts = []
leg = []; lx = x0
for n_, (lab, k) in enumerate(segs):
    if n_ == 3: lx = x0
    ly = 8 if n_ < 3 else 28
    leg.append(f'<rect x="{lx}" y="{ly}" width="12" height="12" rx="2" fill="var(--seg-{k})"/>' + (f'<rect x="{lx}" y="{ly}" width="12" height="12" rx="2" fill="url(#hatch)"/>' if k == "cap" else "") + f'<text x="{lx+17}" y="{ly+10}" font-size="11.5" fill="currentColor">{lab}</text>')
    lx += 34 + 6.6 * len(lab)
for j, (nm, vals, n) in enumerate(rows):
    y = 60 + j * 50; cx = x0
    parts.append(f'<text x="{x0-10}" y="{y+21}" text-anchor="end" font-size="13" font-weight="600" fill="currentColor">{nm}</text>')
    for (lab, k), v in zip(segs, vals):
        wv = bw * v / 100
        if wv <= 0: continue
        parts.append(f'<rect x="{cx+1:.1f}" y="{y}" width="{max(0,wv-2):.1f}" height="30" fill="var(--seg-{k})"><title>{nm}: {lab} {v:.1f}%</title></rect>')
        if k == "cap": parts.append(f'<rect x="{cx+1:.1f}" y="{y}" width="{max(0,wv-2):.1f}" height="30" fill="url(#hatch)" pointer-events="none"/>')
        if wv > 42: parts.append(f'<text x="{cx+wv/2:.1f}" y="{y+20}" text-anchor="middle" font-size="12" font-weight="600" fill="var(--on-seg-{k})">{v:.0f}%</text>')
        cx += wv
    parts.append(f'<text x="{x1+6}" y="{y+20}" font-size="11" fill="currentColor" fill-opacity=".7">n={n}</text>')
_ma = ". ".join(f"{nm}: " + ", ".join(f"{v:.0f}" for v in vals) for nm, vals, _ in rows)
out["fig_misses"] = f'''<svg viewBox="0 0 740 {66 + 50 * len(rows)}" role="img" aria-label="Stacked bars at 1,020 skills, in percent: designated skill, equivalent alternative, other alternative, no skill detected and finished, no skill detected and hit the turn limit. {_ma}.">
<defs><pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="currentColor" stroke-opacity=".35" stroke-width="2"/></pattern></defs>
<g {FONT}>{"".join(leg)}{"".join(parts)}</g></svg>'''

# --- Fig: mixed scenarios (sequential ramp: load level), request-weighted rates with 95% intervals
ec = {(r["model"], r["series"], r["setup"]): r for r in rd("e3_chart_rates.csv")}
groups = []
for m, nm in (("sonnet", "Sonnet"),):
    for series, lab in (("skill requests", "Skill requests"), ("single-step tool requests", "Tool requests")):
        groups.append((lab, "", [ec[(m, series, st)] for st in ("single component", "mixed_larger")]))
W, Hh = 720, 340; L, T, Bm = 50, 40, 62; pw = W - L - 20; ph = Hh - T - Bm
Y = lambda v: T + ph * (1 - v / 100)
gp = []; gw = pw / len(groups); bwid = 64
for v in (0, 25, 50, 75, 100):
    gp.append(f'<line x1="{L}" y1="{Y(v):.1f}" x2="{L+pw}" y2="{Y(v):.1f}" stroke="currentColor" stroke-opacity="{.35 if v==0 else .12}"/><text x="{L-8}" y="{Y(v)+4:.1f}" text-anchor="end" font-size="11.5" fill="currentColor" fill-opacity=".7">{v}%</text>')
labs = ["Installed alone", "In the mix"]
lx = L
for k, lab in enumerate(labs):
    gp.append(f'<rect x="{lx}" y="10" width="12" height="12" rx="2" fill="var(--seq{2*k+1})"/><text x="{lx+17}" y="20" font-size="11.5" fill="currentColor">{lab}</text>'); lx += 34 + 6.4 * len(lab)
gp.append(f'<text x="{lx+4}" y="20" font-size="11.5" fill="currentColor" fill-opacity=".75">whiskers: 95% CI</text>')
for gi, (nm, kind, rows) in enumerate(groups):
    cx = L + gw * gi + gw / 2 - len(rows) / 2 * bwid - 3
    for k, r in enumerate(rows):
        v, lo, hi = 100 * F(r["rate"]), 100 * F(r["req_lo"]), 100 * F(r["req_hi"])
        x = cx + k * (bwid + 3); y = Y(v); xm = x + bwid / 2
        gp.append(f'<path d="M{x:.1f},{Y(0):.1f} V{y+4:.1f} Q{x:.1f},{y:.1f} {x+4:.1f},{y:.1f} H{x+bwid-4:.1f} Q{x+bwid:.1f},{y:.1f} {x+bwid:.1f},{y+4:.1f} V{Y(0):.1f} Z" fill="var(--seq{2*k+1})"><title>{nm} {kind}, {labs[k]}: {v:.1f}% (95% CI {lo:.0f}–{hi:.0f}%)</title></path>')
        gp.append(f'<path d="M{xm:.1f},{Y(hi):.1f} V{Y(lo):.1f} M{xm-4:.1f},{Y(hi):.1f} H{xm+4:.1f} M{xm-4:.1f},{Y(lo):.1f} H{xm+4:.1f}" stroke="currentColor" stroke-opacity=".7" stroke-width="1.3" fill="none"/>')
        gp.append(f'<text x="{xm:.1f}" y="{Y(hi)-5:.1f}" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">{v:.0f}%</text>')
    gp.append(f'<text x="{L+gw*gi+gw/2:.1f}" y="{T+ph+20}" text-anchor="middle" font-size="12.5" font-weight="600" fill="currentColor">{nm}</text><text x="{L+gw*gi+gw/2:.1f}" y="{T+ph+37}" text-anchor="middle" font-size="12" fill="currentColor" fill-opacity=".8">{kind}</text>')
_ml = lambda m, se: " and ".join(f"{100 * F(ec[(m, se, st)]['rate']):.0f}" for st in ("single component", "mixed_larger"))
out["fig_mix"] = f'<svg viewBox="0 0 {W} {Hh}" role="img" aria-label="Bars with 95% intervals, Sonnet in Claude Code, installed alone and in the mix of 400 skills and 791 tools. Skill requests: {_ml("sonnet", "skill requests")} percent. Single-step tool requests: {_ml("sonnet", "single-step tool requests")} percent."><g {FONT}>{"".join(gp)}</g></svg>'

# --- Fig: forest plot, paired change versus "alone" (percentage points, 95% CI by request-cluster bootstrap)
pv = rd("paired_vs_alone.csv")
SIZE = {"pack20": "20", "crowd200": "~220", "crowd1000": "1,020", "mcp_pack20": "20", "mcp_crowd200": "~220", "mcp_crowdall": "791"}
NM = {"haiku": "Haiku", "sonnet": "Sonnet", "opus": "Opus", "fable": "Fable", "gpt": "GPT-6 Astra", "gpt_sol": "GPT-6 Sol"}
# One block per model: three rows (20, ~220, all installed), each with the skills change (filled dot) and the tools change
# (hollow dot) on the same axis, so skills and tools can be compared model by model.
HARN = {"haiku": "Claude Code", "sonnet": "Claude Code", "opus": "Claude Code", "fable": "Claude Code", "gpt": "Codex", "gpt_sol": "Codex"}
PV = {(r["experiment"], r["model"], r["to_setup"]): r for r in pv}
TOOLS_EXP = "E2 MCP single-step tools"
LEVELS = [("20 installed", "pack20", "mcp_pack20"), ("~220 installed", "crowd200", "mcp_crowd200"), ("all installed", "crowd1000", "mcp_crowdall")]
FOREST_M = [m for m in ("haiku", "sonnet", "opus", "fable", "gpt", "gpt_sol")]
W = 790; x0, x1 = 225, 575; X = lambda d: x0 + (x1 - x0) * (d + 100) / 110
rows_svg = []; y = 62
rows_svg.append(f'<circle cx="{x0}" cy="14" r="5.5" fill="currentColor" stroke="currentColor" stroke-width="2"/><text x="{x0+12}" y="18" font-size="12" fill="currentColor">skills (all = 1,020)</text>'
                f'<circle cx="{x0+150}" cy="14" r="5.5" fill="var(--surface)" stroke="currentColor" stroke-width="2"/><text x="{x0+162}" y="18" font-size="12" fill="currentColor">single-step MCP tools (all = 791)</text>')
for v in (-100, -75, -50, -25, 0):
    rows_svg.append(f'<text x="{X(v):.1f}" y="46" text-anchor="middle" font-size="11" fill="currentColor" fill-opacity=".7">{v:+d}</text>'.replace("+0", "0"))
rows_svg.append(f'<text x="{x1+14}" y="46" font-size="11" fill="currentColor" fill-opacity=".7">skills</text><text x="{x1+118}" y="46" font-size="11" fill="currentColor" fill-opacity=".7">tools</text>')
grid_top = y - 8
def _mark(r, col, filled, lab):
    d, lo, hi = (100 * F(r[k]) for k in ("diff", "req_lo", "req_hi"))
    return (f'<line x1="{X(lo):.1f}" y1="{y}" x2="{X(hi):.1f}" y2="{y}" stroke="{col}" stroke-width="2.5" stroke-linecap="round" stroke-opacity="{1 if filled else .55}"/>'
            f'<circle cx="{X(d):.1f}" cy="{y}" r="5.5" fill="{col if filled else "var(--surface)"}" stroke="{col}" stroke-width="2"><title>{lab}: {d:+.1f} pp (95% CI {lo:+.1f} to {hi:+.1f}), {r["n_pairs"]} paired requests</title></circle>')
def _num(r, x):
    d, lo, hi = (100 * F(r[k]) for k in ("diff", "req_lo", "req_hi"))
    return f'<text x="{x}" y="{y+4}" font-size="11.5" fill="currentColor"><tspan font-weight="600">{d:+.0f}</tspan> [{lo:+.0f}, {hi:+.0f}]</text>'.replace("+0]", "0]").replace("[+0,", "[0,").replace(">+0<", ">0<")
for m in FOREST_M:
    col = COL[NM[m]]
    rows_svg.append(f'<text x="12" y="{y+4}" font-size="12.5" font-weight="600" fill="currentColor">{NM[m]}</text>'
                    f'<text x="12" y="{y+20}" font-size="11" fill="currentColor" fill-opacity=".7">{HARN[m]}</text>')
    for lab, sk, tl in LEVELS:
        rs, rt = PV.get(("E1 skills", m, sk)), PV.get((TOOLS_EXP, m, tl))
        if rt and rt["n_pairs"] == "24": rt = None
        rows_svg.append(f'<text x="{x0-12}" y="{y+4}" text-anchor="end" font-size="11.5" fill="currentColor" fill-opacity=".8">{lab}</text>')
        if rt: rows_svg.append(_mark(rt, col, False, f"{NM[m]}, MCP tools, {lab}") + _num(rt, x1 + 118))
        if rs: rows_svg.append(_mark(rs, col, True, f"{NM[m]}, skills, {lab}") + _num(rs, x1 + 14))
        y += 21
    y += 13
grid = "".join(f'<line x1="{X(v):.1f}" y1="{grid_top}" x2="{X(v):.1f}" y2="{y-12}" stroke="currentColor" stroke-opacity="{.45 if v==0 else .1}" stroke-width="{1.5 if v==0 else 1}"/>' for v in (-100, -75, -50, -25, 0))
rows_svg.append(f'<text x="{(x0+x1)/2:.1f}" y="{y+6}" text-anchor="middle" font-size="11.5" fill="currentColor" fill-opacity=".75">change from the target alone, in percentage points (same requests in both setups)</text>')
_fl = lambda exp, m: ", ".join(f"{100 * F(PV[(exp, m, st)]['diff']):+.0f}" for st in (("pack20", "crowd200", "crowd1000") if exp == "E1 skills" else ("mcp_pack20", "mcp_crowd200", "mcp_crowdall")) if (exp, m, st) in PV and PV[(exp, m, st)]["n_pairs"] != "24")
_aria = ("Forest plot of paired changes versus the target alone, in percentage points, with 95% confidence intervals, one block per model, at 20, about 220 and all installed. "
         + " ".join(f"{NM[m]}: skills {_fl('E1 skills', m)}" + (f", MCP tools {_fl(TOOLS_EXP, m)}." if _fl(TOOLS_EXP, m) else ", MCP tools not measured.") for m in FOREST_M))
out["fig_forest"] = (f'<svg viewBox="0 0 {W} {y+20}" role="img" aria-label="{_aria}">'
                     f'<g {FONT}>{grid}{"".join(rows_svg)}</g></svg>')

# --- Fig: which skills kept being selected (Sonnet): an arrow per skill from "alone" to "with 1,020 skills",
#     grouped by where the skill ends up. Diverging scheme: teal (kept), grey (sometimes), red-orange (rarely); validated.
pt = [r for r in rd("e1_per_target.csv") if r["model"] == "sonnet"]
frac = lambda s: (int(s.split("/")[0]), int(s.split("/")[1]))
for r in pt:
    r["ka"], r["na"] = frac(r["alone"]); r["kc"], r["nc"] = frac(r["crowd1000"])
    r["a"], r["c"] = 100 * r["ka"] / r["na"], 100 * r["kc"] / r["nc"]
bands = [("Kept being selected", "two-thirds of runs or more", lambda c: c >= 200 / 3 - 1e-9, "hi"),
         ("Sometimes", "a third to two-thirds of runs", lambda c: 100 / 3 - 1e-9 <= c < 200 / 3 - 1e-9, "mid"),
         ("Rarely or never", "under a third of runs", lambda c: c < 100 / 3 - 1e-9, "lo")]
W = 760; x0, x1 = 200, 600; sc = (x1 - x0) / 100; X = lambda v: x0 + v * sc
defs = "".join(f'<marker id="dbh-{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="var(--band-{k})"/></marker>' for k in ("hi", "mid", "lo"))
parts = []
# legend: a worked example of one arrow
ly = 14
parts.append(f'<circle cx="{x0}" cy="{ly}" r="5.5" fill="currentColor"/>'
             f'<line x1="{x0+60}" y1="{ly}" x2="{x0+8}" y2="{ly}" stroke="currentColor" stroke-width="2" marker-end="url(#dbh-ex)"/>'
             f'<circle cx="{x0+66}" cy="{ly}" r="5" fill="var(--surface)" stroke="currentColor" stroke-width="2"/>'
             f'<text x="{x0+82}" y="{ly+4}" font-size="11.5" fill="currentColor">arrow: from the skill alone (hollow) to the same skill among 1,020 others (filled)</text>')
defs += '<marker id="dbh-ex" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="currentColor"/></marker>'
y = 44
for v in (0, 25, 50, 75, 100):
    parts.append(f'<text x="{X(v):.1f}" y="{y}" text-anchor="middle" font-size="11" fill="currentColor" fill-opacity=".7">{v}%</text>')
parts.append(f'<text x="{x1+34}" y="{y}" font-size="11" fill="currentColor" fill-opacity=".7">alone → 1,020</text>')
grid_top = y + 8; y += 26
DB_GROUPS = []
for name, sub, test, k in bands:
    rows = sorted([r for r in pt if test(r["c"])], key=lambda r: (-r["c"], -r["a"], r["target"]))
    DB_GROUPS.append((name, rows))
    parts.append(f'<rect x="12" y="{y-9}" width="4" height="13" rx="1" fill="var(--band-{k})"/>'
                 f'<text x="22" y="{y+2}" font-size="12.5" font-weight="600" fill="currentColor">{name}<tspan font-weight="400" fill-opacity=".7"> · {sub} with 1,020 skills ({len(rows)})</tspan></text>')
    y += 22
    for r in rows:
        xa, xc = X(r["a"]), X(r["c"]); col = f"var(--band-{k})"
        tip = xc + 8 if xa > xc else xc - 8
        # every change gets an arrowhead; a skill whose two dots coincide did not change
        arrow = (f'<line x1="{xa:.1f}" y1="{y}" x2="{tip:.1f}" y2="{y}" stroke="{col}" stroke-width="2.2" marker-end="url(#dbh-{k})"/>' if abs(xa - xc) > 0.5 else "")
        parts.append(f'<text x="{x0-14}" y="{y+4}" text-anchor="end" {MONO} font-size="11.5" fill="currentColor">{r["target"]}</text>' + arrow +
                     f'<circle cx="{xa:.1f}" cy="{y}" r="5" fill="var(--surface)" stroke="{col}" stroke-width="2"><title>{r["target"]} alone: {r["a"]:.0f}% ({r["ka"]} of {r["na"]})</title></circle>'
                     f'<circle cx="{xc:.1f}" cy="{y}" r="5.5" fill="{col}"><title>{r["target"]} with 1,020 skills: {r["c"]:.0f}% ({r["kc"]} of {r["nc"]})</title></circle>'
                     f'<text x="{x1+34}" y="{y+4}" font-size="11.5" fill="currentColor" fill-opacity=".75">{r["a"]:.0f}% → <tspan font-weight="600" fill-opacity="1">{r["c"]:.0f}%</tspan></text>')
        y += 21
    y += 12
grid = "".join(f'<line x1="{X(v):.1f}" y1="{grid_top}" x2="{X(v):.1f}" y2="{y-14}" stroke="currentColor" stroke-opacity=".1"/>' for v in (0, 25, 50, 75, 100))
out["fig_dumbbell"] = (f'<svg viewBox="0 0 {W} {y}" role="img" aria-label="Arrow chart for Sonnet: each skill from installed alone to installed among 1,020 others, 6 runs each, grouped by where it ends up. '
                       + " ".join(f'{name}: ' + (", ".join(f'{r["target"]} {r["a"]:.0f} to {r["c"]:.0f}' for r in rows_) or "none") + "." for name, rows_ in DB_GROUPS)
                       + ' Values in percent.">'
                       f'<defs>{defs}</defs><g {FONT}>{grid}{"".join(parts)}</g></svg>')

# --- Fig: toy softmax, share of attention left for the target skill (illustration, not data)
M = 20.0   # target matches the request 20x better than an unrelated skill (score gap ln 20)
toy = [("Alone (1 skill)", 0, 0), ("20 skills", 19, 0), ("220 skills", 219, 0), ("1,020 skills", 1019, 0), ("1,020 incl. 16 look-alikes", 1003, 16)]
segs_a = [("Target skill", "target"), ("Look-alikes (match as well as the target)", "alt"), ("Other skills", "none")]
x0, x1 = 196, 636; bw = x1 - x0; pa = []; lx = x0
for lab, k in segs_a:
    pa.append(f'<rect x="{lx}" y="8" width="12" height="12" rx="2" fill="var(--seg-{k})"/><text x="{lx+17}" y="18" font-size="11.5" fill="currentColor">{lab}</text>'); lx += 34 + 6.3 * len(lab)
for j, (lab, n_other, n_look) in enumerate(toy):
    tot = M + n_other + M * n_look
    vals = [100 * M / tot, 100 * M * n_look / tot, 100 * n_other / tot]
    y = 40 + j * 40; cx = x0
    pa.append(f'<text x="{x0-10}" y="{y+17}" text-anchor="end" font-size="12.5" fill="currentColor">{lab}</text>')
    for (sl, k), v in zip(segs_a, vals):
        wv = bw * v / 100
        if wv <= 0: continue
        pa.append(f'<rect x="{cx+1:.1f}" y="{y}" width="{max(2.5, wv-2):.1f}" height="26" fill="var(--seg-{k})"><title>{lab}: {sl} {v:.1f}%</title></rect>')
        if wv > 46: pa.append(f'<text x="{cx+wv/2:.1f}" y="{y+17}" text-anchor="middle" font-size="11.5" font-weight="600" fill="var(--on-seg-{k})">{v:.0f}%</text>')
        cx += wv
    pa.append(f'<text x="{x1+10}" y="{y+17}" font-size="12" fill="currentColor">target <tspan font-weight="600">{vals[0]:.1f}%</tspan></text>')
pa.append(f'<text x="{x0}" y="{40 + 40*len(toy) + 8}" font-size="11.5" fill="currentColor" fill-opacity=".75">Illustrative arithmetic, not a measurement and not a model of these agents.</text>')
out["fig_attn"] = (f'<svg viewBox="0 0 740 {62 + 40*len(toy)}" role="img" aria-label="Toy model, not data. If the target skill gets 20 times the weight of an unrelated skill before normalising, its share of attention is 100 percent alone, 51 percent with 20 skills, 8 percent with 220, 2 percent with 1,020, and 1.5 percent with 1,020 skills of which 16 look-alikes get the same weight as the target. The look-alikes then take 24 percent.">'
                   f'<g {FONT}>{"".join(pa)}</g></svg>')

out["fig_weight"] = open(os.path.join(B, "fig_weight.svg")).read()   # the repo-survey chart, drawn once from weight.json
json.dump(out, open(os.path.join(B, "figs.json"), "w"))
print("figures:", list(out))
