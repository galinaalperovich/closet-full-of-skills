# A Closet Full of Skills and Nothing to Wear

**The more skills you install, the less often your coding agent picks the right one. MCP tools hold up better.** Measured with up to 1,000 skills and 791 MCP tools in Claude Code and Codex.

This repository has everything behind the blog post: the requests, the experiment scripts, every result record, the analysis that turns those records into the published numbers, the captured skill listings, the methodology, and the post itself. You can reproduce every number without spending anything, and re-run the experiments if you want to pay for it.

**Read the post: https://galinaalperovich.github.io/closet-full-of-skills/**

The page is `docs/index.html`, built from the sources in [`post/`](post/). The figures are also exported as PNGs in [`post/images/`](post/images/). A readable Markdown copy of the post is in [`post/post.md`](post/post.md): to suggest a change to the text, edit that file in a pull request. Accepted changes are carried over into `post/build_post.py`, which builds the page.

## What was measured

I asked Claude Code and Codex natural requests that were written for one particular skill or MCP tool, such as “Audit the SEO of my site” for `seo-audit`, with no explicit invocation (no `/seo-audit`, no “use the seo-audit skill”). Then I counted how often the agent selected that component as more skills or tools were installed next to it.

| | Skills (E1): target alone → 20 → 220 → 1,020 skills | MCP tools (E2), 15 single-step targets: alone → 20 → ~220 → 791 tools |
|---|---|---|
| Claude Code + Haiku | 82% → 42% → 22% → 11% | 84% → 79% → 78% → 78% |
| Claude Code + Sonnet | 90% → 68% → 51% → 27% | 98% → 83% → 84% → 83% |
| Claude Code + Opus 5.5 | 94% → 75% → 65% → 33% | 93% → 87% → 86% → 82% |
| Claude Code + Fable 5.2 | 99% → 95% → 88% → 68% | 91% → 86% → 86% → 86% |
| Codex + GPT-6 Astra | 100% → 99% → 83% → 10% | not run |
| Codex + GPT-6 Sol | 100% → 100% → 82% → 12% | 96% → 78% → 86% → 81% |

The tool column counts the designated tool or one listed beforehand as equivalent. Counting only the exact designated tool: Haiku 84% → 79% → 68% → 57%; Sonnet 98% → 83% → 71% → 59%; Opus 93% → 87% → 72% → 62%; Fable 91% → 86% → 73% → 62%; GPT-6 Sol 96% → 78% → 80% → 70%.

**Skills + tools together** (E3, Haiku, Sonnet and Opus 5.5), from the single component to the smaller and the larger mix: skill requests 81% → 23% → 15% (Haiku), 91% → 75% → 65% (Sonnet) and 95% → 66% → 56% (Opus); single-step tool requests 84% → 78% → 76%, 98% → 80% → 79% and 93% → 78% → 76%.

