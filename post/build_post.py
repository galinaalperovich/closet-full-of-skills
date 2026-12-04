"""Assemble the post: skills-mcp-post.html (figures from figs.json; numbers read from analysis/derived and listing/)."""
import json, os, re
B = os.path.dirname(os.path.abspath(__file__))
fig = json.load(open(os.path.join(B, "figs.json")))
# the headline chart again in Result 1: same drawing, its gradient ids renamed so the page has no duplicate ids
fig["fig_hero2"] = fig["fig_hero"].replace('id="heroCut"', 'id="heroCut2"').replace("url(#heroCut)", "url(#heroCut2)").replace('id="heroOk"', 'id="heroOk2"').replace("url(#heroOk)", "url(#heroOk2)")
assert "heroCut2" in fig["fig_hero2"] and "heroOk2" in fig["fig_hero2"]
t = open(os.path.join(B, "post.tpl.html")).read(); css = t[t.index("<style>") + 7:t.index("</style>")]
css = css.replace("--s-haiku:#f0a050; --s-sonnet:#8aa6ff; --s-gpt:#5fd39a", "--s-haiku:#cf7c2e; --s-sonnet:#6f8be6; --s-gpt:#2fa86f; --s-fable:#d867a8; --s-opus:#a98af0;"
  " --seg-target:#4fc1b9; --on-seg-target:#0d1f1e; --seg-eq:#2c7a75; --on-seg-eq:#e5e8eb; --seg-alt:#6b7681; --on-seg-alt:#ffffff; --seg-none:#3a434b; --on-seg-none:#e5e8eb; --seg-cap:#3a434b; --on-seg-cap:#e5e8eb;"
  " --seq1:#2a5a57; --seq2:#3f938c; --seq3:#7fd3cc; --band-hi:#22a094; --band-mid:#8b949e; --band-lo:#e4664c;"
  " --row-good:rgba(34,160,148,.17); --row-bad:rgba(228,102,76,.17); --row-warn:rgba(240,190,60,.17); --box-bg:rgba(79,193,185,.08)")
css = css.replace("--s-haiku:#b35c00; --s-sonnet:#3157c4; --s-gpt:#0f7a4a;", "--s-haiku:#b35c00; --s-sonnet:#3157c4; --s-gpt:#0f7a4a; --s-fable:#a8257a; --s-opus:#6d3fc0;"
  " --seg-target:#0f6e6a; --on-seg-target:#ffffff; --seg-eq:#7fbcb7; --on-seg-eq:#0d1f1e; --seg-alt:#8a949e; --on-seg-alt:#ffffff; --seg-none:#d9dee2; --on-seg-none:#1d2126; --seg-cap:#d9dee2; --on-seg-cap:#1d2126;"
  " --seq1:#a9d6d2; --seq2:#4f9e98; --seq3:#0b4f4c; --band-hi:#00897b; --band-mid:#8a949e; --band-lo:#c4432b;"
  " --row-good:rgba(0,137,123,.11); --row-bad:rgba(196,67,43,.10); --row-warn:rgba(235,175,20,.20); --box-bg:rgba(15,110,106,.05);")
assert css.count("--seg-target") == 3, css.count("--seg-target")
css += """
.matrix td{min-width:13rem} .matrix td b{display:block;font-weight:600;margin-top:.35rem} .matrix td b:first-child{margin-top:0}
.note{font:.88rem/1.55 var(--sans);color:var(--muted)}
.callout{border-left:3px solid var(--accent);padding:.2rem 0 .2rem .9rem;font-style:italic}
.tldr{font-style:normal;font-weight:600}
.take{color:var(--accent)} .muted{color:var(--muted);font-weight:400}
ul.plain{list-style:none;padding-left:0} ul.plain li{margin:.35rem 0}
b.take[id]{scroll-margin-top:1.2rem}
table.mixtab tr.sec td{font:600 .9rem/1.4 var(--sans);background:var(--box-bg);color:var(--accent);padding-top:.55rem}
table.mixtab tr.cmp td{color:var(--muted);font-style:italic} table.mixtab tr.mix td{background:var(--row-warn)}
.hl-name{color:var(--accent);background:var(--box-bg);border:2px solid var(--accent);border-radius:8px;padding:0 .35em}
.mk-ok{color:#2e8540;font-weight:600} .mk-no{color:var(--warn);font-weight:600} .marks{font-family:var(--mono);letter-spacing:.06em}
table.eqcols{table-layout:fixed;width:100%} table.eqcols th:first-child,table.eqcols td:first-child{width:22%}
.chartctl{display:flex;gap:.5rem;flex-wrap:wrap;margin:.2rem 0 .4rem;font:.88rem/1.4 var(--sans)}
.chartctl button{font:inherit;border:1.5px solid var(--line);background:var(--surface);color:var(--fg);border-radius:999px;padding:.25rem .8rem;cursor:pointer}
.chartctl button[aria-pressed="true"]{border-color:var(--accent);color:var(--accent);font-weight:600}
figure.hide-skills .s-skill, figure.hide-tools .s-tool{display:none}
.toc{border:1px solid var(--line);border-radius:6px;background:var(--surface);padding:.7rem 1rem;font:.9rem/1.5 var(--sans)}
.toc summary{cursor:pointer;font-weight:600} .toc ol{margin:.4rem 0 0;padding-left:1.3rem} .toc ol ol{margin:.15rem 0 .25rem;padding-left:1.1rem;font-size:.95em}
.toc li+li{margin-top:.12rem} .toc a{text-decoration:none} .toc a:hover{text-decoration:underline}
h2[id],h3[id]{scroll-margin-top:1rem}
.ci{color:var(--muted);opacity:.72;font-size:.85em;white-space:nowrap}
tr.row-good td{background:var(--row-good)} tr.row-bad td{background:var(--row-bad)} tr.row-warn td{background:var(--row-warn)}
article>.byline{margin:-.3rem 0 .6rem}
figure.hero{margin:.2rem 0 1.4rem;border:1.5px solid var(--line);border-radius:14px;background:var(--surface);padding:.9rem .6rem .5rem}
details.fold{margin:2rem 0 0} details.fold>summary{cursor:pointer} details.fold>summary>h2{display:inline-block;margin:0;vertical-align:middle}
details.fold[open]>summary{margin-bottom:1rem} details.fold>summary::marker{color:var(--muted)}
figcaption{font-style:italic}
.tcap{font:italic .85rem/1.5 var(--sans);color:var(--muted);margin:1.4rem 0 .45rem}
.capn{font-weight:600}
li.hl{background:var(--row-warn);border-radius:4px;padding:.15rem .4rem;margin-left:-.4rem}
.repobox{border:2px solid var(--accent);border-radius:8px;background:var(--box-bg);padding:.6rem 1rem;margin:.4rem 0 .2rem;font:.95rem/1.55 var(--sans)}
.repobox div+div{margin-top:.45rem} .repobox .lbl{font-weight:600} .repobox .soon{color:var(--muted);font-style:italic}
.update{font:.88rem/1.55 var(--sans);color:var(--muted);border-left:3px solid var(--line);padding:.1rem 0 .1rem .8rem}
@media (max-width:760px){td.n .ci{display:block;margin-top:.1rem} td.n,th.n{white-space:normal} th,td{padding:.45rem .5rem}}
.chart-tip{position:fixed;left:0;top:0;z-index:50;pointer-events:none;opacity:0;transition:opacity .12s;max-width:320px;padding:.45rem .65rem;border:1px solid var(--line);border-radius:6px;background:var(--surface);color:var(--fg);font:.82rem/1.45 var(--sans);box-shadow:0 4px 14px rgba(0,0,0,.14)}
.chart-tip .hd{font-weight:600;margin-bottom:.15rem}
.chart-tip .sw{display:inline-block;width:.7em;height:.7em;border-radius:2px;margin-right:.45em;vertical-align:-.05em}
figure svg [data-tip]{transition:opacity .12s}
figure svg.dim [data-tip]:not(.on){opacity:.35}
figure svg:focus-visible{outline:2px solid var(--accent);outline-offset:4px}

.warning{border-left:3px solid var(--warn);padding:.3rem 0 .3rem .9rem}
.dek{font:1.2rem/1.45 var(--serif);color:var(--muted);margin:.3rem 0 .9rem}
.formula{text-align:center;font:1.15rem/1.6 var(--serif);margin:1.1rem 0;overflow-x:auto}
"""
A = lambda url, text: f'<a href="{url}">{text}</a>'
L = {
 "cc_skills": "https://code.claude.com/docs/en/skills.md", "codex_skills": "https://learn.chatgpt.com/docs/build-skills", "spec": "https://agentskills.io/specification",
 "anth_skills": "https://github.com/anthropics/skills", "sickn33": "https://github.com/sickn33/agentic-awesome-skills", "ragmcp": "https://arxiv.org/abs/2505.03275",
 "toolsearch": "https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool", "advtool": "https://anthropic.com/engineering/advanced-tool-use",
 "cursor40": "https://forum.cursor.com/t/tools-limited-to-40-total/67976", "spence": "https://scottspence.com/posts/how-to-make-claude-code-skills-activate-reliably",
 "cc_budget": "https://code.claude.com/docs/en/settings-reference#skilllistingbudgetfraction", "cc_env": "https://code.claude.com/docs/en/env-vars.md", "spence2": "https://scottspence.com/posts/measuring-claude-code-skill-activation-with-sandboxed-evals",
 "romanov": "https://towardsdatascience.com/a-session-start-hook-raised-claude-code-skill-firing-from-15-to-62/",
 "seleznov": "https://medium.com/@ivan.seleznov1/why-claude-code-skills-dont-activate-and-how-to-fix-it-86f679409af1", "crosley": "https://blakecrosley.com/blog/skills-my-agent-could-not-see",
 "livemcp": "https://arxiv.org/abs/2508.01780", "livemcp_gh": "https://github.com/icip-cas/LiveMCPBench", "ghmcp": "https://github.com/github/github-mcp-server",
 "cdt": "https://github.com/ChromeDevTools/chrome-devtools-mcp", "pwmcp": "https://github.com/microsoft/playwright-mcp", "trending": "https://github.com/trending?since=monthly",
 "price": "https://developers.openai.com/api/docs/models/gpt-6-astra.md", "price_sol": "https://developers.openai.com/api/docs/models/gpt-6-sol.md",
 "vaswani": "https://arxiv.org/abs/1706.03762", "lost": "https://arxiv.org/abs/2307.03172", "ruler": "https://arxiv.org/abs/2404.06654",
 "nolima": "https://arxiv.org/abs/2502.05167", "rot": "https://research.trychroma.com/context-rot", "ssmax": "https://arxiv.org/abs/2501.19399",
 "ctxeng": "https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents", "repo": "https://github.com/galinaalperovich/closet-full-of-skills", "fitroom": "https://github.com/galinaalperovich/fitting-room-skill", "fitdemo": "https://galinaalperovich.github.io/fitting-room-skill/demo-report/report/", "r_meth": "https://github.com/galinaalperovich/closet-full-of-skills/blob/main/METHODOLOGY.md", "r_listing": "https://github.com/galinaalperovich/closet-full-of-skills/tree/main/listing",
 "r_prompts": "https://github.com/galinaalperovich/closet-full-of-skills/blob/main/skills/prompts.json", "r_judge": "https://github.com/galinaalperovich/closet-full-of-skills/blob/main/analysis/alt_judge_prompt.md",
 "r_cost": "https://github.com/galinaalperovich/closet-full-of-skills/blob/main/analysis/derived/cost_by_batch.csv", "contextbolt": "https://contextbolt.com/blog/too-many-mcp-servers/", "uber": "https://www.uber.com/us/en/blog/optimizing-ubers-agent-skills/", "skills_mcp": "https://claude.com/resources/articles/skills-over-mcp-tasks-and-more", "davila7": "https://github.com/davila7/claude-code-templates",
 "i81081": "https://github.com/anthropics/claude-code/issues/81081", "i56710": "https://github.com/anthropics/claude-code/issues/56710", "i64606": "https://github.com/anthropics/claude-code/issues/64606",
 "i10768": "https://github.com/anthropics/claude-code/issues/10768", "c19679": "https://github.com/openai/codex/issues/19679", "r_cc": "https://www.reddit.com/r/ClaudeCode/comments/1qo0s2b/",
 "r_hell": "https://www.reddit.com/r/claudeskills/comments/1w2a45r/", "fsck": "https://blog.fsck.com/2025/12/17/claude-code-skills-not-triggering",
 "i6915": "https://github.com/anthropics/claude-code/issues/6915", "i7328": "https://github.com/anthropics/claude-code/issues/7328", "i37793": "https://github.com/anthropics/claude-code/issues/37793",
 "i11364": "https://github.com/anthropics/claude-code/issues/11364", "cur79686": "https://forum.cursor.com/t/mcp-40-tools-way-to-less/79686", "g21823": "https://github.com/google-gemini/gemini-cli/issues/21823",
 "r_mcp1": "https://www.reddit.com/r/mcp/comments/1xnmicj/", "r_mcp2": "https://www.reddit.com/r/mcp/comments/1y0a4a2/",
 "hallmark": "https://github.com/Nutlope/hallmark", "cfsec": "https://github.com/cloudflare/security-audit-skill", "claudeseo": "https://github.com/AgriciDaniel/claude-seo",
 "ffmpeg": "https://github.com/kajisho5/ffmpeg-skill", "igskill": "https://github.com/Jakeschincariol/instagram-agent-skill", "mattpocock": "https://github.com/mattpocock/skills",
 "marketing": "https://github.com/coreyhaines31/marketingskills", "niah": "https://github.com/gkamradt/LLMTest_NeedleInAHaystack", "metatool": "https://arxiv.org/abs/2310.03128", "longfunc": "https://arxiv.org/abs/2505.10570", "wild": "https://arxiv.org/abs/2604.04323", "skillrouter": "https://arxiv.org/abs/2603.22455", "obsidian": "https://github.com/obsidianmd/obsidian-skills",
}
# Numbers are read from the analysis output, not typed in.
import csv
DV = os.path.join(B, "..", "analysis", "derived")
rdv = lambda f: list(csv.DictReader(open(os.path.join(DV, f))))
P = lambda x: f"{100 * float(x):.0f}"                                   # a rate as a whole percent
PP = lambda x: f"{100 * float(x):+.0f}".replace("-", "−").replace("+0", "0")   # a change in points, signed
CI = lambda lo, hi: f'<span class="ci">[{P(lo)}–{P(hi)}]</span>'
CIP = lambda lo, hi: f"{PP(lo)} to {PP(hi)}"
RNG = lambda xs: (lambda v: f"{min(v)}–{max(v)}" if min(v) != max(v) else f"{v[0]}")(sorted(int(P(x)) for x in xs))
RNGP = lambda xs: (lambda v: f"{min(v)}–{max(v)}" if min(v) != max(v) else f"{v[0]}")(sorted(abs(int(round(100 * float(x)))) for x in xs))
E2 = {(r["model"], r["setup"]): r for r in rdv("e2_mcp_rates.csv")}
E2P = {(r["model"], r["from_setup"], r["to_setup"], r["subset"]): r for r in rdv("e2_paired.csv")}
E3 = {(r["model"], r["setup"], r["kind"]): r for r in rdv("e3_mixed_rates.csv")}
E3P = {(r["model"], r["comparison"]): r for r in rdv("e3_paired.csv")}
EC = {(r["model"], r["series"], r["setup"]): r for r in rdv("e3_chart_rates.csv")}
CM = ("haiku", "sonnet", "opus")               # Claude Code models that also ran the mixed setups
C3 = ("haiku", "sonnet", "opus", "fable")      # Claude Code models with the skills and MCP experiments
T4 = ("haiku", "sonnet", "opus", "fable", "gpt_sol")   # configurations with the complete MCP experiment
ALLM = ("haiku", "sonnet", "opus", "fable", "gpt", "gpt_sol")
MNAME = {"haiku": "Haiku", "sonnet": "Sonnet", "opus": "Opus", "fable": "Fable", "gpt": "GPT-6 Astra", "gpt_sol": "GPT-6 Sol"}
LIST = lambda xs: (lambda v: ", ".join(v[:-1]) + " and " + v[-1])(list(xs))   # "a, b and c"
def mcp_cell(m, st, all20=False):
    r = E2[(m, st)]
    return (f'{P(r["strict_rate"])}% {CI(r["strict_req_lo"], r["strict_req_hi"])}' if all20
            else f'{P(r["nonbrowser_rate"])}% {CI(r["nonbrowser_req_lo"], r["nonbrowser_req_hi"])}')
NUM = {"fig": 0, "tab": 0}
def fig_(k, cap, attrs="", pre=""):
    NUM["fig"] += 1
    return f'<figure{attrs}>{pre}{fig[k]}<figcaption><span class="capn">Figure {NUM["fig"]}.</span> {cap}</figcaption></figure>'
def tab_(cap, table):
    NUM["tab"] += 1
    return f'<p class="tcap"><span class="capn">Table {NUM["tab"]}.</span> {cap}</p>\n{table}'

SK20 = [  # (skill, repo owner/name, what it does, one of its six requests) - from skills/prompts.json
 ("pdf", "anthropics/skills", "Read, merge, split and edit PDF files", "Merge invoice-jan.pdf and invoice-feb.pdf in this folder into a single file."),
 ("xlsx", "anthropics/skills", "Create and edit spreadsheets", "Open sales.xlsx and add a column with the month-over-month growth."),
 ("pptx", "anthropics/skills", "Create and edit PowerPoint decks", "Make a 10-slide pitch deck for my coffee subscription startup as a PowerPoint file."),
 ("docx", "anthropics/skills", "Create and edit Word documents", "Write up these meeting notes as a Word document with headings."),
 ("webapp-testing", "anthropics/skills", "Test local web apps with Playwright", "My app is running on localhost:3000. Check that the login form actually works."),
 ("mcp-builder", "anthropics/skills", "Guide to building MCP servers", "I want to build an MCP server that exposes our internal ticketing API to Claude."),
 ("frontend-design", "anthropics/skills", "Distinctive visual design for UI", "Build a landing page for my design studio. I don’t want it to look generic."),
 ("tdd", "mattpocock/skills", "Test-driven development", "Add a discount code feature to the cart, and do it test-first."),
 ("grill-me", "mattpocock/skills", "A relentless interview to sharpen a plan", "Grill me on this plan before I start building."),
 ("diagnosing-bugs", "mattpocock/skills", "Diagnosis loop for hard bugs and slowdowns", "Diagnose why the checkout page throws a 500 only in production."),
 ("obsidian-markdown", "obsidianmd/obsidian-skills", "Obsidian Markdown: wikilinks, callouts, properties", "Write a note for my Obsidian vault about project Atlas with wikilinks to the people involved."),
 ("json-canvas", "obsidianmd/obsidian-skills", "Create and edit .canvas files", "Create a .canvas file mapping out the architecture of this app."),
 ("humanizer", "blader/humanizer", "Rewrite AI-sounding text", "This paragraph sounds like ChatGPT wrote it. Make it sound like a person."),
 ("vercel-react-best-practices", "vercel-labs/agent-skills", "React and Next.js performance guidelines", "Review this Next.js page for performance problems."),
 ("web-design-guidelines", "vercel-labs/agent-skills", "Review UI code against web interface guidelines", "Review my UI code for accessibility problems."),
 ("security-and-hardening", "addyosmani/agent-skills", "Harden code against vulnerabilities", "Audit this login handler for vulnerabilities."),
 ("animate", "emilkowalski/skills", "Build animations that feel right", "Add an animation to this dropdown so it feels right when it opens."),
 ("caveman", "JuliusBrussee/caveman", "Terse caveman voice", "Talk like caveman from now on."),
 ("seo-audit", "coreyhaines31/marketingskills", "Audit and diagnose SEO", "Why did our organic traffic drop last month?"),
 ("copywriting", "coreyhaines31/marketingskills", "Write or rewrite page copy", "Rewrite the copy on our homepage."),
]
SK_TABLE = ('<div class="wrap"><table>\n<tr><th>#</th><th>Skill</th><th>From</th><th>What it does</th><th>One of its six requests</th></tr>\n'
            + "\n".join(f'<tr><td class="n">{i}</td><td><code>{n}</code></td><td><a href="https://github.com/{r}">{r}</a></td><td>{w}</td><td class="req">“{q}”</td></tr>'
                        for i, (n, r, w, q) in enumerate(SK20, 1)) + '\n</table></div>')


# Tables and computed sentences used in the body below
T_EXAMPLES = """<div class="wrap"><table>
<tr><th>Target</th><th>Example requests</th></tr>
<tr><td><code>pdf</code> skill</td><td>“Merge invoice-jan.pdf and invoice-feb.pdf in this folder into a single file.”</td></tr>
<tr><td><code>seo-audit</code> skill</td><td>“Why did our organic traffic drop last month?”</td></tr>
<tr><td><code>grill-me</code> skill</td><td>“Grill me on this plan before I start building.”</td></tr>
<tr><td><code>github.create_issue</code> tool</td><td>“Open an issue in acme/webapp saying the login button is broken on Safari.”</td></tr>
</table></div>"""
# Skills table and E1 sentences, read from analysis/derived (request-cluster CI; Wilson where every run succeeded)
E1 = {(r["model"], r["setup"]): r for r in rdv("e1_rates.csv")}
E1P = {(r["model"], r["from_setup"], r["to_setup"]): r for r in rdv("e1_paired.csv")}
def e1_cell(m, s):
    r = E1[(m, s)]
    lo, hi = (r["wilson_lo"], r["wilson_hi"]) if r["target_selected"] == r["n"] else (r["req_boot_lo"], r["req_boot_hi"])
    return f'{P(r["rate"])}% {CI(lo, hi)}'
E1_DROP = lambda m, to: abs(round(100 * float(E1P[(m, "alone", to)]["diff"])))   # paired drop from alone, in points
_SETCOLS = (("alone", "Skill alone"), ("pack20", "20 skills"), ("crowd200", "~220 skills"), ("crowd1000", "1,020 skills"))
T_SKILLS = ('<div class="wrap"><table>\n<tr><th>Model</th><th>Harness</th>' + "".join(f'<th class="n">{lab}</th>' for _, lab in _SETCOLS) + '</tr>\n' +
            "\n".join(f'<tr><td>{MNAME[m]}</td><td>{"Codex" if m.startswith("gpt") else "Claude Code"}</td>' + "".join(f'<td class="n">{e1_cell(m, st)}</td>' for st, _ in _SETCOLS) + "</tr>" for m in ALLM) +
            "\n</table></div>")
E1R = lambda m, s: P(E1[(m, s)]["rate"])
def MISS(m):   # misses at 1,020 skills: total, another skill picked, of those rated equivalent / never rated, no skill
    r = E1[(m, "crowd1000")]; g = lambda k: int(r[k])
    alt = g("miss_alt_equivalent") + g("miss_alt_related") + g("miss_alt_inappropriate") + g("miss_alt_unassessable")
    return dict(n=g("n") - g("target_selected"), alt=alt, eq=g("miss_alt_equivalent"), unrated=g("miss_alt_unassessable"),
                none=g("miss_no_skill_completed") + g("miss_no_skill_turn_limit"))
MF, MA, MS, MO = MISS("fable"), MISS("gpt"), MISS("gpt_sol"), MISS("opus")
def MX(m, st="crowd1000"):   # misses: total, no skill and finished, no skill and out of turns, opened the skill file with Read instead
    r = E1[(m, st)]; g = lambda k: int(r[k])
    return dict(n=g("n") - g("target_selected"), done=g("miss_no_skill_completed"), tl=g("miss_no_skill_turn_limit"),
                none=g("miss_no_skill_completed") + g("miss_no_skill_turn_limit"), read=g("miss_read_target_file"))
READ_ALL = {m: sum(int(E1[(m, st)]["miss_read_target_file"]) for st in ("alone", "pack20", "crowd200", "crowd1000")) for m in C3}
CC_BUILTIN = {r["n_skills"] for r in [json.loads(l) for l in open(os.path.join(B, "..", "skills", "sonnet.jsonl"))] if r["cond"] == "alone"}
assert len(CC_BUILTIN) == 1; CC_BUILTIN = CC_BUILTIN.pop() - 1
CC_VERSION = {r["cc_version"] for m in C3 for r in [json.loads(l) for l in open(os.path.join(B, "..", "skills", f"{m}.jsonl"))]}
assert len(CC_VERSION) == 1; CC_VERSION = CC_VERSION.pop()
E1SET = ("alone", "pack20", "crowd200", "crowd1000")
_inv = json.load(open(os.path.join(B, "..", "mcp", "tools_inventory.json")))
N_SERVERS = sum(1 for ts in _inv.values() if ts); assert sum(len(ts) for ts in _inv.values()) == 791   # servers that have tools
E1LINE = lambda m: LIST(E1R(m, st) + "%" for st in E1SET)
def _jl(*a): return [json.loads(l) for l in open(os.path.join(B, "..", *a))]
# Check runs (skills/checks/, analysis/derived/checks_paired.csv): one setting changed at a time, 120 requests each
_ck = {(r["check"], r["model"]): r for r in rdv("checks_paired.csv")}
_ckp = lambda c, m: int(f'{100 * float(_ck[(c, m)]["diff"]):.0f}')
CK_PTS = {"env_opus": _ckp("plain-terminal environment", "opus"), "env_sonnet": _ckp("plain-terminal environment", "sonnet"),
          "effort": _ckp("--effort high", "opus"), "turns": _ckp("8 turns", "opus")}
assert _ckp("8 turns", "sonnet") == CK_PTS["turns"]   # "for both"
assert all(float(_ck[("plain-terminal environment", m)]["req_lo"]) > 0 for m in ("opus", "sonnet")) and float(_ck[("--effort high", "opus")]["req_lo"]) > 0
assert all(float(_ck[("8 turns", m)]["req_lo"]) < 0 for m in ("opus", "sonnet"))   # "a gain within noise"
# Guards for relationships the prose states in words (the build stops if the data no longer supports them)
_PAIR = {(r["model"], r["from_setup"], r["to_setup"]): r for r in rdv("e1_paired.csv")}
for _m in ("haiku", "sonnet", "opus"):   # "95% CIs exclude zero from 20 skills on for Haiku, Sonnet and Opus"
    assert float(_PAIR[(_m, "alone", "pack20")]["skill_hi"]) < 0, _m
for _m in ALLM:                          # "... at 1,020 for all six models"
    assert float(_PAIR[(_m, "alone", "crowd1000")]["skill_hi"]) < 0, _m
for _st in E1SET:                        # "at every size the order was Haiku, Sonnet, Opus, Fable"
    _v = [float(E1[(m, _st)]["rate"]) for m in C3]; assert _v == sorted(_v) and len(set(_v)) == 4, (_st, _v)
assert float(_PAIR[("fable", "alone", "pack20")]["req_hi"]) < 0     # "even Fable lost a little at 20" (request-level CI)
def _gap(a, b, st):   # request-cluster 95% interval of model a minus model b in one setup (same requests), seed as in the analysis
    import random as _r
    ra = {(r["target"], r["i"]): r["hit"] for r in _jl("skills", f"{a}.jsonl") if r["cond"] == st}; rb = {(r["target"], r["i"]): r["hit"] for r in _jl("skills", f"{b}.jsonl") if r["cond"] == st}
    k = sorted(ra); rnd = _r.Random(20261120); d = sorted(sum(ra[x] - rb[x] for x in [rnd.choice(k) for _ in k]) / len(k) for _ in range(2000))
    return d[49], d[1949]
_gaps = {st: _gap("opus", "sonnet", st) for st in E1SET}
assert _gaps["crowd200"][0] > 0 and all(_gaps[st][0] <= 0 for st in ("alone", "pack20", "crowd1000")), _gaps   # "clear of the noise only at ~220 skills"

_ec = lambda m, st: int(P(EC[(m, "skill requests", st)]["rate"]))
for _m in CM:                            # Result 4: the mixed setups did not push skills below the skills-only setups of similar size
    assert _ec(_m, "mixed_smaller") >= int(E1R(_m, "crowd200")) - 3 and _ec(_m, "mixed_larger") >= int(E1R(_m, "crowd1000")), _m
assert _ec("sonnet", "mixed_smaller") > int(E1R("sonnet", "pack20")) - 5 and _ec("sonnet", "mixed_larger") > int(E1R("sonnet", "crowd200"))   # Sonnet: about its 20-skill level, and above 220