- **How the runs were made.** Claude Code: 5,550 runs plus 480 raised-budget runs on 2 December 2026, all four models under one protocol: Claude Code 2.1.332 at its default medium effort, started with a plain-terminal environment, every run in a fresh folder outside any git repository with a memory folder of its own, one run per request, the four models side by side within each setup. `collect_claude.sh` is the script that ran it. Codex (CLI 0.160.0): GPT-6 Astra (E1) and GPT-6 Sol (E1 and E2), in November 2026. See `METHODOLOGY.md` §2.
- **Listing budget raised.** Both harnesses have a setting for the skill listing budget (Claude Code: `skillListingBudgetFraction` or `SLASH_COMMAND_TOOL_CHAR_BUDGET`; Codex: `skills.max_context_tokens`, at most 10,000). With it at its limit, the 1,020-skill setup was run again, 120 requests per model: Haiku 11% → 14%, Sonnet 27% → 38%, Opus 5.5 33% → 43%, Fable 68% → 75%, GPT-6 Sol 12% → 41%. Claude Code then lists all 1,034 descriptions (about 187,000 characters per request); Codex lists 618 names, 9 of the 20 targets (that capture is not among the rows of `listing/summary.csv`). See `METHODOLOGY.md` §9.
- **What the model saw.** The skill listing each harness sends to the model was captured with a local stand-in server, without calling any model ([`listing/`](listing/)): for Claude Code before, between and after its runs, listing the same entries and descriptions each time. At 20 skills both harnesses listed every description. At ~220 skills Claude Code kept 108 of 234 descriptions (all 20 targets). At 1,020 it kept 19 of 1,034 (6 of the targets), and Codex listed only 321 entries, alphabetically, with no descriptions: 3 of the 20 targets. Which descriptions Claude Code keeps depends on a usage record on the experimenter's machine: with a clean record 8 of the targets are described at ~220 skills and none at 1,020. See `METHODOLOGY.md` §10.
- 6,990 runs in the analysis: 5,550 Claude Code runs and 1,440 Codex runs, plus 600 raised-budget runs that the post reads directly.
- What is measured is **selection of the designated component within the observation window**, not the quality of the answer.
- Every rate and paired change has a 95% confidence interval (request-cluster bootstrap, 2,000 resamples, fixed seed; Wilson score interval where all runs succeeded) in `analysis/derived/`. See `METHODOLOGY.md` §8.
- The full design, statistics, limitations and every number are in [`METHODOLOGY.md`](METHODOLOGY.md). Read it before you reuse a number.

## Reproduce the published numbers (free, about a minute)

```bash
pip install pyyaml                   # the only dependency (Python 3.9+)
python3 analysis/analyze.py          # the published numbers: analysis/REPORT.md and analysis/derived/
git status --short analysis/         # expect no changes: you get the same tables
```

`analysis/derived/manifest.json` records the SHA-256 of every input. The result files (`*.jsonl`) are as the runners wrote them, except that each record's `raw` path points to the published log folder. Raw logs had local paths, account data and my name removed (`METHODOLOGY.md` §13); scripts had machine-specific paths turned into environment variables; and in `survey/scan.json` other people's home-folder names found by the survey scanner were replaced with `<user>`.

To rebuild the post and its figures:

```bash
cd post
python3 figs.py         # -> figs.json: the charts, computed from analysis/derived (the survey chart comes from fig_weight.svg)
python3 build_post.py   # -> skills-mcp-post.html (identical to the shipped one)
python3 export_png.py   # -> images/*.png, plus images/card.png (1200x630 at 2x, for link previews) and images/thumb_3x2.png
                        #    (needs Google Chrome; set CHROME_BIN if it is elsewhere)
python3 build_page.py   # -> ../docs/index.html, the standalone page served by GitHub Pages; it also runs build_md.py,
                        #    which writes post.md, the Markdown copy (needs beautifulsoup4)
```

## Re-run the experiments (costs money)

**Prerequisites**
- Claude Code (the results use 2.1.332) and/or Codex CLI (0.160.0), Python 3.9+ with PyYAML, and git.
- Versions matter. Both harnesses change how they list skills and tools between releases, so expect your numbers to differ from mine on newer versions. That difference is a finding in itself.

**1. Fetch the sources at the exact commits used.** Third-party repositories are not redistributed here.
```bash
sources/fetch_sources.sh          # 43 skill repositories -> third_party/repos/
sources/fetch_sources.sh --mcp    # optional: MCP tool sources -> third_party/mcp/ (not needed to run; the inventory is frozen)
```

**2. Build the test folders.** Both builds reproduce my folders byte for byte from the pinned commits. Skills are written in a seeded, shuffled order, because Claude Code's file search lists files by modification time and would otherwise show the targets first.
```bash
python3 skills/build.py          # E1 -> envs/  (alone, pack20, crowd200, crowd1000)
python3 mcp/build.py      # E2/E3 -> envs2/  (MCP-only setups, trending skills alone, two mixed setups)
```

**3. Run.** Always write to a **new** output file. The runners resume from the file you name, so never point them at the shipped results.

The whole Claude Code collection, as it was run (about 6,000 runs, 2 to 3 hours, see the costs below):
```bash
./collect_claude.sh results
```
Single pieces:
```bash
# E1, skills only. Arguments: setups, repeats per request, model, output file
CLEAN_ENV=1 ISOLATE=1 python3 skills/run.py alone,pack20,crowd200,crowd1000 1 sonnet results/sonnet_rerun.jsonl
python3 skills/run_codex.py alone,pack20,crowd200,crowd1000 1 medium results/gpt_rerun.jsonl
CODEX_MODEL=gpt-6-sol python3 skills/run_codex.py alone,pack20,crowd200,crowd1000 1 medium results/gpt_sol_rerun.jsonl

# E2 (MCP only), E3b (trending skills alone), E3 (mixed). Arguments: harness, model, job set, output file
CLEAN_ENV=1 ISOLATE=1 STOP_ON_HIT=1 MAX_TURNS=8 ALLOW_MCP=1 PAR=2 python3 mcp/run.py claude haiku mcp   results/haiku_mcp.jsonl
CLEAN_ENV=1 ISOLATE=1 STOP_ON_HIT=1 MAX_TURNS=8 ALLOW_MCP=1 PAR=2 ONLY_KIND=tool  python3 mcp/run.py claude sonnet mixed results/sonnet_mixed_tools.jsonl
CLEAN_ENV=1 ISOLATE=1 MAX_TURNS=3 ALLOW_MCP=1 PAR=2 ONLY_KIND=skill python3 mcp/run.py claude sonnet mixed results/sonnet_mixed_skills.jsonl
CODEX_MODEL=gpt-6-sol CODEX_APPROVE_MCP=1 CODEX_WEB_SEARCH=disabled python3 mcp/run.py codex gpt-6-sol mcp results/gpt_sol_mcp.jsonl
```
- **Always use `CLEAN_ENV=1 ISOLATE=1` for Claude Code.** Without them a run inherits whatever started it and the folder it sits in:
  - Started from the Claude desktop app or from inside another Claude Code session, Claude Code gets extra built-in skills and tools, among them a live `Artifact` tool signed in as you, which an agent can use to list your private artifacts into a raw log.
  - In a folder inside a git repository, Claude Code shares auto-memory across the whole repository, loads the repository's `CLAUDE.md`, and tells the model the branch, the modified files and the recent commits.
- Run `mkdir results` first.
- Useful environment variables:
  - `PAR`: parallel runs (default 6 for E1, 4 for E2/E3).
  - `ONLY_ENV`, `ONLY_I` and `ONLY_TARGET`: run a subset (`skills/run.py` takes `ONLY_TARGET`).
  - `STOP_ON_429=1`: stop at the first rate limit.
  - `STOP_ON_HIT=1` (Claude Code, `mcp/run.py`): end a run as soon as it calls an accepted tool. Such a run has no cost or token totals.
  - `MAX_TURNS` (Claude Code): the turn limit. `skills/run.py`: 3 when unset. `mcp/run.py`: 4 when unset; the results use 8 for tool requests and 3 for skill requests.
  - `CLEAN_ENV=1` (Claude Code): start Claude Code with only `HOME`, `PATH`, `USER` and `TERM` set and auto-update off, as from a plain terminal.
  - `EFFORT=<level>` (`skills/run.py`): pass `--effort`. Unset, Claude Code uses its default, `medium` for all four models.
  - `TIMEOUT` (`skills/run.py`): seconds per run, 240 when unset.
  - `ONLY_KIND=tool` or `skill`: run only those requests of a job set.
  - `CODEX_APPROVE_MCP=1`: pre-approve the stub servers in Codex. Without it, `approval_policy="never"` makes Codex refuse every MCP call.
  - `CODEX_WEB_SEARCH=disabled`: turn off Codex's built-in web search.
  - `RAW_DIR`: where raw event logs go (`mcp/raw` when unset).
  - `ALLOW_MCP=1` (Claude Code): pre-approve the stub MCP servers. Without it, headless Claude Code refuses every MCP call.
  - `ISOLATE=1` (Claude Code, `skills/run.py` and `mcp/run.py`): run each job in a fresh copy of its test folder, made under `ISO_BASE` (default `/private/tmp/closet_iso/…`, outside any git repository, because inside one Claude Code shares auto-memory across the whole repository), so auto-memory starts empty every time, and keep the raw output. A run whose memory folder is not its own is recorded as an error. It does not reset Claude Code's global skill-usage record (`skillUsage` in `~/.claude.json`), which decides which descriptions survive in large listings (`METHODOLOGY.md` §10).
  - `LOAD_MAX=<n>`: wait before starting a job while the 1-minute load average is above n. The larger setups start up to 71 stub servers per run; 8 parallel runs once made a 10-core laptop unresponsive.
  - `SKILL_REPOS`, `ENVS_DIR` and `ENVS2_DIR`: move the inputs and test folders.
  - `CODEX_MODEL`: the Codex model (`skills/run_codex.py`: the Codex default when unset; `mcp/run.py`: `gpt-6-astra` when unset).
  - `CODEX_EXTRA`: extra Codex config for `skills/run_codex.py` and `listing/capture.py`, separated by `;`, for example `skills.max_context_tokens=10000`.
  - `SLASH_COMMAND_TOOL_CHAR_BUDGET` (read by Claude Code itself): the skill listing budget in characters.
  - `CODEX_BIN`: the path to Codex.