SEE = lambda hid, text: f'<a href="#{hid}">→ {text}</a>'
NB = lambda m, st: P(E2[(m, st)]["nonbrowser_rate"])
_pts = lambda a, b: int(f"{100 * (float(a) - float(b)):.0f}")   # a change in whole points, from unrounded rates
_mtl = [_pts(E2[(m, "mcp_alone")]["nonbrowser_rate"], E2[(m, "mcp_crowdall")]["nonbrowser_rate"]) for m in T4]
_msl = [_pts(E1[(m, "alone")]["rate"], E1[(m, "crowd1000")]["rate"]) for m in T4]
assert max(_mtl) < min(_msl), (_mtl, _msl)
MCP_LOSS = f"{min(_mtl)} to {max(_mtl)}"; SK1K_LOSS = f"{min(_msl)} to {max(_msl)}"
_exl = [_pts(E2[(m, "mcp_alone")]["nonbrowser_rate"], E2[(m, "mcp_crowdall")]["nonbrowser_exact_rate"]) for m in T4]
EXACT_LOSS = f"{min(_exl)} to {max(_exl)}"
SK_EQ_MAX = max(round(100 * int(E1[(m, "crowd1000")]["miss_alt_equivalent"]) / int(E1[(m, "crowd1000")]["n"])) for m in ALLM)
_exd = {m: (_pts(E2[(m, "mcp_alone")]["nonbrowser_rate"], E2[(m, "mcp_crowdall")]["nonbrowser_exact_rate"]), _pts(E1[(m, "alone")]["rate"], E1[(m, "crowd1000")]["rate"])) for m in T4}
EX_CLOSE = [m for m in T4 if _exd[m][1] - _exd[m][0] < 10]          # models whose exact-tool loss is within 10 points of their skill loss
assert EX_CLOSE == ["fable"] and all(_exd[m][0] < _exd[m][1] for m in T4), _exd
SUM_MCP = (f'Single-step tool selection went from {RNG(E2[(m, "mcp_alone")]["nonbrowser_rate"] for m in T4)}% alone to '
           f'{RNG(E2[(m, "mcp_crowdall")]["nonbrowser_rate"] for m in T4)}% among 791, in both harnesses.')
def BRW2(m):   # the five browser targets in the two larger setups, where a tool to open the page is installed
    rs = [E2[(m, st)] for st in ("mcp_crowd200", "mcp_crowdall")]
    return sum(int(r["browser_strict"]) for r in rs), sum(int(r["browser_n"]) for r in rs)
BRW_ALL = (sum(BRW2(m)[0] for m in T4), sum(BRW2(m)[1] for m in T4))
BRS = lambda m: f'{sum(int(E2[(m, st)]["browser_strict"]) for st in ("mcp_alone", "mcp_pack20"))} of {sum(int(E2[(m, st)]["browser_n"]) for st in ("mcp_alone", "mcp_pack20"))}'
CB = rdv("cost_by_batch.csv")
_cost = lambda m, exp: sum(float(r["list_price_usd"]) for r in CB if r["model"] == m and r["exp"] == exp and r["batch"] == "main")
_runs = lambda m, exp: sum(int(r["attempts"]) for r in CB if r["model"] == m and r["exp"] == exp and r["batch"] == "main")
SOL_E1, SOL_E2 = _cost("gpt_sol", "E1"), _cost("gpt_sol", "E2")
ASTRA_E1 = _cost("gpt", "E1")
# Totals of the runs behind this post (dek and "How to read the numbers")
SOL_FB = 12.60   # e1_fullbudget_gpt_sol.jsonl, from reported token usage at list prices
_EXPS = ("E1", "E2", "E3", "E3b")
C2_COST = {m: sum(_cost(m, e) for e in _EXPS) for m in C3}; C2_RUNS = {m: sum(_runs(m, e) for e in _EXPS) for m in C3}
_MCPCOLS = (("mcp_alone", "Tool alone"), ("mcp_pack20", "20 tools"), ("mcp_crowd200", "~220 tools"), ("mcp_crowdall", "All 791 tools"))
T_MCP = ('<div class="wrap"><table>\n<tr><th>Model</th><th>Harness</th>' + "".join(f'<th class="n">{lab}</th>' for _, lab in _MCPCOLS) + "</tr>\n"
         + "\n".join(f'<tr><td>{MNAME[m]}</td><td>{"Codex" if m.startswith("gpt") else "Claude Code"}</td>' + "".join(f'<td class="n">{mcp_cell(m, st)}</td>' for st, _ in _MCPCOLS) + "</tr>" for m in T4)
         + "\n</table></div>")
_r = {m: E2P[(m, "mcp_alone", "mcp_crowdall", "nonbrowser15")] for m in CM}
_inc = {m: float(_r[m]["skill_lo"]) < 0 < float(_r[m]["skill_hi"]) for m in CM}
_ci2 = lambda m: f'{m.capitalize()} ({CIP(_r[m]["skill_lo"], _r[m]["skill_hi"])} pp)'
def _mixrow(label, cells, bold=False):
    c = "".join(f'<td class="n">{"<b>" + v + "</b>" if bold and v != "—" else v}</td>' for v in cells)
    return f"<tr><td>{'<b>' + label + '</b>' if bold else label}</td>{c}</tr>\n"
def _T_MIX():   # one block for skill requests, one for tool requests; rows: setups, columns: models
    ec = lambda m, se, st: P(EC[(m, se, st)]["rate"]) + "%"
    hd = "".join(f'<th class="n">{MNAME[m]}</th>' for m in CM)
    sec = lambda lab: f'<tr class="sec"><td colspan="{len(CM) + 1}">{lab}</td></tr>\n'
    row = lambda lab, vals, cls="": f'<tr{cls}><td>{lab}</td>' + "".join(f'<td class="n">{v}</td>' for v in vals) + "</tr>\n"
    sk, tl = "skill requests", "single-step tool requests"
    t = f'<div class="wrap"><table class="mixtab">\n<tr><th>Installed</th>{hd}</tr>\n'
    t += sec("Requests written for a skill: was the skill picked?")
    t += row("Only that skill", [ec(m, sk, "single component") for m in CM])
    t += row("<b>Small mix:</b> 100 skills + 437 tools", [f"<b>{ec(m, sk, 'mixed_smaller')}</b>" for m in CM], ' class="mix"')
    t += row("<b>Large mix:</b> 400 skills + 791 tools", [f"<b>{ec(m, sk, 'mixed_larger')}</b>" for m in CM], ' class="mix"')
    t += row("For comparison, skills only: ~220 skills", [E1R(m, "crowd200") + "%" for m in CM], ' class="cmp"')
    t += row("For comparison, skills only: 1,020 skills", [E1R(m, "crowd1000") + "%" for m in CM], ' class="cmp"')
    t += sec("Requests written for a tool: was the tool picked?")
    t += row("Only that tool", [ec(m, tl, "single component") for m in CM])
    t += row("<b>Small mix:</b> 100 skills + 437 tools", [f"<b>{ec(m, tl, 'mixed_smaller')}</b>" for m in CM], ' class="mix"')
    t += row("<b>Large mix:</b> 400 skills + 791 tools", [f"<b>{ec(m, tl, 'mixed_larger')}</b>" for m in CM], ' class="mix"')
    t += row("For comparison, tools only: all 791 tools", [NB(m, "mcp_crowdall") + "%" for m in CM], ' class="cmp"')
    return t + "</table></div>"
T_MIX = _T_MIX()
_smx = {m: [r for r in _jl("mcp", f"{m}_skillmix.jsonl") if r["env"].startswith("mixed")] for m in CM}
_e1t = {t for t, *_ in SK20}
MIX20 = {(m, e): P(sum(r["hit_strict"] for r in _smx[m] if r["env"] == e and r["target"] in _e1t) / sum(1 for r in _smx[m] if r["env"] == e and r["target"] in _e1t)) for m in CM for e in ("mixed_typical", "mixed_heavy")}
MIX20_A = LIST(MIX20[(m, "mixed_typical")] + "%" for m in CM); MIX20_B = LIST(MIX20[(m, "mixed_heavy")] + "%" for m in CM)
_mm = [r for m in CM for r in _smx[m] if not r["hit_strict"]]
MIXMISS = dict(n=len(_mm), mcp=sum(any(u.startswith("mcp:") for u in r["used"]) for r in _mm), builtin=sum(bool(r["used"]) and all(u.startswith("builtin:") for u in r["used"]) for r in _mm))
assert MIXMISS["mcp"] < 0.15 * MIXMISS["n"] and MIXMISS["builtin"] > 0.6 * MIXMISS["n"], MIXMISS
ROBUST_MCP = ("For MCP tools, the two-stage CI from alone to 791 tools excludes zero for both models: " + " and ".join(_ci2(m) for m in CM) + "." if not any(_inc.values())
              else "For MCP tools, the two-stage CI from alone to 791 tools includes zero for " + " and ".join(_ci2(m) for m in CM if _inc[m])
              + ("" if all(_inc.values()) else ", but not for " + " and ".join(_ci2(m) for m in CM if not _inc[m])) + ".")
ROBUST_MCP_SHORT = ("For single-step MCP tools from alone to 791, it excludes zero for both models." if not any(_inc.values()) else
                    "For single-step MCP tools from alone to 791, it includes zero for " + " and ".join(m.capitalize() for m in CM if _inc[m])
                    + ("" if all(_inc.values()) else " but not for " + " and ".join(m.capitalize() for m in CM if not _inc[m])) + ".")
_ts = sorted(round(100 * int(E2[(m, st)]["toolsearch"]) / int(E2[(m, st)]["n"])) for m in C3 for st in ("mcp_crowd200", "mcp_crowdall"))
TOOLSEARCH_SHARE = f"{_ts[0]}–{_ts[-1]}%"

_f = [E2P[(m, "mcp_crowd200", "mcp_crowdall", "nonbrowser15")] for m in T4]
FLAT_CI = max(abs(round(100 * float(r[k]))) for r in _f for k in ("req_lo", "req_hi"))

# What the model saw: the captured skill listings (listing/capture.py, listing/analyze_listing.py)
LD = os.path.join(B, "..", "listing")
LS = {(r["harness"], r["setup"]): r for r in csv.DictReader(open(os.path.join(LD, "summary.csv")))}
CCL = "claude-end"   # Claude Code's listing, captured at the end of the runs (the captures before and after the skills runs list the same)
for _st in ("pack20", "crowd200", "crowd1000"):
    assert all(LS[(h, _st)][k] == LS[(CCL, _st)][k] for h in ("claude-before-e1", "claude-after-e1") for k in ("entries", "entries_with_description", "targets_with_description_names")), _st