- For Codex, build the test folders outside any git repository (`ENVS2_DIR`), or the model can answer git requests from the shell.
- For Codex, use a separate `CODEX_HOME` that is logged in with an API key, so your personal Codex settings and skills don't leak into the runs.
- `analysis/analyze.py` reads the shipped file names (the `INPUTS` list at its top). To analyse a rerun, point that list at your files.

**Captured listings (free, no model calls).** `listing/capture.py` records what each harness sends to the model in each skills setup, using a local stand-in server. See [`listing/README.md`](listing/README.md).

**What it costs** (list prices; details in `analysis/derived/cost_by_batch.csv`). Per run: the range of per-setup averages, leaving out tool runs stopped at the designated call, which report no cost.

| Configuration | Per run | This study |
|---|---|---|
| Claude Code, Haiku | about $0.002–0.008 | covered by a Claude subscription ($5.08 list price recorded for 1,530 runs; tool runs stopped at the designated call report no cost) |
| Claude Code, Sonnet | about $0.03–0.14 | same subscription ($75.85 list for 1,530 runs) |
| Claude Code, Opus 5.5 | about $0.07–0.28 | same subscription ($153.07 list for 1,530 runs) |
| Claude Code, Fable 5.2 | about $0.15–0.43 | same subscription ($136.91 list for 960 runs) |
| Claude Code, 1,020 skills with the full listing budget | $0.02 (Haiku) to $1.24 (Fable) | same subscription ($265.17 list for 480 runs, four models) |
| Codex + GPT-6 Astra, skills (E1) | $0.19–0.31 measured | $119.13 for 480 runs |
| Codex + GPT-6 Sol, skills (E1) | $0.05–0.08 measured | $30.81 for 480 runs |
| Codex + GPT-6 Sol, MCP (E2) | $0.05–0.10 measured | $35.79 for 480 runs |
| Codex + GPT, mixed setups | about $1.5–2.2 **estimated** | not run |

Most of a GPT run's cost is writing the prompt prefix (system prompt, skill listing, tool definitions) to the cache, because every run is a new session. Use `STOP_ON_429` and a spending limit on your API key.

**Safety.**
- Every skill keeps its real name and description, but its instructions are replaced with a one-line stub. Every MCP tool is served by `mcp/stub_server.py`, which returns its definition and a stub result. No code from the fetched repositories is ever run.
- Claude Code runs use `--disallowedTools Bash --strict-mcp-config --setting-sources project`, and Codex runs use `-s read-only`.
- Built-in web tools were not disabled. In headless mode, with nobody to approve, Claude Code refused web searches and most page fetches (it allows a few documentation sites). Codex's own web search worked.

## Repository layout

```
├── METHODOLOGY.md          design, measurement, statistics, all results, limitations
├── collect_claude.sh       the script that ran every Claude Code experiment
├── THIRD_PARTY.md          licenses of the third-party material
├── skills/                 Experiment 1: skills only
├── mcp/                    Experiments 2, 3 and 3b: MCP tools only, trending skills, skills and tools mixed
├── listing/                the skill listings each harness actually sent to the model
├── survey/                 Experiment 0: static survey of 42 skill repositories
├── sources/                the source repositories, their pinned commits, and the script that fetches them
├── analysis/               turns the result records into every published number
├── post/                   the blog post: builder, figures, PNG exports, Markdown copy
└── docs/                   the published page (GitHub Pages)
```

**`skills/`** (E1)

| File | What it is |
|---|---|
| `prompts.json` | The 20 target skills, 6 requests each |
| `build.py`, `run.py`, `run_codex.py` | Build the four skill setups; run them in Claude Code; run them in Codex |
| `haiku.jsonl`, `sonnet.jsonl`, `opus.jsonl`, `fable.jsonl` | Claude Code results, one record per run |
| `gpt.jsonl`, `gpt_sol.jsonl` | Codex results (`gpt.jsonl` is GPT-6 Astra) |
| `e1_fullbudget_*.jsonl` | 1,020 skills with the listing budget raised to its limit, 120 runs per model (read by `post/build_post.py`) |
| `raw/`, `raw_fullbudget/` | Raw event logs of the Claude Code runs, with local paths, account data and the experimenter's name removed |
| `checks/` | Check runs, 120 requests each: plain-terminal environment against the Claude desktop app's at 20 skills (Sonnet, Opus), high effort at 20 skills (Opus), 8 turns at 1,020 skills (Sonnet, Opus), and their baselines. Logs not published |

**`mcp/`** (E2, E3, E3b)

| File | What it is |
|---|---|
| `mcp_targets.json`, `trending_skill_prompts.json` | The 20 MCP tool targets and the 5 trending skills, 6 requests each |
| `tools_inventory.json` | The frozen inventory of 791 tool definitions from 71 servers; it also lists two servers that have no tools (see `THIRD_PARTY.md`) |
| `build.py`, `run.py`, `stub_server.py` | Build the MCP and mixed setups; run both harnesses; the stub MCP server |
| `haiku_tools.jsonl`, `sonnet_tools.jsonl`, `opus_tools.jsonl`, `fable_tools.jsonl` | Claude Code: every E2 run, and the tool requests of E3 (8 turns, stopped at the accepted call) |
| `haiku_skillmix.jsonl`, `sonnet_skillmix.jsonl`, `opus_skillmix.jsonl` | Claude Code: the skill requests of E3, and E3b (3 turns) |
| `gpt_sol_tools.jsonl` | Codex, GPT-6 Sol: E2 (logs not published) |
| `raw_tools/`, `raw_skillmix/` | Raw event logs of the Claude Code runs, scrubbed as in `skills/` |

**`analysis/`**

| File | What it is |
|---|---|
| `analyze.py` | The single entry point that produces the published numbers |
| `REPORT.md`, `derived/` | Its outputs: rates, paired differences, intervals, costs, audits, the check runs, input hashes |
| `alt_judge_prompt.md`, `alt_judge_rules.py`, `alt_judge_make_batch.py`, `alt_judge_input*.json`, `alt_judgments*.json` | Blind ratings of the alternatives agents chose instead: the rater's prompt and rules, the inputs of the three batches and the labels |

**`listing/`** has `capture.py`, `analyze_listing.py` and their outputs `summary.csv` and `targets.csv` (see its README). **`post/`** has the builder (`figs.py`, `build_post.py`, `build_page.py`, `build_md.py`, `export_png.py`), the template `post.tpl.html` and the outputs.