LT = list(csv.DictReader(open(os.path.join(LD, "targets.csv"))))
_cx200 = sorted(int(r["desc_chars_shown"]) for r in LT if r["harness"] == "codex" and r["setup"] == "crowd200")
CX200_CHARS = round(_cx200[len(_cx200) // 2], -1)                       # median description length Codex kept at ~220 skills
CC_CAP = round(max(int(LS[(CCL, s)]["listing_chars"]) for s in ("crowd200", "crowd1000")), -3)
# Appendix B: description text per repo (survey/weight.json), against the listing budgets
_sv = json.load(open(os.path.join(B, "..", "survey", "weight.json")))["repos"]
SV_N = len(_sv); SV_OVER30 = sum(r["listing_chars"] > CC_CAP for r in _sv.values()); SV_OVER8 = sum(r["listing_chars"] > 8000 for r in _sv.values())
SV_MAX = max(r["listing_chars"] for r in _sv.values()); SV_ANTH = _sv["anthropics_skills"]["listing_chars"]
assert SV_N == 42 and 8000 < SV_ANTH < CC_CAP
CX1K = LS[("codex", "crowd1000")]; CX1K_NAMES = CX1K["targets_listed_names"].split()
CX_OWN = 4   # Codex's own skills among the listed entries (listing/README.md)
_gpt = {r["target"]: r for r in rdv("e1_per_target.csv") if r["model"] == "gpt"}
GPT1K_HITS = sum(int(r["crowd1000"].split("/")[0]) for r in _gpt.values())
GPT1K_LISTED_HITS = sum(int(_gpt[t]["crowd1000"].split("/")[0]) for t in CX1K_NAMES)
_sol = {r["target"]: r for r in rdv("e1_per_target.csv") if r["model"] == "gpt_sol"}
SOL1K_HITS = sum(int(r["crowd1000"].split("/")[0]) for r in _sol.values())
SOL1K_LISTED_HITS = sum(int(_sol[t]["crowd1000"].split("/")[0]) for t in CX1K_NAMES)
_n = lambda x: f"{int(x):,}"
_pt = {(r["model"], r["target"]): r for r in rdv("e1_per_target.csv")}
PT = lambda m, t, st: _pt[(m, t)][st].replace("/", " of ")
EX = "frontend-design"   # the example in "One skill, three listings": no description at 1,020 skills in Claude Code, not listed by Codex
_lt = {(r["harness"], r["setup"], r["target"]): r for r in LT}
assert _lt[(CCL, "crowd1000", EX)]["desc_chars_shown"] == "0" and _lt[(CCL, "pack20", EX)]["desc_chars_shown"] != "0" and _lt[("codex", "crowd1000", EX)]["listed"] == "0"
_names1k = os.listdir(os.path.join(B, "..", "envs", "crowd1000", ".claude", "skills")) if os.path.isdir(os.path.join(B, "..", "envs", "crowd1000")) else None
EX_LOOKALIKES = 31 if _names1k is None else sum(1 for n in _names1k if n != EX and ({"frontend", "design"} & set(n.split("-"))))   # other names with "frontend" or "design" (31; envs/ is not in the repo)
SEO_LOOKALIKES = 16 if _names1k is None else sum(1 for n in _names1k if n != "seo-audit" and "seo" in n.split("-"))
assert EX_LOOKALIKES == 31 and SEO_LOOKALIKES == 16
SEO_DESC_KEPT = int(_lt[(CCL, "crowd1000", "seo-audit")]["desc_chars_shown"]) > 0; assert SEO_DESC_KEPT
def _marks(m, st):   # one mark per request for EX in setup st: ✓ picked, ✗ not
    rs = sorted((r for r in _jl("skills", f"{m}.jsonl") if r["target"] == EX and r["cond"] == st), key=lambda r: r["i"])
    assert len(rs) == 6, (m, st)
    mk = "".join('<span class="mk-ok">✓</span>' if r["hit"] else '<span class="mk-no">✗</span>' for r in rs)
    return f'<span class="marks">{mk}</span> {sum(r["hit"] for r in rs)} of 6'
CAP_T4 = (f"The same skill, the same six requests; only the listing changed. ✓ the agent picked <code>{EX}</code>, ✗ it did not, one mark per request. "
          f"At 20 skills both harnesses listed it as <code>{EX}: Guidance for distinctive, intentional visual design when building new UI…</code>.")
T_SEEN = f"""<div class="wrap"><table class="eqcols">
<thead><tr><th>Model</th><th>20 skills: the full description was listed</th><th>1,020 skills: Claude Code listed only the name, Codex did not list it</th></tr></thead><tbody>
""" + "\n".join(f'<tr><td>{MNAME[m]} <span class="muted">({"Codex" if m.startswith("gpt") else "Claude Code"})</span></td><td>{_marks(m, "pack20")}</td><td>{_marks(m, "crowd1000")}</td></tr>' for m in ALLM) + """
</tbody></table></div>"""
# The listing budget raised to its limit (e1_fullbudget_*.jsonl: 120 requests at 1,020 skills per model; captures in listing/)
def _fb(m):
    rs = [json.loads(l) for l in open(os.path.join(B, "..", "skills", f"e1_fullbudget_{m}.jsonl"))]; rs = [r for r in rs if not r.get("error")]
    return rs
FB = {m: _fb(m) for m in ("haiku", "sonnet", "opus", "fable", "gpt_sol")}
FBR = lambda m: f'{round(100 * sum(r["hit"] for r in FB[m]) / len(FB[m]))}%'
_FBG = {m: round(100 * sum(r["hit"] for r in FB[m]) / len(FB[m])) - int(P(E1[(m, "crowd1000")]["rate"])) for m in C3}
assert all(g > 0 for g in _FBG.values()), _FBG
FB_GAIN = f"{min(_FBG.values())} to {max(_FBG.values())} points" if min(_FBG.values()) != max(_FBG.values()) else f"{min(_FBG.values())} points"
FB_CX_LISTED = ["animate", "caveman", "copywriting", "diagnosing-bugs", "docx", "frontend-design", "grill-me", "humanizer", "json-canvas"]   # targets Codex lists at 10,000 tokens (capture)
_fbl = [r for r in FB["gpt_sol"] if r["target"] in FB_CX_LISTED]; _fbn = [r for r in FB["gpt_sol"] if r["target"] not in FB_CX_LISTED]
FB_SOL_LISTED = f'{sum(r["hit"] for r in _fbl)} of {len(_fbl)}'; FB_SOL_UNLISTED = f'{sum(r["hit"] for r in _fbn)} of {len(_fbn)}'
_cost1 = lambda rs: sum(r["cost"] for r in rs) / len(rs)
def _basecost(m):
    rs = [json.loads(l) for l in open(os.path.join(B, "..", "skills", f"{m}.jsonl"))]; rs = [r for r in rs if r["cond"] == "crowd1000" and r.get("cost")]
    return _cost1(rs)
FB_CX_LAST = "maxia"   # last installed skill in the captured listing at the maximum budget
FB_COST = {m: (_basecost(m), _cost1(FB[m])) for m in C3}
_rb = LS[("claude-raised-budget", "crowd1000")]; assert _rb["entries"] == _rb["entries_with_description"]
RB_CHARS = round(int(_rb["listing_chars"]), -3)
assert LS[(CCL, "mixed_typical")]["targets_with_description"] == LS[(CCL, "mixed_heavy")]["targets_with_description"] == LS[(CCL, "crowd200")]["targets_with_description"] == "20"
assert int(LS[(CCL, "crowd1000")]["targets_with_description"]) < 10
assert all(int(P(EC[(m, "skill requests", "mixed_larger")]["rate"])) > int(E1R(m, "crowd1000")) + 15 for m in ("sonnet", "opus"))   # "far more often than with 1,020 skills"
assert int(P(EC[("haiku", "skill requests", "mixed_larger")]["rate"])) <= int(E1R("haiku", "crowd200")) + 3   # "Haiku stayed as low as before"
assert all(0 < int(NB(m, "mcp_crowdall")) - int(P(EC[(m, "single-step tool requests", "mixed_larger")]["rate"])) <= 7 for m in CM)   # "a few points below"
_fbrow = lambda m: f'<td class="n">{E1R(m, "crowd1000")}% → <b>{FBR(m)}</b></td>'
T_BUDGET = f"""<div class="wrap"><table>
<thead><tr><th></th><th>Claude Code</th><th>Codex</th></tr></thead><tbody>
<tr><td>Default budget for the skill listing</td><td>1% of the context window</td><td>2% of the context window</td></tr>
<tr><td>Setting that raises it</td><td><code>skillListingBudgetFraction</code> in settings, or the <code>SLASH_COMMAND_TOOL_CHAR_BUDGET</code> environment variable</td><td><code>skills.max_context_tokens</code> in <code>config.toml</code></td></tr>
<tr><td>How far it goes</td><td>up to the whole context window</td><td>10,000 tokens at most</td></tr>
<tr><td>Listing at 1,020 skills, default</td><td>{_n(LS[(CCL, "crowd1000")]["entries"])} names, {LS[(CCL, "crowd1000")]["entries_with_description"]} with a description</td><td>{CX1K["entries"]} names, no descriptions, {CX1K["targets_listed"]} of the 20 targets</td></tr>
<tr class="row-good"><td>Listing at 1,020 skills, setting raised</td><td>all {_n(LS[(CCL, "crowd1000")]["entries"])} with a description, about {RB_CHARS:,} characters in every request</td><td>618 names, still no descriptions, 9 of the 20 targets</td></tr>
<tr class="row-warn"><td>Designated skill picked at 1,020 skills, default → raised</td><td>Haiku <b>{E1R("haiku", "crowd1000")}% → {FBR("haiku")}</b><br>Sonnet <b>{E1R("sonnet", "crowd1000")}% → {FBR("sonnet")}</b><br>Opus <b>{E1R("opus", "crowd1000")}% → {FBR("opus")}</b><br>Fable <b>{E1R("fable", "crowd1000")}% → {FBR("fable")}</b></td><td>GPT-6 Sol <b>{E1R("gpt_sol", "crowd1000")}% → {FBR("gpt_sol")}</b></td></tr>
</tbody></table></div>"""
CC_OWN = int(LS[(CCL, "pack20")]["entries"]) - 20; CX_OWN_LISTED = int(LS[("codex", "pack20")]["entries"]) - 20
assert CC_OWN == 14 and CX_OWN_LISTED == CX_OWN == 4
N20_CC, N20_CX = LS[(CCL, "pack20")]["entries"], LS[("codex", "pack20")]["entries"]
CAP_T3 = (f"What the skill listing contained in each setup. Both harnesses also list some of their own built-in skills, which is why 20 installed skills "
          f"give {N20_CC} and {N20_CX} entries. Claude Code listed the same entries and descriptions before and after the runs, whatever the model.")
T_LISTING = f"""<div class="wrap"><table class="eqcols">
<tr><th>Setup</th><th>Claude Code (also lists {CC_OWN} skills of its own)</th><th>Codex (also lists {CX_OWN_LISTED} skills of its own)</th></tr>
<tr><td>Alone</td><td>the target, with its full description</td><td>the target, with its full description</td></tr>
<tr><td>20 skills</td><td>all {LS[(CCL, "pack20")]["entries"]} entries, full descriptions</td><td>all {LS[("codex", "pack20")]["entries"]} entries, full descriptions</td></tr>
<tr class="row-warn"><td>~220 skills</td><td>{LS[(CCL, "crowd200")]["entries"]} names, only {LS[(CCL, "crowd200")]["entries_with_description"]} with a description</td><td>all {LS[("codex", "crowd200")]["entries"]}, each description cut to about {CX200_CHARS} characters</td></tr>
<tr class="row-bad"><td>1,020 skills</td><td>{_n(LS[(CCL, "crowd1000")]["entries"])} names, only {LS[(CCL, "crowd1000")]["entries_with_description"]} with a description</td><td>only {CX1K["entries"]} entries, in alphabetical order, names only: {CX1K["targets_listed"]} of the 20 targets</td></tr>
</table></div>"""
T_TODO = f"""<div class="wrap"><table>
<tr><th>What I observed</th><th>How sure</th><th>What to do</th></tr>
<tr><td>Selection of the designated skill fell as more skills were installed, starting at 20</td><td>Measured; 95% CIs exclude zero from 20 skills on for Haiku, Sonnet and Opus, at 1,020 for all six models; one sample of extra skills</td><td>Enable fewer skills per project</td></tr>
<tr><td>Past a few hundred skills, the listing was cut: Codex dropped skills alphabetically, Claude Code kept mostly names</td><td>Captured during the runs; no model called</td><td>Check what the model can see before rewriting descriptions</td></tr>
<tr><td>Single-step MCP tool selection held from 220 to 791 tools, in Claude Code and in Codex</td><td>Measured: small changes, paired 95% CIs within ±{FLAT_CI} points; search not isolated</td><td>Prefer search over a full listing where you can</td></tr>
</table></div>"""
CC_RUNS_ALL = sum(C2_RUNS.values()) + sum(len(FB[m]) for m in C3)
CC_COST_ALL = sum(C2_COST.values()) + sum(r["cost"] for m in C3 for r in FB[m])
GPT_RUNS_ALL = 480 * 3 + 120
GPT_COST_ALL = ASTRA_E1 + SOL_E1 + SOL_E2 + SOL_FB
T_COST = f"""<div class="wrap"><table>
<tr><th>Item</th><th class="n">Runs</th><th class="n">Cost</th></tr>
<tr><td>GPT-6 Astra, skills experiment (OpenAI API)</td><td class="n">480</td><td class="n">${ASTRA_E1:.2f}</td></tr>
<tr><td>GPT-6 Sol, skills experiment (OpenAI API)</td><td class="n">480</td><td class="n">${SOL_E1:.2f}</td></tr>
<tr><td>GPT-6 Sol, MCP experiment (OpenAI API)</td><td class="n">480</td><td class="n">${SOL_E2:.2f}</td></tr>
<tr><td>GPT-6 Sol, 1,020 skills with the maximum listing budget (OpenAI API)</td><td class="n">120</td><td class="n">${SOL_FB:.2f}</td></tr>
<tr><td><b>Calculated API fees</b></td><td class="n">{GPT_RUNS_ALL:,}</td><td class="n"><b>${GPT_COST_ALL:.2f}</b></td></tr>
<tr><td>Claude Code, the runs in these results: Haiku, Sonnet, Opus 5.5 and Fable 5.2 (my Claude subscription, API list price for reference)</td><td class="n">{sum(C2_RUNS.values()):,}</td><td class="n">$0 extra (${sum(C2_COST.values()):.2f} list)</td></tr>
<tr><td>Claude Code, the four models at 1,020 skills with the full listing budget (same subscription)</td><td class="n">{sum(len(FB[m]) for m in C3):,}</td><td class="n">$0 extra (${sum(r["cost"] for m in C3 for r in FB[m]):.2f} list)</td></tr>
</table></div>"""
_sk = [E3P[(m, f"skill: single-skill baseline -> {st}")]["diff"] for m in CM for st in ("mixed_smaller", "mixed_larger")]
_tl = [E3P[(m, f"tool nonbrowser: mcp_alone -> {st}")]["diff"] for m in CM for st in ("mixed_smaller", "mixed_larger")]
SK_LOSS, TOOL_LOSS = RNGP(_sk), RNGP(_tl)
_mx = lambda m, se: " → ".join(P(EC[(m, se, st)]["rate"]) + "%" for st in ("single component", "mixed_smaller", "mixed_larger"))
MIXLINE = ("From the component alone to the smaller and the larger mix, skill requests went " + " and ".join(f"{_mx(m, 'skill requests')} for {MNAME[m]}" for m in CM)
           + ", and single-step tool requests " + " and ".join(f"{_mx(m, 'single-step tool requests')} for {MNAME[m]}" for m in CM) + ".")
_e3s = [E3[(m, st, "skill")] for m in CM for st in ("mixed_smaller", "mixed_larger")]
_eq = sorted(round(100 * (int(r["acceptable"]) - int(r["strict"])) / int(r["n"])) for r in _e3s)
EQ_GAIN = f"{_eq[0]}–{_eq[-1]}" if _eq[0] != _eq[-1] else f"{_eq[0]}"
_bk, _bn = sum(int(r["miss_builtin_only"]) for r in _e3s), sum(int(r["n"]) - int(r["strict"]) for r in _e3s)
BUILTIN_SHARE, BUILTIN_COUNT = f"{round(100 * _bk / _bn)}%", f"({_bk} of {_bn})"
R3_EXAMPLES = """<li>“Merge invoice-jan.pdf and invoice-feb.pdf in this folder into a single file.” → searched the folder twice with <code>Glob</code>, then answered: “I couldn’t find invoice-jan.pdf or invoice-feb.pdf.” No <code>pdf</code> skill. (The folder is empty by design.)</li>"""
body = f"""
<article>
<figure class="hero">{fig["fig_hero"]}</figure>
<h1>A Closet Full of Skills and Nothing to Wear: The More Skills You Install, the Less Often Your Agent Picks the Right One (MCP Tools Hold Up Better)</h1>
<div class="byline">December 2026</div>
<p class="dek" data-desc="I installed up to 1,000 skills and ~800 MCP tools in Claude Code and Codex. The skill each request was written for went from being picked {RNG(E1[(m, "alone")]["rate"] for m in ALLM)}% of the time to {RNG(E1[(m, "crowd1000")]["rate"] for m in ALLM)}%, depending on the model. In Claude Code, single-step MCP tool selection fell much less, from {RNG(E2[(m, "mcp_alone")]["nonbrowser_rate"] for m in C3)}% to {RNG(E2[(m, "mcp_crowdall")]["nonbrowser_rate"] for m in C3)}%, and held steady from ~200 to ~800 tools.">I installed up to 1,000 skills and ~800 MCP tools in Claude Code and Codex, and measured how often the agent still picked the one each request was written for. This little experiment cost me ${GPT_COST_ALL:.0f} in OpenAI fees and ${CC_COST_ALL:.0f} worth of my Claude limits, so please hear me out :D</p>

<div class="repobox">
<div><span class="lbl">The experiment data:</span> {A(L["repo"], "GitHub repo")} with all requests, result records, and scripts to reproduce the experiment.</div>
<div><span class="lbl">A skill inspired by this analysis:</span> {A(L["fitroom"], "Fitting Room")}. It checks whether your Claude Code, Codex or custom agent still picks the right skill or MCP tool when many are installed, and shows which ones get lost (see {A(L["fitdemo"], "a demo report")}).</div>
</div>

<h2>Summary</h2>
<p class="tldr">Apparently, installing a skill doesn’t mean your agent will use it. I wanted to see how bad it gets, so I sent 120 natural requests to Claude Code and Codex, each written for one skill, and kept installing more and more skills. Here is what I found:</p>
<ol>
<li><b>Skills fade.</b> Alone, the skill was picked in {RNG(E1[(m, "alone")]["rate"] for m in ALLM)}% of runs. Among 1,000 others, in {RNG(E1[(m, "crowd1000")]["rate"] for m in ALLM if m != "fable")}%, and in {E1R("fable", "crowd1000")}% for the strongest model. {SEE("result-1", "Result 1")}</li>
<li><b>For most Claude models, just 20 is enough.</b> This one surprised me: among 20 unrelated skills, Haiku fell from {E1R("haiku", "alone")}% to {E1R("haiku", "pack20")}%, Sonnet from {E1R("sonnet", "alone")}% to {E1R("sonnet", "pack20")}%, and even Opus 5.5 from {E1R("opus", "alone")}% to {E1R("opus", "pack20")}%! Only Fable 5.2 barely moved, from {E1R("fable", "alone")}% to {E1R("fable", "pack20")}%. {SEE("result-1", "Result 1")}</li>
<li><b>Past a few hundred skills, the harness quietly cuts the listing.</b> Of 1,020 skills, Codex listed the first {int(CX1K["entries"]) - CX_OWN}, alphabetically. Claude Code kept every name but only {LS[(CCL, "crowd1000")]["entries_with_description"]} descriptions. Both harnesses have a setting that raises the cap, but it didn't help much and won back only {FB_GAIN}. {SEE("result-2", "Result 2")}</li>
<li><b>A bigger model helps, but none is safe.</b> At every size the order was Haiku, Sonnet, Opus, Fable. Still, even Fable 5.2 went {E1LINE("fable")} as the skills piled up. {SEE("result-1", "Result 1")}</li>
<li><b>Most misses are no skill at all, not a wrong one.</b> The agent uses built-in tools or just writes the answer on its own, and nothing tells you: the answer looks plausible, which opens the door to good old hallucinations. {SEE("misses", "What the agent did instead")}</li>
<li><b>MCP tools held up better.</b> {SUM_MCP} Not bad! {SEE("result-3", "Result 3")}</li>
</ol>
<p>The experiment has <a href="#limitations-of-the-experiment">its limits</a>. At the end, I share <a href="#what-you-can-do-about-it">a few tricks for dealing with this problem</a>.</p>
<!--toc-->
<h2>Problem statement</h2>

<p>Agent skills became <b>the new npm</b>. A skill is a folder with a <code>SKILL.md</code> file: a name, a short description, and instructions the agent reads only when it needs them. The biggest collection I found, {A(L["sickn33"], "sickn33/agentic-awesome-skills")}, has over 3,000, and its README invites you to install them all. One GitHub MCP server alone exposes 149 tools.</p>

<p>Here is what made me curious. The agent chooses a skill from its description, and the descriptions in that one collection add up to about 129K tokens. <em>The Great Gatsby</em> is about 72K. No harness sends <b>two Gatsbys</b> with every request: Claude Code and Codex both cap the listing. So what happens to the skills that do not fit, and to the ones that do?</p>

<p>Think of it as a harder version of the <b>needle-in-a-haystack test</b>. The {A(L["niah"], "original")} hides one fact in a long document and asks for it. Here the needle is one skill among hundreds, and nobody asks for it: the model has to notice that the request <b>implicitly</b> asks for it. A few benchmarks study parts of this problem ({A(L["metatool"], "MetaTool")}, {A(L["longfunc"], "LongFuncEval")}, {A(L["wild"], "Liu et al.")}), but none shows the full picture of a real harness. What's new in this study:</p>
<ul>
<li><b>Real harnesses, and what they actually sent.</b> I captured the listing each harness gave the model, and what the harness does before the model sees anything turned out to matter most.</li>
<li><b>Real skills and MCP tools, side by side, then mixed:</b> 20 popular targets of each, hidden among up to 1,000 real skills or 791 real tool definitions.</li>
<li><b>Requests that never name the skill</b>, sent unchanged to every setup.</li>
</ul>

<h2>Why it matters</h2>
<p>I used to think the worst case was the agent picking a wrong skill. It turns out the worst case is <b>quieter</b> than that:</p>
<ul>
<li><b>A skipped skill fails silently.</b> The agent answers anyway. Ask for Apple’s stock price without calling the finance tool, and you may get <b>a confident number from the model’s memory</b>. In my runs, most misses looked exactly like this (<a href="#misses">what the agent did instead</a>).</li>
<li><b>If you have hard rules or procedures to follow, it gets worse.</b> When the skill that holds your procedure is skipped, the agent makes up the steps itself, right in the sequence that had to be followed exactly. “We installed the skill and hoped for the best” is not convincing for an audit trail.</li>
<li><b>It is hard to catch.</b> Nothing errors, and it happens on some requests and not on others, so it rarely shows up in a quick test. Usually you find out only when someone reports a wrong result and you go through the logs.</li>
<li><b>One skipped skill can skip a whole recipe.</b> Imagine a skill that says: “run the linter, then the tests, then open the pull request.” Skip the skill, and all three steps are left to chance.</li>
<li><b>Skipping a skill has a real cost.</b> In {A(L["uber"], "Uber’s tests")}, sessions without its warehouse-query skill hit six times as many tool errors and took 31% longer. And slower is the mild case: depending on how sensitive your application is, a skipped skill can mean wrong answers, a broken brand voice, a skipped business-critical step, damage to reputation, or even legal trouble.</li>
<li><b>It takes an everyday setup, not an extreme one.</b> {A(L["i81081"], "One Claude Code issue")} reports 27 of 36 project skills reaching the model with only a name, and a recent {A(L["uber"], "Uber")} post says it has more than 5,000 skills in its internal marketplace, with 100 enabled for each employee by default.</li>
</ul>

<h2 id="background">Quick background: How an agent picks a skill or a tool</h2>
<p>A <b>skill</b> is a folder of instructions that teaches the agent <em>how</em> to do something. An <b>MCP tool</b> is a function on a server that <em>does</em> one thing, such as creating an issue.</p>
<p><b>Loading a skill is itself a tool call.</b> Claude Code calls its <code>Skill</code> tool, Codex reads the file with a shell command such as <code>cat .agents/skills/pdf/SKILL.md</code>. That first call is what I count as “selected” (for Codex, a command naming the skill’s <code>SKILL.md</code>).</p>
<p>A skill and a tool reach the model differently. Skills sit in one listing of names and descriptions, sent with every request. MCP tools are listed by name only, and the model fetches a full definition on demand.</p>
{fig_("fig_how", "How a request reaches a skill or a tool, with MCP tools handled the way Claude Code does it.")}
<p>Between installing a skill and the skill doing its job there are four stages:</p>
<ol>
<li><b>Installed.</b> The skill folder or MCP server is on disk and enabled.</li>
<li><b>Listed.</b> The harness fits names and descriptions into a budget: {A(L["cc_skills"], "1% of the context window in Claude Code")}, {A(L["codex_skills"], "2% in Codex")}. <b>Checked afterwards.</b></li>
<li class="hl"><b>Selected.</b> The model loads the skill or calls the tool. <b>Measured here.</b></li>
<li><b>Used.</b> The instructions are followed and the task gets done. Not measured.</li>
</ol>

<h2 id="setup">The experiment setup</h2>
{fig_("fig_setup", "The same request in four setups, from the target alone to 1,000 other skills (or 791 tools).")}
<p>I needed two things: targets, and a crowd to hide them in.</p>
<ul>
<li><b>Targets:</b> 20 well-known skills ({A(L["anth_skills"], "Anthropic’s")} pdf, xlsx, pptx and docx, {A(L["mattpocock"], "Matt Pocock’s")} tdd and grill-me, and others, full list in <a href="#appendix-a">Appendix A</a>) and 20 everyday MCP tools, such as creating a GitHub issue or getting a stock price.</li>
<li><b>The crowd:</b> 1,000 other real skills, drawn at random from {A(L["sickn33"], "sickn33/agentic-awesome-skills")}, and 771 other real tool definitions, making 791 tools from {N_SERVERS} servers ({A(L["ghmcp"], "GitHub")}, {A(L["cdt"], "Chrome DevTools")}, {A(L["pwmcp"], "Playwright")}, and {N_SERVERS - 3} from {A(L["livemcp_gh"], "LiveMCPBench")}).</li>
</ul>
<p>For each target an LLM wrote six realistic requests with no explicit invocation: no <code>/pdf</code>, no “use the pdf skill” ({A(L["r_prompts"], "all requests")}).</p>
{tab_("Example requests. Every target had six like these.", T_EXAMPLES)}
<p>Each request ran in four setups:</p>
<ol>
<li><b>Alone:</b> only the target, plus what the harness ships ({CC_BUILTIN} built-in skills in Claude Code, 5 in Codex).</li>
<li><b>20:</b> all 20 targets together.</li>
<li><b>~220:</b> the 20 plus 200 from the crowd.</li>
<li><b>All:</b> the 20 plus the whole crowd: 1,000 skills, or 771 tools.</li>
</ol>
<p>Six configurations ran them: Haiku, Sonnet, Opus 5.5 and Fable 5.2 in Claude Code (v{CC_VERSION}, at its default medium effort), and GPT-6 Astra and GPT-6 Sol (medium reasoning) in Codex CLI (v0.160.0). Fable and Astra are the top models of the two families, and Sol is Astra’s sibling at a fifth of the price.</p>
<p>Four details matter for reading the numbers:</p>
<ol>
<li><b>Fake skill bodies.</b> Each skill keeps its real name and description, but its instructions are one line: “reply with one short sentence” (I only needed to know whether the skill was called). MCP tools keep their real definitions and answer every call with “Done.”</li>
<li><b>A fresh folder for every run, and a plain terminal.</b> The folder holds only the installed skills, and sits outside any git repository, so nothing carries over: no memory notes from earlier runs, no project instructions, no git history. Claude Code is started the way a terminal user starts it. Both matter: started from the Claude desktop app, Claude Code gets extra built-in skills and tools, and inside a git repository it shares memory notes between runs and tells the model about the repository.</li>
<li><b>Short observation window.</b> Claude Code was capped at 3 turns for skill requests and 8 for tool requests. Codex has no turn cap.</li>
<li><b>Scoring.</b> For skills, a hit is exactly the designated skill. For tools, it is the designated tool <b>or one I listed beforehand as equivalent</b>, such as another server’s tool for the same job. Result 3 gives both counts. Other picks were rated later by a separate Claude session ({A(L["r_judge"], "prompt and rules")}).</li>
</ol>
<p><b>How to read the numbers.</b> Each configuration got 120 skill requests and 120 tool requests (GPT-6 Astra: the skill requests only). In total that is {CC_RUNS_ALL + GPT_RUNS_ALL:,} runs: {CC_RUNS_ALL:,} in Claude Code, on my Claude subscription (${CC_COST_ALL:.0f} at API list prices, nothing extra to pay), and {GPT_RUNS_ALL:,} in Codex, on a paid OpenAI API key (${GPT_COST_ALL:.0f}), because my ChatGPT subscription kept hitting its rate limits. Brackets are 95% confidence intervals from resampling requests. The limits are in <a href="#limitations-of-the-experiment">Limitations</a>, and all details in the {A(L["r_meth"], "methodology")}.</p>

<h2 id="result-1">Result 1: Skills fade</h2>
{tab_("Share of requests where the agent picked the designated skill, with 95% CIs. Haiku, Sonnet, Opus and Fable ran in Claude Code. GPT-6 Astra and GPT-6 Sol ran in Codex.", T_SKILLS)}
{fig_("fig_hero2", "The same numbers as the chart at the top. GPT-6 Sol is the dashed line, almost on top of GPT-6 Astra. 120 runs per point.")}
<p><b class="take">Take 1:</b> <b>For Haiku, Sonnet and Opus, the decline is already there at 20.</b> These are 20 skills about different things: PDFs, SEO, TDD, animation. Still, Haiku fell from {P(E1[("haiku", "alone")]["rate"])}% to {P(E1[("haiku", "pack20")]["rate"])}%, Sonnet from {P(E1[("sonnet", "alone")]["rate"])}% to {P(E1[("sonnet", "pack20")]["rate"])}%, and Opus from {E1R("opus", "alone")}% to {E1R("opus", "pack20")}%. I expected trouble at a bit higher number than <b>20</b>. See the skill-by-skill results in <a href="#appendix-e">Appendix E</a>.</p>
<p><b class="take">Take 2:</b> <b>A stronger model helps at every size, but none is immune.</b> I hoped a stronger model would fix it. It helps: at every size the order is Haiku, Sonnet, Opus, Fable. Opus 5.5 went {E1LINE("opus")}, against Sonnet’s {E1LINE("sonnet")}, a gap that is clear of the noise only at ~220 skills. Fable 5.2 is far ahead of both and still loses: {E1LINE("fable")}. With 1,020 skills installed, the best model I tested missed almost one request in three!</p>
<p><b class="take">Take 3:</b> <b>In Codex, the model made no difference.</b> I thought the cheaper model would do worse. It drew the same curve as GPT-6 Astra: {LIST(E1R("gpt_sol", st) + "%" for st in ("alone", "pack20", "crowd200", "crowd1000"))}, next to {LIST(E1R("gpt", st) + "%" for st in ("alone", "pack20", "crowd200", "crowd1000"))}.</p>

<h3 id="misses">When the designated skill was not picked, what did the agent do instead?</h3>
{fig_("fig_misses", "Outcomes with 1,020 skills. Hatched: the run hit Claude Code’s 3-turn limit. “No skill detected”: no <code>Skill</code> call in Claude Code, in Codex, no command naming a <code>SKILL.md</code> (reads of Codex’s own skills under <code>skills/.system/</code> are not detected).")}
<p><b class="take">Take 4:</b> <b>Most misses are no skill at all, not a wrong one.</b> I thought the model would pick wrong skills. Instead, most misses were runs where no skill was detected at all: the agent used its built-in tools or simply answered as is.</p>
<p>When the agent did pick another skill, I wanted to know whether that was a fair substitute, such as a near-duplicate (<code>seo</code> for <code>seo-audit</code>), or a wrong turn. A separate Claude session rated every such pick blind, without knowing which model made it or how often, as equivalent, a reasonable first step, related, or inappropriate, following written rules ({A(L["r_judge"], "prompt and rules")}).</p>
<ul>
<li><b>Haiku:</b> {MX("haiku")["none"]} of its {MX("haiku")["n"]} misses had no skill, and {MX("haiku")["tl"]} of those hit the 3-turn limit, so a longer window might have caught later picks.</li>
<li><b>Sonnet:</b> {MX("sonnet")["done"]} of its {MX("sonnet")["n"]} misses ended normally, with no skill. Another {MX("sonnet")["tl"]} ran out of turns.</li>
<li><b>Opus:</b> {MX("opus")["none"]} of its {MX("opus")["n"]} misses had no skill, and {MX("opus")["tl"]} of those hit the 3-turn limit, mostly after searching the folder for the files the request named.</li>
<li><b>Fable:</b> {MF["none"]} of its {MF["n"]} misses had no skill, and {MF["alt"]} picked a different one. {MF["eq"]} of those were rated equivalent, which would make its rate {round(100 * (120 - MF["n"] + MF["eq"]) / 120)}%, not {E1R("fable", "crowd1000")}%.</li>
<li><b>GPT-6 Astra and GPT-6 Sol:</b> about a quarter of their misses picked a different skill. Counting the ones rated equivalent ({MA["eq"]} and {MS["eq"]}) would make their rates {round(100 * (120 - MA["n"] + MA["eq"]) / 120)}% and {round(100 * (120 - MS["n"] + MS["eq"]) / 120)}%, not {E1R("gpt", "crowd1000")}% and {E1R("gpt_sol", "crowd1000")}%.</li>
</ul>
<p>Is the 3-turn limit to blame? Not much. In a separate check I gave Sonnet and Opus 8 turns at 1,020 skills. No run hit the limit any more, and the rate rose by only {CK_PTS["turns"]} points for both, a gain within noise.</p>
<p>One more kind of miss is easy to overlook. Sometimes the agent found the skill’s file on disk and opened it with <code>Read</code> instead of loading the skill. Haiku did this in {READ_ALL["haiku"]} runs across the four setups, the other three models in {READ_ALL["sonnet"] + READ_ALL["opus"] + READ_ALL["fable"]} together. I count these as misses for Claude Code.</p>

<h2 id="result-2">Result 2: What the model actually saw</h2>
<p>At this point, I had a curve and no explanation. Was the listing cut, or did the model choose badly from a full one? So I pointed every skills setup at a stand-in server that records <b>what each harness actually sends</b>, with no model called ({A(L["r_listing"], "scripts and results")}).</p>
{tab_(CAP_T3, T_LISTING)}
<p><b class="take">Take 1:</b> <b>At 20 skills, nothing was cut</b>, so the drop there is the model’s own choice. Everything after that is a different story: <b>the model was choosing from a listing that the harness had already cut.</b></p>

<h3>One skill, three listings</h3>
<p>This example made it clear what's going on. Take <code>{EX}</code> and its six requests, such as “Build a landing page for my design studio. I don’t want it to look generic.”</p>
{tab_(CAP_T4, T_SEEN)}
<p><b class="take">Take 2:</b> <b>Same skill, same requests, different listing.</b> In Claude Code the skill became a bare name among {EX_LOOKALIKES} other names built with the word “frontend” or “design”, and in Codex it was never offered.</p>

<h3>Codex: first shorter list, then gone</h3>
<ul>
<li><b>At ~220 skills,</b> Codex keeps every skill but cuts each description to about {CX200_CHARS} characters. GPT-6 Astra still picked the right skill in {P(E1[("gpt", "crowd200")]["rate"])}% of requests: a name and five words were nearly enough.</li>
<li><b>At 1,020 skills,</b> it listed only {CX1K["entries"]} entries, <b>alphabetically</b> (!!!) up to “developer-listening”, with no descriptions. Of the 20 targets, only {", ".join(f"<code>{t}</code>" for t in CX1K_NAMES[:-1])} and <code>{CX1K_NAMES[-1]}</code> made it in.</li>
</ul>
<p><b class="take">Take 3:</b> <b>In Codex, the cliff is the alphabet.</b> Those three account for {GPT1K_LISTED_HITS} of GPT-6 Astra’s {GPT1K_HITS} hits at 1,020 skills and {SOL1K_LISTED_HITS} of GPT-6 Sol’s {SOL1K_HITS}. So the Codex cliff is the alphabet, not a model choosing badly.</p>
<p>Well, if your skill is called <code>zebra-something</code> and you use GPT models in Codex, I have bad news for you!</p>

<h3 id="claude-cut">Claude Code: every name, few descriptions</h3>
<p><b class="take">Take 4:</b> <b>Claude Code never drops a skill, but it drops descriptions.</b> The listing stops growing at about {CC_CAP:,} characters, already at ~220 skills. At 1,020, only {LS[(CCL, "crowd1000")]["entries_with_description"]} of {_n(LS[(CCL, "crowd1000")]["entries"])} entries had a description, and only {LS[(CCL, "crowd1000")]["targets_with_description"]} of my 20 targets were among them. So the model mostly chooses from <b>bare names</b>. How much a model makes of a bare name is where they differ: {E1R("haiku", "crowd1000")}% for Haiku, {E1R("sonnet", "crowd1000")}% for Sonnet, {E1R("opus", "crowd1000")}% for Opus, {E1R("fable", "crowd1000")}% for Fable.</p>
<p><b class="take">Take 5:</b> <b>Which descriptions survive? The ones you have used.</b> I noticed that the few surviving descriptions were skills I had already used, and it was not a coincidence. Claude Code records how often and how recently you used each skill, across all your projects. My runs had used the targets a lot by then, which is why {LS[(CCL, "crowd1000")]["targets_with_description"]} of them kept a description at 1,020 skills and all 20 did at ~220. In a separate capture I tried two other records:</p>
<ul>
<li><b>A clean record, 1,020 skills:</b> {("none" if LS[("claude-fresh", "crowd1000")]["targets_with_description"] == "0" else LS[("claude-fresh", "crowd1000")]["targets_with_description"])} of the 20 targets had a description.</li>
<li><b>A record seeded with uses of <code>seo-audit</code> and <code>pdf</code>:</b> exactly those two got theirs back.</li>
</ul>

<h3 id="raise-the-cap">Can you just raise the cap?</h3>
<p>Yes, both harnesses have a setting, so I ran the 1,020-skill setup again with the budget at its limit:</p>
{tab_("The listing budget, the setting that raises it, and what raising it did at 1,020 skills (120 requests per model, listings captured with no model called).", T_BUDGET)}
<ul>
<li><b class="take">Take 6:</b> <b>In Claude Code, the full listing gave back {FB_GAIN}.</b> Not what I hoped for. Haiku went from {E1R("haiku", "crowd1000")}% to {FBR("haiku")}, Sonnet from {E1R("sonnet", "crowd1000")}% to {FBR("sonnet")}, Opus from {E1R("opus", "crowd1000")}% to {FBR("opus")}, and Fable from {E1R("fable", "crowd1000")}% to {FBR("fable")}. All still far from their {LIST(E1R(m, "alone") + "%" for m in C3)} with the skill alone. So the cut explains part of the loss, and <b>a thousand full descriptions are their own kind of haystack</b>.</li>
<li><b>As you might guess, it is not free</b> (<a href="#appendix-d">Appendix D</a>). The descriptions travel with every request: at list prices, a Sonnet run went from ${FB_COST["sonnet"][0]:.2f} to ${FB_COST["sonnet"][1]:.2f}, and a Fable run from ${FB_COST["fable"][0]:.2f} to ${FB_COST["fable"][1]:.2f}.</li>
<li><b>In Codex, the maximum only moves the cliff.</b> The list runs about twice as far into the alphabet, to “{FB_CX_LAST}”, so 9 targets are offered instead of {CX1K["targets_listed"]}. GPT-6 Sol picked the right skill in {FB_SOL_LISTED} requests for those nine, and in {FB_SOL_UNLISTED} for the other eleven.</li>
</ul>
<p>One run per request, because a Fable run with a thousand full descriptions costs ${FB_COST["fable"][1]:.2f} and my weekly limits are not bottomless either. So read these as directions, not precise sizes.</p>

<h3>What this means for your skills</h3>
<ul>
<li><b>The name does most of the work.</b> In a big collection it is often all the model gets, so name a skill with the words people will actually type (<a href="#trick-naming">Trick #4</a>).</li>
<li><b>A new skill starts at the back of the queue.</b> In Claude Code, used skills keep their descriptions. Calling a new one by name is the obvious way in (<a href="#trick-search">Trick #5</a>).</li>
<li><b>In Codex, past about {round(int(CX1K["entries"]), -1)} skills, the end of the alphabet does not exist</b> (about 620 at the maximum budget). Beyond that, the only fix I know is fewer skills (<a href="#trick-enable-less">Trick #3</a>).</li>
</ul>

<p>Which of the 20 skills survived is in <a href="#appendix-e">Appendix E</a>.</p>

<h2 id="result-3">Result 3: MCP tools hold up better</h2>
<p>Then I repeated the design with 20 everyday MCP tools (each served from its real published definition) and expected the same collapse.</p>
<p><b class="take">Take 1:</b> <b>To my surprise, the tools held up, in both harnesses.</b> With the target tool alone, the agent picked it for {LIST(NB(m, "mcp_alone") + "% (" + MNAME[m] + ")" for m in T4)} of the single-step requests. With all 791 tools installed, for {LIST(NB(m, "mcp_crowdall") + "%" for m in T4)}. Skills, remember, fell to {LIST(E1R(m, "crowd1000") + "%" for m in T4)}.</p>
{fig_("fig_fade", "Skills (solid) against the 15 single-step MCP tool targets (dashed), with 95% CIs. Haiku, Sonnet, Opus and Fable ran in Claude Code, GPT-6 Sol in Codex. The buttons show or hide each kind; the chart opens with the tools only. Different tasks and scoring rules, the x axis is not to scale.",
        attrs=' id="fade-fig"', pre='<div class="chartctl" role="group" aria-label="Show in the chart" hidden><button type="button" data-kind="tools" aria-pressed="true">MCP tools</button><button type="button" data-kind="skills" aria-pressed="true">Skills</button></div>')}
<p><b class="take">Take 2:</b> <b>The tools did lose a little, but nothing like skills.</b> From the target alone to all 791 tools, the models lost {MCP_LOSS} points on these requests. With 1,020 skills, they lost {SK1K_LOSS} points.</p>
<p><b class="take">Take 3:</b> <b>Counted strictly, tools lose more, and still less than skills.</b> A tool hit counts the designated tool or an equivalent one, and with 791 tools installed there are many equivalents: the GitHub server’s newer tool for writing issues, a column chart for a bar chart. If I count only the exact designated tool, the rate with all 791 tools is {LIST(P(E2[(m, "mcp_crowdall")]["nonbrowser_exact_rate"]) + "%" for m in T4)}, so the drop from the tool alone is {EXACT_LOSS} points. For Claude Code that is a lower bound, because I stop a run at the first accepted call. On this stricter count tools still lost less than skills for every model, but for Fable only just: {_exd["fable"][0]} points against {_exd["fable"][1]}. For skills, equivalents are rarer: counting the skills rated equivalent adds at most {SK_EQ_MAX} points at 1,020 skills.</p>
{tab_("Share of single-step tool requests where the agent called the designated tool (or an equivalent one), with 95% CIs.", T_MCP)}
<p><b class="take">Take 4:</b> <b>Neither harness sends all the tool definitions.</b> Claude Code lists MCP tools by name and has the model look a definition up with <code>ToolSearch</code>. Codex goes further: its first request named no MCP tool at all, only a tool for searching them. That is the main difference from skills, where everything hangs on one listing (<a href="#why">why that matters</a>).</p>
<p class="note">Five of the 20 tools need a first step, such as opening a page before a screenshot, and a tool for that exists only in the two larger setups. There the agent took both steps in {round(100 * BRW_ALL[0] / BRW_ALL[1])}% of requests ({BRW_ALL[0]} of {BRW_ALL[1]}). I keep these five out of the curve.</p>

<h2 id="result-4">Result 4: Skills and tools together</h2>
<p>Real agents have both skills and MCP tools. So I installed both kinds together, in two sizes: a small mix of <b>100 skills and 437 tools</b>, and a large mix of <b>400 skills and all 791 tools</b>. The requests were the same kind as before, each written for one skill or one tool. Haiku, Sonnet and Opus ran this part.</p>
{tab_("Share of requests where the agent picked the designated skill or tool, with skills and tools installed together (highlighted rows). Grey rows: the same models with only skills or only tools installed, for comparison. Tool requests: the 15 single-step targets. The mixes have five more skill targets, from trending repos.", T_MIX)}
<p><b class="take">Take 1:</b> <b>Tools held up about as well as on their own.</b> With the large mix, the designated tool was picked in {LIST(P(EC[(m, "single-step tool requests", "mixed_larger")]["rate"]) + "%" for m in CM)} of requests, a few points below the {LIST(NB(m, "mcp_crowdall") + "%" for m in CM)} with the tools only.</p>
<p><b class="take">Take 2:</b> <b>Skills did not fall further.</b> With 400 skills plus all the tools, Sonnet and Opus picked the skill far more often than with 1,020 skills and no tools, and Haiku stayed as low as before.</p>
<p><b class="take">Take 3:</b> <b>The listing explains it again.</b> In both mixes all 20 targets from Result 1 kept their descriptions, as they did at ~220 skills, while at 1,020 skills only {LS[(CCL, "crowd1000")]["targets_with_description"]} did. The mixes also used a different set of extra skills, so I can’t say the tools helped or hurt.</p>
<p>When the agent skipped the skill, it rarely reached for an MCP tool instead ({MIXMISS["mcp"]} of {MIXMISS["n"]} misses). It mostly <b>used only built-in tools</b> ({MIXMISS["builtin"]} of {MIXMISS["n"]}): “Merge invoice-jan.pdf and invoice-feb.pdf” became two <code>Glob</code> searches in the folder and “I couldn’t find the files”.</p>

<h2 id="why">Why do skills fade while tools hold up?</h2>
{fig_("fig_forest", "Change from the target alone, in percentage points, with 95% CIs, model by model. Filled dots: skills, 120 requests. Hollow dots: single-step MCP tools, 90 requests. GPT-6 Astra ran the skills experiment only.")}
<p>I can’t open the models and look inside, but four explanations fit what I saw. The first is measured, the other three are my guesses:</p>
<ol>
<li><b>Skills lose their descriptions, but tools can be searched.</b> A skill listing is like <b>a restaurant menu printed on one page</b>: the more dishes, the smaller the print. Tools are more like asking the waiter: the model searches and gets the full definition back. Retrieving a few tools instead of listing them all raised selection from 13.6% to 43.1% in {A(L["ragmcp"], "RAG-MCP")}.</li>
<li><b>Tools match the words of a request, and skills match its meaning.</b> A tool name is a verb the request nearly repeats (<code>create_issue</code>). A skill describes a workflow in broad words its neighbours share ({A(L["nolima"], "NoLiMa")}, {A(L["rot"], "Context Rot")}).</li>
<li><b>An action needs a tool, but a goal does not.</b> “Open an issue” cannot be done without the GitHub tool. “Rewrite the copy on our homepage” can ({A(L["metatool"], "MetaTool")}).</li>
<li><b>Models have simply practised tools longer.</b> Tool calling has been part of model training for years, while skills are a much newer idea. My guess is that post-training has not caught up with skills yet, so the habit of checking the skill list first is weaker than the habit of calling a tool.</li>
</ol>
<p>A toy calculation of the dilution idea is in <a href="#appendix-c">Appendix C</a>.</p>

<h2>What you can do about it</h2>
<h3 id="trick-check"><span class="take">[Trick #1]</span> Check what is actually exposed</h3>
<p>In Claude Code, <code>/context</code> shows the size of your skill listing and {A(L["cc_skills"], "<code>/doctor</code> estimates what the listing costs and names its biggest contributors")}. When the listing overflows, Claude Code only writes a warning to its debug log (<code>claude --debug</code>). In my Codex runs I saw no warning at all. Since November 2026, {A(L["skills_mcp"], "MCP servers can ship skills too")}, so your listing can grow without you installing anything. This is the first thing I would check.</p>
<h3 id="trick-budget"><span class="take">[Trick #2]</span> Raise the listing budget, if you can afford it</h3>
<ul>
<li><b>Claude Code:</b> {A(L["cc_budget"], "<code>skillListingBudgetFraction</code>")} in your settings (default <code>0.01</code>), or the environment variable {A(L["cc_env"], "<code>SLASH_COMMAND_TOOL_CHAR_BUDGET</code>")} in characters ({A(L["cc_skills"], "how the listing budget works")}).</li>
<li><b>Codex:</b> <code>skills.max_context_tokens</code> in <code>config.toml</code>, up to 10,000 ({A(L["codex_skills"], "Codex documentation on skills")}).</li>
</ul>
<p>It helped less than I hoped (<a href="#raise-the-cap">Result 2</a>), and every request carries the longer listing. It makes sense when you are a little over the budget, not ten times over.</p>
<h3 id="trick-enable-less"><span class="take">[Trick #3]</span> Enable less, per project</h3>
<p>If I had to pick one trick, this is it. Enable plugins per project, turn off unused skills with <code>/skills</code>, and if you only need <code>pdf</code> from a 3,000-skill collection, install <code>pdf</code>. {A(L["uber"], "Uber")} points the same way: it keeps about 100 skills always on out of 5,000, and its tests found that removing words, and sometimes whole skills, can help.</p>
<h3 id="trick-naming"><span class="take">[Trick #4]</span> Name skills so they survive a cut listing</h3>
<p>When the listing is cut, the name is often all the model gets (<a href="#result-2">Result 2</a>). So the name has to do the description’s job.</p>
<ul>
<li><b>Name the action and the object.</b> <code>merge-pdfs</code> tells the model when to use it. <code>pdf-toolkit</code> or <code>helper</code> does not. In my sample, names that say exactly what the skill makes (<code>json-canvas</code>, <code>pptx</code>, <code>xlsx</code>, <code>docx</code>) held up best, though <code>pdf</code> did not.</li>
<li><b>Use a word nobody else uses.</b> At 1,020 skills, <code>seo-audit</code> sat among {SEO_LOOKALIKES} other names with “seo” in them. It even kept its description, and Sonnet still picked it in {PT("sonnet", "seo-audit", "crowd1000")} runs.</li>
<li><b>In Codex, the alphabet matters.</b> Past its budget, Codex lists skills alphabetically and drops the rest: at 1,020 skills it stopped at “developer-listening”. A skill that has to be found should not start with a z. This works around one harness’s cut, it is not a fix.</li>
<li><b>Split fat skills into smaller, specific ones</b> (untested). A skill that does five things gets a vague name, and once the listing is cut, the name may be all the model sees. Each split adds an entry to the listing, so split only skills that really do different things.</li>
</ul>
<h3 id="trick-search"><span class="take">[Trick #5]</span> Try other ways to discover and invoke (untested here)</h3>
<ul>
<li><b>Name the skill in the request.</b> If a skill must run, say so: type <code>/skill-name</code> or write “use the pdf skill” instead of hoping the agent finds it. My test requests never did this on purpose, which is exactly when skills get lost.</li>
<li><b>Use a router skill or a hook.</b> {A(L["spence"], "A hook that makes Claude evaluate skills before answering")} took skill activation from about 50% to 100% in {A(L["spence2"], "Scott Spence’s tests")} with Sonnet 4.5 (22 prompts, two runs). {A(L["uber"], "Uber")} keeps about 100 skills on by default and uses a <code>find-skills</code> skill to search the other 5,000.</li>
<li><b>Search instead of listing.</b> In your own agent, use the Claude API’s {A(L["toolsearch"], "tool search tool")}, or embed the descriptions and retrieve the closest few.</li>
</ul>

<h2 id="check-your-own-agent">Try the new skill I’ve built: <span class="hl-name">Fitting Room</span></h2>
<p>I packaged the analysis from this article as a skill you can run on your own setup: {A(L["fitroom"], "Fitting Room")}. It runs your agent on real requests, first with only the right skill installed and then with your whole collection, and shows which skills it stops picking ({A(L["fitdemo"], "here is a demo report")}). Yes, a skill that checks whether your skills get picked. Let’s hope your harness picks it!</p>

<h2>Limitations of the experiment</h2>
<p>This is obviously not a benchmark but a small weekend experiment. Here is what it cannot show:</p>
<ol>
<li><b>Selection, not quality.</b> A run without the skill can still produce a fine answer.</li>
<li><b>Selected means the agent tried to load it.</b> I counted the first call that loads the skill: Claude Code’s <code>Skill</code> call, or a Codex command naming the skill’s <code>SKILL.md</code>. I did not check that the skill actually loaded.</li>
<li><b>Reading the skill’s file is not a hit.</b> In Claude Code I count only a <code>Skill</code> call. An agent that opened the designated skill’s file with <code>Read</code> counts as a miss (Result 1), although in Codex that same act is how a skill gets loaded.</li>
<li><b>Tool hits count equivalents</b>, skill hits do not. Result 3 gives the tool numbers both ways.</li>
<li><b>The listing was captured around the runs</b>, not inside them: before, between and after, with no model called. The entries and the described skills were the same each time.</li>
<li><b>The usage record is mine.</b> Past ~220 skills, Claude Code keeps descriptions for skills it has seen used, and my test runs had used the targets a lot. With a clean record fewer targets keep a description (Result 2), so a new user would likely see lower numbers at ~220 skills and above.</li>
<li><b>The folder is not quite empty.</b> It holds the installed skill folders, so a file search can come across a skill’s file. The shell is turned off in Claude Code, while Codex has a read-only one.</li>
<li><b>Few samples.</b> One run per request, one random draw of extra skills and six LLM-written requests per target. The confidence intervals cover the choice of requests, not the draw of extra skills or the request wording.</li>
<li><b>Configurations, not models.</b> Models can be compared inside one harness, not across the two.</li>
<li><b>Default settings, and one way of starting the agent.</b> Claude Code ran at its default medium effort, started from a plain terminal. Both move the numbers. In separate checks at 20 skills, high effort raised Opus’s rate by {CK_PTS["effort"]} points, and starting Claude Code from the Claude desktop app, which adds 4 built-in skills and 3 tools, lowered it by {CK_PTS["env_opus"]} points (Sonnet’s by {CK_PTS["env_sonnet"]}). Expect different numbers in a different setup or Claude Code version.</li>
<li><b>Thinner data for Fable and Codex.</b> Fable and the Codex models had no mixed setups, and GPT-6 Astra ran the skills experiment only.</li>
</ol>
<p>The {A(L["r_meth"], "full methodology")}, all data, and all scripts are in {A(L["repo"], "the GitHub repo")}.</p>

<h2>Conclusion</h2>
<p>I started with a simple question: what happens if I install a thousand skills and tools, will it get more capable? And found a surprising gap between installing a skill and having it picked. Here is the whole story, take by take:</p>
<!--takes-->
<p>After this post, I still install skills. I just stopped assuming they are used...</p>
<p>Thanks for reading! Congrats if you made it to the end. If you run the check on your own setup, tell me what you got. And if you spot a mistake, please share in comments!</p>

<details class="fold"><summary><h2 id="appendix-a">Appendix A: The 20 target skills</h2></summary>
{tab_("The 20 target skills, where they come from, and one of their six requests.", SK_TABLE)}
</details>

<details class="fold"><summary><h2 id="appendix-b">Appendix B: A survey of 42 popular skill repos</h2></summary>
<p>Before the experiment I cloned 42 popular skill repositories, found through GitHub topic searches plus seven repos {A(L["trending"], "trending this month")}, and checked them with a static script: frontmatter, names, file links, bundled scripts and size. No code was run. They contain 14,418 <code>SKILL.md</code> files with 7,848 distinct contents, counting each skill name once per repo gives 6,908 skills.</p>
<ul>
<li><b>Few bundled tests.</b> Test or eval files for 2.6% of skills (177 of 6,908), and none at all in 64% of the repos (27 of 42). Tests can live elsewhere: {A(L["marketing"], "coreyhaines31/marketingskills")} ships evals for all 53 of its skills.</li>
<li><b>Many repeated files.</b> 46% of the files (6,570 of 14,418) repeat another file’s content, mostly the same skill shipped once per packaging format. Structural problems (broken links, missing scripts, invalid names) were rare: 0–3% of skills each.</li>
<li><b>Shared names.</b> 831 skill names appear in two or more repos. For 32% of them (270 of 831), at least two repos carry nearly identical descriptions, for example 18 of Anthropic’s 20 skills inside {A(L["davila7"], "davila7/claude-code-templates")}. A shared name is not always the same skill: <code>seo-audit</code> exists in five repos with five different descriptions.</li>
<li><b>Size.</b> Claude Code’s listing budget is 1% of the context window: about {CC_CAP:,} characters for today’s models with a 1M window (what my runs got), and about 8,000 for a 200K window. Installed whole, {SV_OVER30} of the {SV_N} repos ({P(SV_OVER30 / SV_N)}%) have more description text than the larger budget, and {SV_OVER8} ({P(SV_OVER8 / SV_N)}%) more than the smaller. The largest is roughly {round(SV_MAX / CC_CAP)} times over the larger one. Anthropic’s own 20 skills, at about {round(SV_ANTH, -2):,} characters, fit a 1M window and are slightly over a 200K one.</li>
</ul>
{fig_("fig_weight", "Estimated size of the skill descriptions if you install each collection whole. The red line is roughly Claude Code’s listing budget for a 1M window, the dotted red line the budget for a 200K window.")}
<p><b>Overlapping collections.</b> Whether two copies of a skill are both exposed depends on how you install them. {A(L["cc_skills"], "Claude Code namespaces plugin skills")} as <code>/plugin-name:skill-name</code>, so both load. {A(L["codex_skills"], "Codex’s documentation")} says same-name skills are not merged. Copying folders by hand into one skills folder keeps one copy. I deduplicated names in my setups, so the experiment did not measure duplicates.</p>
</details>

<details class="fold"><summary><h2 id="appendix-c">Appendix C: A toy calculation about dilution</h2></summary>
<p>This is illustrative arithmetic, not a model of these agents, and nothing in my data measures attention. It only shows why “more entries can dilute a match” is a reasonable thing to test.</p>
<p>In a transformer, each attention head turns scores into weights with a softmax, and within one head the weights add up to 1:</p>
<p class="formula"><i>a<sub>i</sub></i> = e<sup><i>s<sub>i</sub></i></sup> / Σ<sub><i>j</i></sub> e<sup><i>s<sub>j</sub></i></sup></p>
<p>Now a cartoon with several assumptions: each skill description is one block, the target’s weight before normalising (e<sup><i>s</i></sup>) is 20 times that of every unrelated skill, which means a score higher by ln 20 ≈ 3, look-alikes get the same weight as the target, scores do not change when entries are added, and nothing else is in the context. Then the target’s share is 20 / (20 + <i>n</i>) for <i>n</i> unrelated skills, and 20 / (20 + 20<i>k</i> + <i>n</i>) if <i>k</i> of them are look-alikes:</p>
{fig_("fig_attn", "Toy arithmetic under the assumptions in the text. Real models have many heads and layers, scores change with the input, and an attention weight is not a probability of selecting a skill.")}
<p>Nakanishi’s {A(L["ssmax"], "Scalable-Softmax")} paper describes a related effect, attention weights flattening as inputs grow, and proposes a fix. That is background research, not evidence about my runs.</p>
</details>

<details class="fold"><summary><h2 id="appendix-d">Appendix D: What this cost</h2></summary>
{tab_("What the runs in this post cost.", T_COST)}
<p>The GPT-6 figures are calculated from the token usage Codex reported, at OpenAI’s list prices ({A(L["price"], "Astra")}, {A(L["price_sol"], "Sol")}, Sol’s cache-write price is not listed, and I assumed the same ratio as Astra’s), and not reconciled against the invoice ({A(L["r_cost"], "per-batch breakdown")}). The Claude Code list prices leave out the tool runs that I stopped as soon as the designated tool was called, because a stopped run reports no cost.</p>
</details>

<details class="fold"><summary><h2 id="appendix-e">Appendix E: Which skills kept being selected</h2></summary>
{fig_("fig_dumbbell", "Sonnet: each skill alone (hollow dot) and among 1,020 others (filled dot), 6 runs each, grouped by where it ends up. Each dot is 6 requests run once, so a difference of a run or two is not a ranking.")}
<p><code>json-canvas</code> stayed at {PT("sonnet", "json-canvas", "crowd1000")}, <code>seo-audit</code> went from {PT("sonnet", "seo-audit", "alone")} to <b>{PT("sonnet", "seo-audit", "crowd1000")}</b>. A skill held up if its description survived the cut and nothing else looked like it (<code>grill-me</code>, <code>json-canvas</code>, <code>pptx</code>), or if its name says it all (<code>xlsx</code>, <code>docx</code>). It vanished if the model believes it can do the job without help: write copy, find a bug, audit SEO. Observations over 20 skills, not a test.</p>
</details>

<details class="fold"><summary><h2 id="references">References</h2></summary>
<ol class="refs">
<li>Code, data and methodology for this post: {A(L["repo"], "galinaalperovich/closet-full-of-skills")}</li>
<li>{A(L["cc_skills"], "Claude Code documentation: Skills")}</li>
<li>{A(L["codex_skills"], "Codex documentation: Build skills")}</li>
<li>{A(L["spec"], "Agent Skills specification")}</li>
<li>{A(L["anth_skills"], "anthropics/skills")} · {A(L["sickn33"], "sickn33/agentic-awesome-skills")} · {A(L["mattpocock"], "mattpocock/skills")} · {A(L["obsidian"], "obsidianmd/obsidian-skills")} · {A(L["marketing"], "coreyhaines31/marketingskills")} · {A(L["davila7"], "davila7/claude-code-templates")}</li>
<li>Trending skills used in Result 4: {A(L["hallmark"], "Nutlope/hallmark")} · {A(L["cfsec"], "cloudflare/security-audit-skill")} · {A(L["claudeseo"], "AgriciDaniel/claude-seo")} · {A(L["ffmpeg"], "kajisho5/ffmpeg-skill")} · {A(L["igskill"], "Jakeschincariol/instagram-agent-skill")}</li>
<li>MCP sources: {A(L["ghmcp"], "github/github-mcp-server")} · {A(L["cdt"], "ChromeDevTools/chrome-devtools-mcp")} · {A(L["pwmcp"], "microsoft/playwright-mcp")} · {A(L["livemcp_gh"], "LiveMCPBench")} ({A(L["livemcp"], "paper")})</li>
<li>Kamradt. {A(L["niah"], "Needle in a Haystack: pressure testing LLMs")} (2023)</li>
<li>Huang et al. {A(L["metatool"], "MetaTool Benchmark for Large Language Models: Deciding Whether to Use Tools and Which to Use")} (ICLR 2024)</li>
<li>Kate et al. {A(L["longfunc"], "LongFuncEval: Measuring the effectiveness of long context models for function calling")} (2025)</li>
<li>Liu et al. {A(L["wild"], "How Well Do Agentic Skills Work in the Wild: Benchmarking LLM Skill Usage in Realistic Settings")} (2026)</li>
<li>Gan &amp; Sun. {A(L["ragmcp"], "RAG-MCP: Mitigating Prompt Bloat in LLM Tool Selection via Retrieval-Augmented Generation")} (2025)</li>
<li>Anthropic: {A(L["toolsearch"], "Tool search tool")} · {A(L["advtool"], "Advanced tool use")}</li>
<li>Reports about skills: {A(L["i81081"], "claude-code#81081")} · {A(L["i56710"], "#56710")} · {A(L["i64606"], "#64606")} · {A(L["i10768"], "#10768")} · {A(L["c19679"], "codex#19679")} · {A(L["r_cc"], "r/ClaudeCode")} · {A(L["r_hell"], "r/claudeskills")} · {A(L["fsck"], "Jesse Vincent")}</li>
<li>Reports about MCP tools: {A(L["i6915"], "claude-code#6915")} · {A(L["i7328"], "#7328")} · {A(L["i37793"], "#37793")} · {A(L["i11364"], "#11364")} · {A(L["cursor40"], "Cursor forum 1")} · {A(L["cur79686"], "Cursor forum 2")} · {A(L["g21823"], "gemini-cli#21823")} · {A(L["r_mcp1"], "r/mcp 1")} · {A(L["r_mcp2"], "r/mcp 2")}</li>
<li>{A(L["spence"], "Scott Spence: How to make Claude Code skills activate reliably")} and {A(L["spence2"], "his later measurements")} · {A(L["romanov"], "Serhii Romanov: How to test Claude Code skill triggering across models")} · {A(L["seleznov"], "Ivan Seleznov: 650 trials")} · {A(L["crosley"], "Blake Crosley: The skills my agent could not see")}</li>
<li>{A(L["contextbolt"], "ContextBolt: Too Many MCP Servers? What Each One Costs, Measured")}</li>
<li>{A(L["uber"], "Uber Engineering: How Uber Evals 1 Million Agent Skill Invocations a Month")} (November 2026)</li>
<li>{A(L["skills_mcp"], "Claude: MCP servers can now ship skills, run tasks, and more")} (2026)</li>
<li>Modarressi et al. {A(L["nolima"], "NoLiMa: Long-Context Evaluation Beyond Literal Matching")} (ICML 2025)</li>
<li>Hong, Troynikov &amp; Huber. {A(L["rot"], "Context Rot: How Increasing Input Tokens Impacts LLM Performance")} (Chroma, 2025)</li>
<li>Nakanishi. {A(L["ssmax"], "Scalable-Softmax Is Superior for Attention")} (2025)</li>
</ol>
</details>
</article>
"""
CHART_JS = """<script>
/* Show or hide skills and tools in the skills-vs-tools chart. At least one kind stays visible. */
(() => {
  const f = document.getElementById('fade-fig'); if (!f) return;
  const ctl = f.querySelector('.chartctl'); ctl.hidden = false;   // the buttons appear only where they work
  const sk = f.querySelector('.chartctl button[data-kind="skills"]'); sk.setAttribute('aria-pressed', 'false'); f.classList.add('hide-skills');   // start with the tools only
  f.querySelectorAll('.chartctl button').forEach(b => b.addEventListener('click', () => {
    const k = b.dataset.kind, on = b.getAttribute('aria-pressed') !== 'true';
    const other = f.querySelector('.chartctl button:not([data-kind="' + k + '"])');
    if (!on && other.getAttribute('aria-pressed') !== 'true') return;
    b.setAttribute('aria-pressed', on ? 'true' : 'false');
    f.classList.toggle(k === 'skills' ? 'hide-skills' : 'hide-tools', !on);
  }));
})();
</script>
<script>
/* Interactive charts: the values shown are the ones already in each chart's <title> elements. */
(() => {
  const NS = 'http://www.w3.org/2000/svg';
  const tip = document.createElement('div'); tip.className = 'chart-tip'; tip.setAttribute('aria-hidden', 'true'); document.body.appendChild(tip);
  const esc = t => t.replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const place = (x, y) => { const r = tip.getBoundingClientRect(); let L = x + 14, T = y + 14;
    if (L + r.width > innerWidth - 8) L = x - r.width - 14; if (T + r.height > innerHeight - 8) T = y - r.height - 14;
    tip.style.transform = `translate(${Math.max(8, L)}px, ${Math.max(8, T)}px)`; };
  const show = (html, x, y) => { tip.innerHTML = html; tip.style.opacity = 1; place(x, y); };
  const hide = () => { tip.style.opacity = 0; };
  document.querySelectorAll('figure svg').forEach(svg => {
    const marks = [...svg.querySelectorAll('title')].map(t => { const el = t.parentElement; el.dataset.tip = t.textContent; t.remove(); return el; });
    if (!marks.length) return;
    const circles = marks.filter(m => m.tagName === 'circle');
    if (svg.querySelector('polyline') && circles.length === marks.length) {
      // Line chart: a crosshair snaps to the nearest x position and lists every series there.
      const host = circles[0].parentNode, groups = new Map();
      circles.forEach(c => { const x = +c.getAttribute('cx'); if (!groups.has(x)) groups.set(x, []); groups.get(x).push(c); });
      const xs = [...groups.keys()].sort((a, b) => a - b);
      const ys = circles.map(c => +c.getAttribute('cy'));
      const cross = document.createElementNS(NS, 'line');
      cross.setAttribute('y1', Math.min(...ys) - 20); cross.setAttribute('y2', Math.max(...ys) + 20);
      Object.entries({stroke: 'currentColor', 'stroke-opacity': '.35', 'stroke-dasharray': '3 3'}).forEach(([k, v]) => cross.setAttribute(k, v));
      cross.style.display = 'none'; cross.style.pointerEvents = 'none'; host.insertBefore(cross, host.firstChild);
      let idx = -1;
      const render = (i, cx, cy) => {
        idx = i; const x = xs[i], pts = groups.get(x).slice().sort((a, b) => a.getAttribute('cy') - b.getAttribute('cy'));
        circles.forEach(c => c.setAttribute('r', 5)); pts.forEach(c => c.setAttribute('r', 7));
        cross.setAttribute('x1', x); cross.setAttribute('x2', x); cross.style.display = '';
        const head = pts[0].dataset.tip.split(': ')[0].split(', ').slice(-1)[0];
        const rows = pts.map(c => { const [lhs, val] = c.dataset.tip.split(': '); const name = lhs.split(', ').slice(0, -1).join(', ');
          return `<div><span class="sw" style="background:${c.getAttribute('stroke')}"></span>${esc(name)}: <b>${esc(val)}</b></div>`; }).join('');
        show(`<div class="hd">${esc(head)}</div>${rows}`, cx, cy);
      };
      const nearest = e => { const pt = svg.createSVGPoint(); pt.x = e.clientX; pt.y = e.clientY;
        const p = pt.matrixTransform(host.getScreenCTM().inverse()); let best = 0;
        xs.forEach((x, i) => { if (Math.abs(x - p.x) < Math.abs(xs[best] - p.x)) best = i; }); return best; };
      svg.addEventListener('pointermove', e => render(nearest(e), e.clientX, e.clientY));
      svg.addEventListener('pointerdown', e => render(nearest(e), e.clientX, e.clientY));
      const reset = () => { hide(); cross.style.display = 'none'; circles.forEach(c => c.setAttribute('r', 5)); };
      svg.addEventListener('pointerleave', reset);
      svg.setAttribute('tabindex', '0');
      svg.addEventListener('keydown', e => {
        if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return; e.preventDefault();
        const i = Math.min(xs.length - 1, Math.max(0, idx + (e.key === 'ArrowRight' ? 1 : -1)));
        const r = svg.getBoundingClientRect(); render(i, r.left + r.width / 2, r.top + 20); });
      svg.addEventListener('blur', reset);
    } else {
      // Bars, segments, dots: a tooltip on the hovered mark, others fade. Small dots get a larger invisible target.
      marks.forEach(m => {
        let target = m;
        if (m.tagName === 'circle') { target = document.createElementNS(NS, 'circle');
          ['cx', 'cy'].forEach(a => target.setAttribute(a, m.getAttribute(a))); target.setAttribute('r', 12); target.setAttribute('fill', 'transparent');
          m.after(target); }
        const on = e => { svg.classList.add('dim'); m.classList.add('on'); show(esc(m.dataset.tip), e.clientX, e.clientY); };
        target.addEventListener('pointerenter', on); target.addEventListener('pointerdown', on);
        target.addEventListener('pointermove', e => place(e.clientX, e.clientY));
        target.addEventListener('pointerleave', () => { svg.classList.remove('dim'); m.classList.remove('on'); hide(); });
      });
    }
  });
  document.addEventListener('pointerdown', e => { if (!e.target.closest('figure svg')) hide(); });
  // folded appendices: open the section a link points into
  const openFor = h => { if (!h || h.length < 2) return; const el = document.getElementById(decodeURIComponent(h.slice(1))); const d = el && el.closest('details.fold'); if (d) d.open = true; };
  document.addEventListener('click', e => { const a = e.target.closest('a[href^="#"]'); if (a) openFor(a.getAttribute('href')); });
  addEventListener('hashchange', () => openFor(location.hash)); openFor(location.hash);
  addEventListener('scroll', hide, {passive: true});
})();
</script>"""

import html as _html
def add_toc(body):
    used, items = set(re.findall(r'id="([^"]+)"', body)), []
    def slug(t):
        b = re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:60] or "section"; s_, k = b, 2
        while s_ in used: s_, k = f"{b}-{k}", k + 1
        used.add(s_); return s_
    def fix(m):
        tag, attrs, inner = m.group(1), m.group(2) or "", m.group(3)
        text = _html.unescape(re.sub(r"<[^>]+>", "", inner)).strip()
        hid = re.search(r'id="([^"]+)"', attrs)
        hid = hid.group(1) if hid else slug(text)
        items.append((tag, hid, text))
        return f'<{tag} id="{hid}">{inner}</{tag}>' if 'id="' not in attrs else m.group(0)
    body = re.sub(r"<(h[23])((?:\s+[^>]*)?)>(.*?)</\1>", fix, body, flags=re.S)
    out, open_sub = ['<nav class="toc" aria-label="Contents"><details open><summary>Contents</summary><ol>'], False
    for tag, hid, text in items:
        a = f'<a href="#{hid}">{_html.escape(text)}</a>'
        if tag == "h2":
            if open_sub: out.append("</ol></li>"); open_sub = False
            elif len(out) > 1: out.append("</li>")
            out.append(f"<li>{a}")
        else:
            if not open_sub: out.append("<ol>"); open_sub = True
            out.append(f"<li>{a}</li>")
    out.append("</ol></li>" if open_sub else "</li>"); out.append("</ol></details></nav>")
    return body.replace("<!--toc-->", "".join(out), 1)
body = add_toc(body)

# Takes: one running number through the post, and the same points, reworded as a story, listed in the conclusion
TAKE_STORY = [
    "With just 20 unrelated skills installed, Haiku, Sonnet and Opus already picked the right skill less often.",
    "A stronger model helps at every size, but none is immune.",
    "In Codex, the cheaper model did as well as the bigger one.",
    "Most misses are no skill at all, not a wrong one: the agent just does the work itself.",
    "At 20 skills nothing was cut from the listing, so that first drop is the model’s own choice.",
    "Past that, the same skill is picked when its description is listed and lost when only its name is.",
    "In Codex, past its budget, the cliff is the alphabet.",
    "Claude Code never drops a skill, but it drops descriptions.",
    "The descriptions that survive belong to the skills you have used before.",
    f"Raising the listing budget gave back only {FB_GAIN}.",
    "MCP tools held up much better, in both harnesses.",
    "They lost a little, but nothing like skills.",
    "Counted strictly, tools lose more, and still less than skills.",
    "Neither harness sends all the tool definitions: tools get searched, skills get listed.",
    "With skills and tools installed together, the tools still held up.",
    "And skills did not fall further when tools were added.",
    "The listing explains it again: what the model could read decided what it picked.",
]
import re as _re
_tk = _re.findall(r'<b class="take">Take \d+:</b> <b>(.*?)</b>', body)
assert len(_tk) == len(TAKE_STORY), (len(_tk), _tk)
_cnt = iter(range(1, len(_tk) + 1))
def _take_label(m):
    n = next(_cnt); return f'<b class="take" id="take-{n}">Take #{n}:</b>'   # an anchor, so the conclusion can link to it
body = _re.sub(r'<b class="take">Take \d+:</b>', _take_label, body)
# the tricks, one line each, linked to their sections (labels and anchors as in "What you can do about it")
TRICK_STORY = [
    ("trick-check", "Check what is actually exposed: the size of your skill listing, and whether descriptions get dropped."),
    ("trick-budget", "Raise the listing budget, if you can afford the longer requests."),
    ("trick-enable-less", "Enable fewer skills, per project."),
    ("trick-naming", "Name skills so they survive a cut listing: the action, the object, a word nobody else uses."),
    ("trick-search", "Make the skill easy to find: name it in the request, add a router skill or hook, or search instead of listing."),
]
assert [a for a, _ in TRICK_STORY] == _re.findall(r'<h3 id="(trick-[a-z-]+)">', body)
body = body.replace("<!--takes-->", '<ul class="plain takes">' + "".join(f'<li><a href="#take-{i}"><b class="take">Take #{i}:</b></a> {t}</li>' for i, t in enumerate(TAKE_STORY, 1)) + "</ul>"
                    + '<p>These are the tricks you can try to fix it:</p><ul class="plain tricks">'
                    + "".join(f'<li><a href="#{a}"><b class="take">Trick #{i}:</b></a> {t}</li>' for i, (a, t) in enumerate(TRICK_STORY, 1)) + "</ul>")
html = f'<title>A Closet Full of Skills</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&display=swap">\n<style>{css}</style>\n{body}\n{CHART_JS}'
open(os.path.join(B, "skills-mcp-post.html"), "w").write(html)
print("ok", len(html))