**`survey/`** has the read-only scanner (`scan.py`, `report.py`, `weight.py`, `stdlib.json`; it runs no repository code) and its outputs (`scan.json`, `weight.json`, `report.txt`, `weight.txt`). **`sources/`** has `repos.txt`, `source_commits.tsv` and `fetch_sources.sh`.

Run records use the setup names from the time the runs were made: `mixed_typical` and `mixed_heavy` are called “mixed, smaller” and “mixed, larger” in the methodology and the post.

## Check your own agent

A skill that runs this check on your own setup: [Fitting Room](https://github.com/galinaalperovich/fitting-room-skill) ([demo report](https://galinaalperovich.github.io/fitting-room-skill/demo-report/report/)). The manual version: go to a real project folder and send a few requests the way you would really ask.

```bash
# Claude Code: prints the skill or MCP tool it selected
claude -p "Audit the SEO of my site." --output-format stream-json --verbose --max-turns 3 \
  | jq -r 'select(.type=="assistant") | .message.content[]?
           | select(.type=="tool_use") | select(.name=="Skill" or (.name|startswith("mcp__")))
           | if .name=="Skill" then "skill: " + .input.skill else "tool: " + .name end'

# Codex: prints the SKILL.md paths named in its commands (a match does not prove
# the read succeeded, and Codex's own skills under skills/.system are not matched)
codex exec --json -s read-only "Audit the SEO of my site." \
  | grep -o 'skills/[a-z0-9-]*/SKILL.md' | sort -u
```

Then repeat with only that skill enabled. A handful of requests won't give you a reliable rate, but it shows whether the skill is ever picked. Three things to know:

- **In `-p` mode, Claude Code refuses MCP calls you have not allowed.** Add `--allowedTools mcp__<server>`.
- **Claude Code keeps a memory per folder, or per git repository if the folder is inside one.** A note saved in one test run is loaded in the next, so use a fresh folder outside any repository for every run.
- **Start it from a plain terminal.** Started from the Claude desktop app or another Claude Code session, it inherits extra built-in skills and tools.
- **Codex has both problems in its own flavour.** With `approval_policy="never"` it blocks MCP calls on servers you have not approved (`-c 'mcp_servers.<name>.default_tools_approval_mode="approve"'`), and it ships 5 skills of its own (`-c skills.bundled.enabled=false`).

## Known limitations (in short)

- **Selection, not quality.** A run without the skill can still produce a fine answer.
- **Minimal setup.** Folders that hold only the installed skills, stub instructions, 3 turns in Claude Code for skill requests and 8 for tool requests.
- **Few samples.** One run per request, one sample of extra skills, and six LLM-written requests per target.
- **Scoring.** In Claude Code only a `Skill` call counts: an agent that opens the skill's file with `Read` is a miss (19 runs in E1, 16 of them Haiku). Tool hits count accepted equivalents; the exact-tool rates are lower (see the table note above).
- **The usage record is the experimenter's.** In Claude Code at ~220 skills and above, which skills keep a description depends on a usage record that test runs had filled with the targets. With a clean record fewer targets keep theirs, so a new user would likely see lower numbers.
- **Settings matter.** In check runs at 20 skills, starting Claude Code from the Claude desktop app's environment instead of a plain terminal lowered selection by 12 points for Opus and 5 for Sonnet, and high effort raised Opus by 7.
- **Listings captured around the runs**, not inside them (before, between and after; the same entries and descriptions each time).
- **Two harnesses, two dates.** The Claude Code runs are from 2 December 2026, the Codex runs from November. No raw logs exist for the Codex skills runs.
- **Thinner Codex and Fable data.** Codex and Fable had no mixed setups, and GPT-6 Astra has no tool results.
- **Configurations, not models.** Differences between harnesses belong to the whole configuration.

The full list is in `METHODOLOGY.md` §14. Pull requests with reruns on newer harness versions, other models or other harnesses are very welcome.

## License

- Code (`*.py`, `*.sh`): MIT, see [`LICENSE`](LICENSE).
- Data, documentation, the post and its figures: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Third-party material keeps its own license, see [`THIRD_PARTY.md`](THIRD_PARTY.md).
