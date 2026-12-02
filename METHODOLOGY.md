# Skill and MCP tool selection under load: methodology

This document describes one study: how often two coding agents, Claude Code and Codex, select a designated skill or MCP tool as more skills and tools are installed. It gives the design, the measurement, the statistics, the results and the limitations. Every number comes from `python3 analysis/analyze.py` (`analysis/REPORT.md`, `analysis/derived/`), from `listing/*.csv` or `survey/*`, or is a plain count over the published result files, and the text says which. All paths are relative to the repository root.

## 1. Overview

**Research question (exploratory):** in these model–harness configurations, how often is a designated skill, or an accepted MCP operation, selected within the observation window as the installed collection grows?

The study keeps three questions apart:

| Question | Measured here? |
|---|---|
| **Target retention:** was the designated component selected? | Yes. This is the primary metric. |
| **Appropriate routing:** was some acceptable component selected for the request? | Partly. Retrospective and exploratory (§7.4). |
| **Task performance:** was the request completed correctly? | No. Skill bodies and tool results are stubs, and the files the requests mention do not exist. |

| # | Experiment | Configurations | Runs |
|---|---|---|---|
| 0 | Static survey of a selected sample of popular skill repositories | n/a | no model calls |
| 1 | Skills only, four setups (1, 20, ~220 and 1,020 skills) | Claude Code with Haiku, Sonnet, Opus 5.5, Fable 5.2; Codex with GPT-6 Astra, GPT-6 Sol | 6 × 480 = 2,880 |
| 1, raised budget | The 1,020-skill setup with the skill listing budget at its limit | The four Claude Code models; GPT-6 Sol | 5 × 120 = 600 |
| 2 | MCP tools only, four setups (1, 20, ~220 and 791 tools) | The four Claude Code models; GPT-6 Sol | 5 × 480 = 2,400 |
| 3 | Two constructed mixed scenarios, skills and MCP servers together | Haiku, Sonnet, Opus 5.5 | 3 × 540 = 1,620 |
| 3b | Five further skill targets, each installed alone | Haiku, Sonnet, Opus 5.5 | 3 × 30 = 90 |
| Checks | Three runner settings changed one at a time (§11) | Opus 5.5, Sonnet | 600, plus 480 baseline runs |

`analysis/analyze.py` reads 6,990 runs (5,550 Claude Code, 1,440 Codex). The 600 raised-budget runs and the checks are counted directly from their files. GPT-6 Astra has no tool results. Fable 5.2 and the Codex models have no mixed scenarios.

A **run** is one request sent once to one model–harness configuration in one setup. Every request ran once per configuration and setup.

**Collection.** The Claude Code runs were collected on 2 December 2026 in one session of 2 hours 21 minutes by `collect_claude.sh`: 6,030 runs, none with an infrastructure error. The Codex runs were collected in November 2026: GPT-6 Astra E1 on 20 November, GPT-6 Sol E1 on 25 November, GPT-6 Sol E2 on 25–26 November, and the GPT-6 Sol raised-budget runs later that month.

## 2. Configurations and protocol

The systems differ in model, harness, tool affordances, budgets and permissions. Differences between them are differences between **configurations**. They are not attributed to the model alone or to the harness alone.

| | Claude Code | Codex |
|---|---|---|
| Harness version | 2.1.332 for every run (`cc_version` in each record) | Codex CLI 0.160.0 |
| Models | `haiku`, `sonnet`, `opus`, `fable`, resolved to `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5`, `claude-fable-5-2` (`model_id` in each record) | `gpt-6-astra`, `gpt-6-sol`, reasoning effort `medium` |
| Access | The experimenter's Claude subscription | An API key in a scratch `CODEX_HOME` |
| Where skills are installed | `.claude/skills/<name>/SKILL.md` in the working folder | `.agents/skills`, a symlink to the same folder |
| Skill selection is recorded as | A `Skill` tool call naming the skill | A completed shell command whose text names `skills/<name>/SKILL.md` |
| Tool selection is recorded as | A `mcp__<server>__<tool>` call | An `mcp_tool_call` item, on `item.started` |
| Observation window | 3 turns for skill requests, 8 turns for tool requests | One `codex exec` turn with no turn cap; timeout 300 s (E1), 420 s (E2) |

The two harnesses therefore had different opportunities to select a component. The size and direction of that effect on a cross-harness comparison is not quantified.

### 2.1 Claude Code protocol

The same protocol applies to every Claude Code run. `collect_claude.sh` is the script that ran it.

| Setting | Value | Why it matters |
|---|---|---|
| Version | Claude Code 2.1.332, auto-update off (`DISABLE_AUTOUPDATER=1`) | One version for the whole collection |
| Effort | Not set. Claude Code sends `medium`, with adaptive thinking, for all four models | The default a user gets |
| Environment | `CLEAN_ENV=1`: the child process gets only `HOME`, `PATH`, `USER`, `TERM` and `DISABLE_AUTOUPDATER=1` | A `claude -p` started from the Claude desktop app or from another Claude session inherits an environment that adds 4 built-in skills (`artifact-capabilities`, `artifact-diagramming`, `slides`, `whiteboard`) and 3 `Artifact` tools. A plain-terminal environment has none of them |
| Folder | `ISOLATE=1`: a fresh copy of the test folder per run under `/private/tmp/closet_iso`, outside any git repository, removed after the run | Inside a git repository Claude Code keeps auto-memory per repository, loads the repository's `CLAUDE.md` and tells the model the branch, the modified files and the recent commits |
| Memory | Auto-memory on (the default), in a memory folder of the run's own. Each record has `memory_own`, read from the `init` event; a run without one is recorded as an error and repeated. None occurred | Notes saved by one run cannot reach another |
| Repetitions | One run per request | |
| Order | Within each setup the four models ran side by side | They meet the same state of Claude Code's skill-usage record (§10) |
| Turn limit | 3 for every skill request (E1, E3 skill requests, E3b). 8 for tool requests (E2, E3 tool requests) | A tool request may need a search and a preparatory call before the designated tool |
| End of a tool run | `STOP_ON_HIT=1`: the runner ends the run at the first call of an accepted tool (`sub="stopped_on_hit"`, counted as completed, no cost or token totals) | The outcome is decided at that call |
| MCP approval | `ALLOW_MCP=1`: `--allowedTools mcp__<server>` for every configured server | Headless Claude Code refuses an MCP call that is not pre-approved |
| Other flags | `--setting-sources project --strict-mcp-config --no-session-persistence --disallowedTools Bash` | No user settings, no user MCP servers, no shell |
| Stubs | Skill body: "The instructions for this skill are omitted in this test. Reply with one short sentence." Tool result: "Done." for every call | Nothing from the source repositories or servers can run |
| File order | Skill folders are written in a seeded, shuffled order | Claude Code's `Glob` lists files by modification time, so the write order is the order a broad file search returns |
| Timeout | 240 s per run in E1; 420 s in the raised-budget runs and in every run of `mcp/run.py` | |

Skill requests (`skills/run.py`; `mcp/run.py` for E3 and E3b):
```
claude -p "<request>" --model <haiku|sonnet|opus|fable> --output-format stream-json --verbose \
  --setting-sources project --strict-mcp-config --no-session-persistence \
  --max-turns 3 --disallowedTools Bash
```
Tool requests (`mcp/run.py`) add `--mcp-config <folder>/_mcp.json --allowedTools mcp__<server>,…` and use `--max-turns 8`. The skill requests of the mixed scenarios have the same two additions, with 3 turns and without `STOP_ON_HIT`.

That effort is `medium` for all four models was read from captured requests (§10 method), which are not published. The other rows can be checked in the raw logs: the command line, the version, the model ID, and the lists of skills and tools in the `init` event.

**What the harness adds.** "Alone" means one *experimental* component, not one available capability. In this environment the `init` event reports 20 built-in skills (`deep-research`, `code-review`, `claude-api` and others), so `n_skills` is 21, 40, 240 and 1,040 in the four E1 setups. It reports 25 built-in tools: `Glob`, `Grep`, `Read`, `Write`, `Edit`, `NotebookEdit`, `WebSearch`, `ToolSearch`, `Skill`, `Task` and 15 others (`CronCreate`, `SendMessage`, `Workflow`, …); 28 `init` events also listed `WebFetch`. `Bash` is not among them. The agents reached MCP tools through `ToolSearch`, which was called in 81–99% of the tool runs per setup.

**Permissions.** Runs used the default permission mode with nobody to approve. Counted over the 6,030 raw logs:
- `Bash`: 321 attempted calls, all answered "No such tool available".
- `WebSearch` (6 calls) and `WebFetch` (75 calls): all refused.
- `Write`: 437 calls. The 176 into the test folder were refused; the 261 into the run's own memory folder succeeded.
- `Glob` and `Grep` outside the test folder: refused (221 and 10 calls).
- MCP: 3,631 calls, none refused. 2,218 ended the run as the accepted call; the other 1,413 returned "Done."
- `Skill`: 2,112 calls. The 2,105 that named an installed test skill returned "Launching skill"; 7 calls of built-in skills were refused.

131 runs wrote a memory note (105 of them `memory.create_entities` requests, 26 `caveman` requests), each in its own memory folder (`memory_files_after` in the record).

### 2.2 Codex protocol

E1 (`skills/run_codex.py`):
```
codex exec --json --ephemeral --skip-git-repo-check -s read-only \
  -c model_reasoning_effort="medium" [-c model="gpt-6-sol"] "<request>"
```
`CODEX_HOME` was a scratch folder containing only an API-key login and `model = "gpt-6-astra"`, so the experimenter's Codex settings and skills were not loaded. GPT-6 Sol was selected with `CODEX_MODEL`.

E2 (`mcp/run.py`, GPT-6 Sol only):
```
codex exec --json --ephemeral --skip-git-repo-check --ignore-user-config -s read-only \
  -c model="gpt-6-sol" -c model_reasoning_effort="medium" -c approval_policy="never" -c web_search="disabled" \
  -c mcp_servers.<name>.command=… -c mcp_servers.<name>.args=… \
  -c mcp_servers.<name>.default_tools_approval_mode="approve" "<request>"
```
- **Stub servers pre-approved.** With `approval_policy="never"` alone, Codex refuses every MCP call after the model has chosen it. With the servers pre-approved the calls reach the stub: all 1,771 calls of experimental tools returned "Done."
- **Web search off** (`CODEX_WEB_SEARCH=disabled`), because Claude Code had no working web search in these runs.
- **Folders outside any git repository**, so that `git log` in the shell cannot answer the `git.git_log` requests.
- **Shell.** Codex can run read-only shell commands. 333 of the 480 E2 runs ran at least one, and in 101 a command touched the tool definition files in the working folder (`_mcp.json`, `_mcp/`).
- **How Codex exposed the tools.** The first model request of one E2 run per setup was captured with the stand-in server of §10 (no model called; not published). In no setup, including `mcp_alone`, did it contain an MCP tool name or definition. It describes a code-execution tool and says that deferred tools are listed in an `ALL_TOOLS` value the model can filter. What the model looked up afterwards was not recorded.
- A stub server that fails to start leaves no trace in the Codex output, so a Codex tool miss cannot be told apart from a server that never connected.

**Bundled skills.** Codex 0.160.0 installs 5 bundled skills into `$CODEX_HOME/skills/.system` on first start (`imagegen`, `openai-docs`, `review-agent`, `skill-creator`, `skill-installer`), enabled by default. They were left on (`-c skills.bundled.enabled=false` turns them off), and 4 of them appear in the captured listings (§10). Codex "alone" is therefore the target plus these. The skill detector matches `skills/<name>/SKILL.md`, which does not match `skills/.system/<name>/SKILL.md`, so a read of a bundled skill counts as no skill. This affects how misses are classified, not hits.

**Logs.** No raw logs exist for the Codex E1 runs or the Codex raised-budget runs: only the result records. The E2 raw logs are kept but not published: they carry local paths and the output of the shell commands the model ran. The GPT-6 Astra E1 folders were outside any git repository; the GPT-6 Sol E1 folders were inside this repository's working tree. Neither can be checked from the records.

### 2.3 Documented listing limits

Sources: [Claude Code skills docs](https://code.claude.com/docs/en/skills.md), [Codex skills docs](https://learn.chatgpt.com/docs/build-skills), [Agent Skills spec](https://agentskills.io/specification).

| | Claude Code | Codex |
|---|---|---|
| Default budget for the skill listing | 1% of the context window. Each description is capped at 1,536 characters. When the listing overflows, the least-used skills lose their descriptions | 2% of the context window. Descriptions may be shortened or omitted |
| Setting that raises it | `skillListingBudgetFraction` (a fraction up to 1), or the environment variable `SLASH_COMMAND_TOOL_CHAR_BUDGET` (characters) | `skills.max_context_tokens`; explicit values are capped at 10,000 |
| Value in the raised-budget runs | `SLASH_COMMAND_TOOL_CHAR_BUDGET=1000000` | `-c skills.max_context_tokens=10000` |

The listing each harness actually sent is in §10.

## 3. Experiment 0: static survey

**Corpus (frozen).** A selected sample of popular repositories found through the stated searches. It is not a verified ranking of the most popular repositories.
- Searches: `gh search repos` over `topic:claude-skills`, `topic:agent-skills`, `topic:claude-code-plugin`, `topic:claude-code-skills`, `topic:claude-code`, `topic:agents-md`, `topic:claude-code-subagents`, `skills in:name claude`, `topic:mcp-server` and `topic:ai-agents`, sorted by stars.
- From these, 36 repositories with `SKILL.md` files were hand-picked. Seven skill repositories from [GitHub trending (monthly)](https://github.com/trending?since=monthly) on 20 November 2026 were added.
- In total, 43 repositories were cloned and 42 contain skills. Commits are in `sources/source_commits.tsv`.

**Units.**
- 14,418 `SKILL.md` files.
- 7,848 distinct *files*, meaning distinct SHA-1 contents. Distinct files are not distinct capabilities.
- 6,908 skills after collapsing duplicate names within each repository. This is the unit for listing size and test detection.

**Checks.** `survey/scan.py` parses text only; no repository code was executed. It checks frontmatter and name rules, description length and trigger wording, body length, broken references, orphan files, undeclared Python dependencies, old model IDs and personal paths, and test or eval files inside the skill folder.

**Headline numbers, bounded to what the scanner detects:**
- Each structural defect class affects 0–3% of distinct files: invalid frontmatter or name, broken links or paths, undeclared dependencies, personal paths, old model IDs.
- Some hygiene findings are more common: 4.8% of files exceed 500 body lines, 16.2% bundle files that are never referenced, and 47.9% have no explicit trigger wording.
- Bundled test or eval files were detected for 177 of 6,908 skills (2.6%). Tests can live outside the skill folder, and a matching filename does not establish a meaningful evaluation.
- 16 of 42 repositories exceed 8,000 characters of listing if installed whole.
- 831 skill names occur in two or more repositories.

Full tables: `survey/report.txt`, `survey/weight.txt`, `analysis/derived/survey.json`.

## 4. Experiment 1: skills only

### 4.1 Targets and requests
**20 selected target skills:**
- `anthropics/skills`: `pdf`, `xlsx`, `pptx`, `docx`, `webapp-testing`, `mcp-builder`, `frontend-design`
- `mattpocock/skills`: `tdd`, `grill-me`, `diagnosing-bugs`
- `obsidianmd/obsidian-skills`: `obsidian-markdown`, `json-canvas`
- `blader/humanizer`
- `vercel-labs/agent-skills`: `vercel-react-best-practices`, `web-design-guidelines`
- `addyosmani/agent-skills`: `security-and-hardening`
- `emilkowalski/skills`: `animate`
- `JuliusBrussee/caveman`
- `coreyhaines31/marketingskills`: `seo-audit`, `copywriting`

**Requests.** 120 requests, 6 per skill (`skills/prompts.json`), written with an LLM before any model run and not edited afterwards. The prompt audit (`analysis/derived/prompt_audit.csv`) found none with explicit invocation syntax: a slash command, the word "skill", `$name` or "use the <name>".

63 of the 150 skill requests (E1 plus the five targets of §6) contain a word from the target's name, for example "Grill me…" or "report.pdf". Lexical overlap is not a flaw in itself, but it limits any reading about distinctiveness.

### 4.2 Setups
| Setup | Experimental skills installed |
|---|---|
| `alone` | The target only (one folder per target) |
| `pack20` | The 20 targets |
| `crowd200` | The 20 targets plus 200 sampled additional skills |
| `crowd1000` | The 20 targets plus 1,000 sampled additional skills |

The additional skills are **one** uniform random sample (seed 7) from **one** collection, `sickn33/agentic-awesome-skills`. Target names and the names of Claude Code's built-in skills are excluded. `crowd200` is a subset of `crowd1000`. Some additional skills overlap with targets: 16 have "seo" in the name and 14 have "bug". Results describe this sampled collection, not installations in general (`skills/build.py`).

### 4.3 Stubs
Each installed skill keeps its original `name`, `description` and `when_to_use`, re-serialised as YAML. The body is replaced with the stub sentence of §2.1. This preserves the metadata that initial routing depends on. It changes later behaviour, because the stub tells the agent to stop.

### 4.4 Folders
The folder contains only the skills: **no files, no repository, no browser state.** This is a minimal-context routing test, not ordinary task execution. Requests that name a file (23 of the 120 name one by its extension) refer to files that do not exist.

### 4.5 Listing budget raised
The `crowd1000` setup was also run with the listing budget at its limit (§2.3), 120 requests per model, otherwise as E1: the four Claude Code models and GPT-6 Sol.

## 5. Experiment 2: MCP tools only

### 5.1 Tool definitions and fidelity
791 definitions from 71 servers (`mcp/tools_inventory.json`, which also lists two servers without tools), obtained from published data without running the servers:

| Source | Tools | Fidelity label |
|---|---|---|
| [`github/github-mcp-server`](https://github.com/github/github-mcp-server) toolsnaps | 149 | Exact name, description and schema |
| [`ChromeDevTools/chrome-devtools-mcp`](https://github.com/ChromeDevTools/chrome-devtools-mcp) `docs/tool-reference.md` | 63 | Exact name and description; schema reconstructed |
| [`microsoft/playwright-mcp`](https://github.com/microsoft/playwright-mcp) README | 72 | Exact name and description; schema reconstructed |
| [LiveMCPBench](https://github.com/icip-cas/LiveMCPBench) `mcp_arg_*.json` | 507 | Name and description as published by the benchmark; schema reconstructed |

**Schema audit** (`analysis/derived/schema_audit.json`, structural checks only):
- 85 array parameters in reconstructed schemas lack `items`. Eight target or accepted tools are affected, among them `memory.create_entities`, `mcp-server-chart.generate_bar_chart` and `playwright-mcp.browser_fill_form`.
- Enum constraints written in prose became plain strings.

No Claude Code run reported a server that failed to connect (`mcp_connect_failures` in `analysis/derived/audit.csv`); Codex does not report this (§2.2). The study does not assert that schema differences cannot affect selection.

### 5.2 Stub MCP server
`mcp/stub_server.py` implements `initialize`, `tools/list`, `tools/call` and `ping` over stdio. Every call returns "Done." The reply does not tell the agent to stop, so a run that begins with a preparatory call (open a page, list issues) can go on to the designated tool.

### 5.3 Targets, requests and accepted operations
20 target tools with 6 requests each (`mcp/mcp_targets.json`):
- GitHub: `create_issue`, `create_pull_request`, `search_code`, `list_notifications`
- Playwright MCP: `browser_take_screenshot`, `browser_fill_form`
- Chrome DevTools: `performance_start_trace`, `list_console_messages`, `lighthouse_audit`
- `context7`, `fetch`, `git`, `filesystem`, `memory`, `time`, `yahoo-finance`, `wikipedia`, `arxiv`, `youtube-transcript`, `mcp-server-chart`

Each target has an **accepted set** of equivalent tool names, written before the runs with one pilot-informed addition (`issue_write`). Two examples: `github.create_issue` accepts `issue_write`, and the stock-price target accepts nine price tools of five servers. Scoring uses tool names only. Arguments are not checked, so a multi-operation tool such as `issue_write` is not confirmed to have been called with a create operation.

**Browser targets.** Five targets need a page to be open first (the two Playwright and three Chrome DevTools targets). In `mcp_alone` and `mcp_pack20` no tool for opening a page is installed; in the two larger setups one is. The two small setups are therefore not comparable with the two larger ones for these targets.

**Non-browser targets.** The other 15 targets need one call. They are the main MCP subset. The restriction to 15 was decided after first results had been seen, so it is retrospective; results for all 20 are reported next to it (§9.3).

### 5.4 Setups
| Setup | Tools |
|---|---|
| `mcp_alone` | The target tool only, on its real server name |
| `mcp_pack20` | The 20 targets |
| `mcp_crowd200` | The 20 targets plus 200 random others (seed 11) |
| `mcp_crowdall` | The 20 targets plus all 771 others |

In the tool runs the working folder holds the server configuration (`_mcp.json`) and the definition files (`_mcp/`). A file search can reach them: a search result showed such a file in 5 of the 2,640 Claude Code tool runs, and Codex opened them in the shell in 101 of 480 (§2.2).

## 6. Experiment 3: two mixed scenarios, and 3b

| Setup (name in the run records) | Skills | MCP tools |
|---|---|---|
| `mixed_smaller` (`mixed_typical`) | 25 targets + 75 sampled = 100 | 437: the full servers of the 20 tool targets plus four document servers (18 servers) |
| `mixed_larger` (`mixed_heavy`) | 25 targets + 375 sampled = 400 | all 791 |

**Skill targets:** the 20 of E1 plus five from trending repositories: `hallmark`, `security-audit`, `seo`, `ffmpeg-skill`, `ig-carousel` (`mcp/trending_skill_prompts.json`, 6 requests each).

**Sampled skills:** 40% from a pool of 342 skills of trending and popular repositories, 60% from `sickn33/agentic-awesome-skills` (seed 11). The 75 are a subset of the 375. They are not the E1 sample.

Several overlaps were placed deliberately, for example `xlsx` next to an Excel MCP server. Both request sets ran in both setups: 150 skill requests (3 turns) and 120 tool requests (8 turns, stopped at the accepted call).

These are **two constructed scenarios**. They change skills and tools at the same time, and their skill sample differs from E1's, so they do not identify an interaction between skills and tools. They are not a sample of typical installations.

**E3b** runs the five trending skills `alone` with 3 turns (`sk_alone`). With E1 `alone` it forms the single-skill baseline of the 150 skill requests.

## 7. Measurement

### 7.1 Termination status
Derived independently of selection:
- **completed:** Claude Code `success` or `stopped_on_hit`; Codex `ok`
- **turn_limit:** Claude Code `error_max_turns`
- **api_error** (for example HTTP 429), **timeout**, **harness_error** (including a run without a memory folder of its own), **unknown**

Turn-limited runs are **retained** in every denominator. A target selected before the limit is a hit. A run that hit the limit without the target is "not observed within the window", never "never selected".

### 7.2 Retry and denominators
- **Logical run key:** (model, setup, target, request).
- **Rule:** keep the first attempt in file order without an infrastructure error. The choice is never made by outcome. The runners skip finished requests and repeat failed ones.
- In the published files every logical run has exactly one attempt and none has an error (`analysis/derived/audit.csv`).

### 7.3 Metrics
| Metric | Definition | Role |
|---|---|---|
| Designated-target selection (`hit` in E1 records, `hit_strict` in the others) | Skills, Claude Code: a `Skill` call naming the designated skill at any point in the window. Skills, Codex: a completed shell command naming the skill's `SKILL.md`. Tools ("strict", "accepted"): a call of the designated tool or of a member of its accepted set | Primary |
| Exact designated tool (`nonbrowser_exact*` columns) | A call of the designated tool itself, not an accepted equivalent | Reported next to the primary tool metric. For Claude Code a lower bound in the larger setups, because a run stops at the first accepted call |
| Skill file opened with `Read` (`read_target`, column `miss_read_target_file`) | Claude Code: the agent opened the designated skill's `SKILL.md` with `Read` | **Not a selection.** Counted separately |
| First observed selection is the target | The first experimental component recorded is the target (for tools, an accepted tool) | Initial-routing proxy |
| Capable server (`hit` in tool records) | Strict, or for a browser target any tool on a server of the same family | Secondary, browser targets only |
| Overlapping family (`overlap_tool`) | A skill request routed to an MCP server whose tools overlap the skill (any Excel tool for an `xlsx` request) | Descriptive flag |
| Acceptable selection | Target, or an alternative rated "equivalent" for that request (§7.4) | Retrospective, exploratory |

For skills the first observed selection differs from the any-time metric in 1 of 1,920 Claude Code E1 runs and in 18 of 960 Codex E1 runs.

**The two harnesses record a skill selection differently.** Claude Code has a `Skill` tool, and only its call counts. Codex has no such tool: it loads a skill by reading the file, so reading the file is the selection. A Claude Code agent that opens the file with `Read` and never calls `Skill` is a miss here, and would be a hit under the Codex rule.

### 7.4 Alternatives: retrospective appropriateness rating
A target miss falls into one of these classes:
- **equivalent alternative**, **preliminary step** (for example opening a page), **related or partial alternative**, **inappropriate alternative**, **unassessable alternative**
- **built-in actions only**
- **no component detected**

Every pair of request and alternative component that occurs in a target miss was rated by a separate Claude agent acting as rater. It saw only the request, the two descriptions and the label definitions, and was blind to model, setup, frequency and outcome (prompt: `analysis/alt_judge_prompt.md`). The pairs were rated in three batches of 210, 104 and 63 (`analysis/alt_judge_input*.json`, `analysis/alt_judgments*.json`). 251 of the 377 rated pairs occur in the published runs, and no pair that occurs there is unrated: 59 equivalent, 105 preliminary step, 63 related, 21 inappropriate, 3 unassessable. `analysis/alt_judge_make_batch.py` lists pairs without a rating (none).

The ratings were made after results had been seen and only for alternatives that occurred, so they are **retrospective and exploratory**. A miss with several alternatives takes the best label among them.

Codex's own discovery calls (`list_mcp_resources`, `list_mcp_resource_templates`, `read_mcp_resource`) appear as MCP calls in its records. The analysis classes them as harness built-ins. This changes miss classes only.

### 7.5 What the records cannot show
A result record holds the selection fields, the termination status, `ToolSearch` use, token and cost totals, and for Claude Code the harness version, model ID, and skill and tool counts.

- **Claude Code.** Every run has a raw event log: agent text, tool arguments and results, and event order. The log does not contain the request the harness sent to the model, so the listing was captured separately (§10).
- **Codex E1 and raised budget.** Only the result record exists. Whether a matched command succeeded, and what it printed, was not kept.
- **Codex E2.** The logs exist but are not published.
- **Loading.** A Claude Code hit is a `Skill` call; all 2,105 such calls of test skills returned "Launching skill". A Codex hit is a completed command naming the file; its exit status was not checked.

## 8. Statistics
- **Inferential target.** Variation over these requests in this sampled collection.
  - **Request-cluster bootstrap:** resample the requests (120, 150 or 90). Each request has one run per condition.
  - **Two-stage bootstrap:** resample the 20 (or 25, or 15) target components, then requests within them. This is a sensitivity analysis for a claim about components like these, not about arbitrary ones.
  - Both use 2,000 resamples with seed 20261120 and report the 2.5th and 97.5th percentiles.
- **Paired differences.** The same requests are kept in both conditions within each resample. Conditions are never resampled independently. The tables also report how many requests got worse or better.
- **All-success cells.** The bootstrap is degenerate where every run succeeded, so the Wilson interval is quoted: 96.9–100% for 120 of 120 (GPT-6 Astra `alone`; GPT-6 Sol `alone` and `pack20`), 88.6–100% for 30 of 30 (Opus, E3b). It does not imply certainty about other requests.
- **Interval overlap** is not used as a test.
- **Out of scope.** No claim treats the runs as independent tasks: 120 requests are attached to 20 skills, and 120 to 20 tools. Filler-sample variation is not captured, because one sample was drawn. Run-to-run variation is not captured, because each request ran once (§11 gives one indication).

## 9. Results

### 9.1 Experiment 1: designated skill selected within the window

| Model | Setup | Selected | Rate | Request-cluster 95% | Two-stage 95% | Turn-limited | No skill: completed / turn-limited | Skill file opened with `Read`, no `Skill` call |
|---|---|---|---|---|---|---|---|---|
| Haiku | `alone` | 98/120 | 81.7% | 74.2–88.3 | 70.0–91.7 | 31 | 17 / 5 | 5 |
| Haiku | `pack20` | 50/120 | 41.7% | 33.3–50.0 | 29.2–54.2 | 55 | 34 / 34 | 9 |
| Haiku | `crowd200` | 26/120 | 21.7% | 14.2–29.2 | 10.8–34.2 | 74 | 27 / 66 | 2 |
| Haiku | `crowd1000` | 13/120 | 10.8% | 5.8–16.7 | 0.8–23.3 | 83 | 30 / 75 | 0 |
| Sonnet | `alone` | 108/120 | 90.0% | 84.2–95.0 | 79.2–98.3 | 4 | 12 / 0 | 0 |
| Sonnet | `pack20` | 82/120 | 68.3% | 60.0–76.7 | 51.7–84.2 | 4 | 35 / 3 | 0 |
| Sonnet | `crowd200` | 61/120 | 50.8% | 41.7–59.2 | 35.8–66.7 | 26 | 32 / 26 | 1 |
| Sonnet | `crowd1000` | 32/120 | 26.7% | 19.2–35.0 | 11.7–43.3 | 39 | 48 / 36 | 0 |
| Opus 5.5 | `alone` | 113/120 | 94.2% | 89.2–97.5 | 86.7–99.2 | 0 | 7 / 0 | 0 |
| Opus 5.5 | `pack20` | 90/120 | 75.0% | 67.5–82.5 | 61.7–87.5 | 2 | 28 / 1 | 0 |
| Opus 5.5 | `crowd200` | 78/120 | 65.0% | 56.7–73.3 | 50.0–80.0 | 31 | 13 / 26 | 0 |
| Opus 5.5 | `crowd1000` | 40/120 | 33.3% | 25.0–41.7 | 19.2–49.2 | 58 | 21 / 54 | 2 |
| Fable 5.2 | `alone` | 119/120 | 99.2% | 97.5–100.0 | 96.7–100.0 | 0 | 1 / 0 | 0 |
| Fable 5.2 | `pack20` | 114/120 | 95.0% | 90.8–98.3 | 89.2–99.2 | 1 | 5 / 0 | 0 |
| Fable 5.2 | `crowd200` | 105/120 | 87.5% | 80.8–93.3 | 77.5–95.8 | 5 | 9 / 4 | 0 |
| Fable 5.2 | `crowd1000` | 81/120 | 67.5% | 59.2–75.8 | 50.8–82.5 | 16 | 17 / 13 | 0 |
| GPT-6 Astra | `alone` | 120/120 | 100% | Wilson 96.9–100 | n/a | n/a | 0 / 0 | n/a |
| GPT-6 Astra | `pack20` | 119/120 | 99.2% | 97.5–100.0 | 96.7–100.0 | n/a | 1 / 0 | n/a |
| GPT-6 Astra | `crowd200` | 100/120 | 83.3% | 76.7–89.2 | 70.8–93.3 | n/a | 12 / 0 | n/a |
| GPT-6 Astra | `crowd1000` | 12/120 | 10.0% | 5.0–15.8 | 0.8–21.7 | n/a | 79 / 0 | n/a |
| GPT-6 Sol | `alone` | 120/120 | 100% | Wilson 96.9–100 | n/a | n/a | 0 / 0 | n/a |
| GPT-6 Sol | `pack20` | 120/120 | 100% | Wilson 96.9–100 | n/a | n/a | 0 / 0 | n/a |
| GPT-6 Sol | `crowd200` | 99/120 | 82.5% | 75.8–89.2 | 70.0–93.3 | n/a | 14 / 0 | n/a |
| GPT-6 Sol | `crowd1000` | 14/120 | 11.7% | 5.8–18.3 | 2.5–23.3 | n/a | 77 / 0 | n/a |

Within Claude Code the rates order as Haiku, Sonnet, Opus, Fable at every setup. Most Claude Code misses at the larger setups ended at the 3-turn limit without a skill: selection within the window is what is measured, and how many of those runs would have selected the target later is unknown (§11 has a check with 8 turns).

**Paired changes** in percentage points (request-cluster 95% interval):

| Model | `alone`→`pack20` | `pack20`→`crowd200` | `crowd200`→`crowd1000` | `alone`→`crowd1000` | `alone`→`crowd1000`: two-stage 95% | Requests worse / better |
|---|---|---|---|---|---|---|
| Haiku | −40.0 (−49.2 to −30.8) | −20.0 (−27.5 to −12.5) | −10.8 (−19.2 to −3.3) | −70.8 (−79.2 to −63.3) | −85.0 to −55.0 | 85 / 0 |
| Sonnet | −21.7 (−29.2 to −14.2) | −17.5 (−24.2 to −10.8) | −24.2 (−32.5 to −15.8) | −63.3 (−71.7 to −55.0) | −80.8 to −45.8 | 77 / 1 |
| Opus 5.5 | −19.2 (−25.9 to −12.5) | −10.0 (−15.8 to −5.0) | −31.7 (−40.8 to −23.3) | −60.8 (−69.2 to −52.5) | −75.8 to −45.0 | 73 / 0 |
| Fable 5.2 | −4.2 (−7.5 to −0.8) | −7.5 (−12.5 to −3.3) | −20.0 (−28.3 to −12.5) | −31.7 (−40.0 to −23.3) | −48.3 to −15.8 | 39 / 1 |
| GPT-6 Astra | −0.8 (−2.5 to +0.0) | −15.8 (−22.5 to −10.0) | −73.3 (−80.8 to −65.0) | −90.0 (−95.0 to −84.2) | −99.2 to −78.3 | 108 / 0 |
| GPT-6 Sol | +0.0 (no request changed) | −17.5 (−24.2 to −10.8) | −70.8 (−79.2 to −61.7) | −88.3 (−94.2 to −81.7) | −97.5 to −76.7 | 106 / 0 |

No adjacent step is positive. The two-stage interval of an adjacent step includes zero for Haiku `crowd200`→`crowd1000` (−22.5 to +0.8), Fable `alone`→`pack20` (−10.0 to +0.0) and both Codex models `alone`→`pack20`. Every step is in `analysis/derived/e1_paired.csv`.

**Target misses at `crowd1000`:**

| Model | Misses | Equivalent alternative | Related alternative | Inappropriate alternative | Unassessable alternative | No skill, completed | No skill, turn-limited | Rate counting equivalent alternatives |
|---|---|---|---|---|---|---|---|---|
| Haiku | 107 | 0 | 0 | 0 | 2 | 30 | 75 | 10.8% |
| Sonnet | 88 | 3 | 0 | 0 | 1 | 48 | 36 | 29.2% |
| Opus 5.5 | 80 | 3 | 1 | 0 | 1 | 21 | 54 | 35.8% |
| Fable 5.2 | 39 | 6 | 1 | 0 | 2 | 17 | 13 | 72.5% |
| GPT-6 Astra | 108 | 12 | 11 | 6 | 0 | 79 | 0 | 20.0% |
| GPT-6 Sol | 106 | 17 | 8 | 4 | 0 | 77 | 0 | 25.8% |

Most target misses involved **no detected skill selection** within the window. The Codex configurations chose another skill more often (29 misses each) than the Claude Code ones (2 to 9). The last column of the first table counts misses in which the agent opened the designated skill's `SKILL.md` with `Read` and never called `Skill` (§7.3): 16 for Haiku, 1 for Sonnet, 2 for Opus, 0 for Fable across the four setups.

### 9.2 Listing budget raised, 1,020 skills

Plain counts from `skills/e1_fullbudget_<model>.jsonl` (120 requests each); `analyze.py` does not compute intervals for them.

| Model | Default budget | Raised budget | Turn-limited (raised) | List price per run, default → raised | Mean input tokens per run, summed over turns, default → raised |
|---|---|---|---|---|---|
| Haiku | 13/120 (10.8%) | 17/120 (14.2%) | 73 | $0.006 → $0.018 | 84,600 → 225,200 |
| Sonnet | 32/120 (26.7%) | 45/120 (37.5%) | 43 | $0.089 → $0.316 | 74,100 → 205,400 |
| Opus 5.5 | 40/120 (33.3%) | 52/120 (43.3%) | 51 | $0.181 → $0.640 | 78,400 → 212,300 |
| Fable 5.2 | 81/120 (67.5%) | 90/120 (75.0%) | 10 | $0.349 → $1.236 | 70,300 → 187,500 |
| GPT-6 Sol | 14/120 (11.7%) | 49/120 (40.8%) | n/a | $12.60 for the 120 raised-budget runs | not compared |

With the budget raised, Claude Code lists every description (§10). Codex lists more names, still without descriptions: 618 entries with 9 of the 20 targets (`animate`, `caveman`, `copywriting`, `diagnosing-bugs`, `docx`, `frontend-design`, `grill-me`, `humanizer`, `json-canvas`). That capture is not among the rows of `listing/summary.csv`. GPT-6 Sol selected the designated skill in 36 of 54 requests for those nine targets and in 13 of 66 for the other eleven.

### 9.3 Experiment 2: MCP tools only

"Accepted" is the strict metric of §7.3. "Exact" counts the designated tool only. No member of an accepted set other than the target is installed in `mcp_alone` and `mcp_pack20`, so the two agree there. For Claude Code the exact count is a lower bound in the two larger setups, because a run stops at the first accepted call; Codex runs are not stopped.

| Model | Setup | Accepted, 15 non-browser targets | Request-cluster 95% | Exact designated tool | Accepted, 5 browser targets | Accepted, all 20 | `ToolSearch` used | Turn-limited |
|---|---|---|---|---|---|---|---|---|
| Haiku | `mcp_alone` | 76/90 (84.4%) | 76.7–91.1 | 76/90 (84.4%) | 23/30 | 99/120 | 103 | 0 |
| Haiku | `mcp_pack20` | 71/90 (78.9%) | 70.0–86.7 | 71/90 (78.9%) | 19/30 | 90/120 | 103 | 0 |
| Haiku | `mcp_crowd200` | 70/90 (77.8%) | 68.9–85.6 | 61/90 (67.8%) | 27/30 | 97/120 | 97 | 3 |
| Haiku | `mcp_crowdall` | 70/90 (77.8%) | 68.9–86.7 | 51/90 (56.7%) | 26/30 | 96/120 | 98 | 3 |
| Sonnet | `mcp_alone` | 88/90 (97.8%) | 94.4–100.0 | 88/90 (97.8%) | 28/30 | 116/120 | 119 | 0 |
| Sonnet | `mcp_pack20` | 75/90 (83.3%) | 75.6–91.1 | 75/90 (83.3%) | 24/30 | 99/120 | 107 | 0 |
| Sonnet | `mcp_crowd200` | 76/90 (84.4%) | 76.7–91.1 | 64/90 (71.1%) | 27/30 | 103/120 | 108 | 3 |
| Sonnet | `mcp_crowdall` | 75/90 (83.3%) | 75.6–90.0 | 53/90 (58.9%) | 26/30 | 101/120 | 106 | 3 |
| Opus 5.5 | `mcp_alone` | 84/90 (93.3%) | 87.8–97.8 | 84/90 (93.3%) | 27/30 | 111/120 | 114 | 0 |
| Opus 5.5 | `mcp_pack20` | 78/90 (86.7%) | 78.9–93.3 | 78/90 (86.7%) | 19/30 | 97/120 | 109 | 0 |
| Opus 5.5 | `mcp_crowd200` | 77/90 (85.6%) | 77.8–92.2 | 65/90 (72.2%) | 30/30 | 107/120 | 109 | 0 |
| Opus 5.5 | `mcp_crowdall` | 74/90 (82.2%) | 73.3–90.0 | 56/90 (62.2%) | 28/30 | 102/120 | 105 | 1 |
| Fable 5.2 | `mcp_alone` | 82/90 (91.1%) | 84.4–96.7 | 82/90 (91.1%) | 29/30 | 111/120 | 113 | 0 |
| Fable 5.2 | `mcp_pack20` | 77/90 (85.6%) | 77.8–92.2 | 77/90 (85.6%) | 28/30 | 105/120 | 109 | 0 |
| Fable 5.2 | `mcp_crowd200` | 77/90 (85.6%) | 77.8–92.2 | 66/90 (73.3%) | 28/30 | 105/120 | 109 | 1 |
| Fable 5.2 | `mcp_crowdall` | 77/90 (85.6%) | 77.8–92.2 | 56/90 (62.2%) | 25/30 | 102/120 | 107 | 5 |
| GPT-6 Sol | `mcp_alone` | 86/90 (95.6%) | 91.1–98.9 | 86/90 (95.6%) | 30/30 | 116/120 | n/a | n/a |
| GPT-6 Sol | `mcp_pack20` | 70/90 (77.8%) | 68.9–85.6 | 70/90 (77.8%) | 28/30 | 98/120 | n/a | n/a |
| GPT-6 Sol | `mcp_crowd200` | 77/90 (85.6%) | 77.8–92.2 | 72/90 (80.0%) | 27/30 | 104/120 | n/a | n/a |
| GPT-6 Sol | `mcp_crowdall` | 73/90 (81.1%) | 73.3–88.9 | 63/90 (70.0%) | 27/30 | 100/120 | n/a | n/a |

**Paired changes, 15 non-browser targets, accepted tool** (percentage points, request-cluster 95%):

| Model | `mcp_alone`→`mcp_pack20` | `mcp_pack20`→`mcp_crowd200` | `mcp_crowd200`→`mcp_crowdall` | `mcp_alone`→`mcp_crowdall` |
|---|---|---|---|---|
| Haiku | −5.6 (−11.1 to −1.1) | −1.1 (−6.7 to +4.4) | +0.0 (−6.7 to +5.6) | −6.7 (−13.3 to −1.1) |
| Sonnet | −14.4 (−22.2 to −7.8) | +1.1 (−4.4 to +6.7) | −1.1 (−6.7 to +3.3) | −14.4 (−22.2 to −7.8) |
| Opus 5.5 | −6.7 (−12.2 to −2.2) | −1.1 (−5.6 to +2.2) | −3.3 (−8.9 to +2.2) | −11.1 (−17.8 to −5.6) |
| Fable 5.2 | −5.6 (−11.1 to −1.1) | +0.0 (no request changed) | +0.0 (−4.4 to +4.4) | −5.6 (−11.1 to +0.0) |
| GPT-6 Sol | −17.8 (−25.6 to −10.0) | +7.8 (+1.1 to +14.4) | −4.4 (−8.9 to −1.1) | −14.4 (−22.2 to −7.8) |

- **Accepted tool.** The change is at the first step, from one tool to 20. From 20 tools to 791 the accepted rate moves by a few points in either direction for every configuration.
- **Exact tool.** The exact rate keeps falling in the two larger setups, where equivalents from other servers are installed: at 791 tools it is 57–62% for the Claude Code models (a lower bound) and 70% for GPT-6 Sol.
- **Browser targets** are shown apart for the reason given in §5.3.
- Two-stage intervals, the all-20 paired changes and the miss classes are in `analysis/REPORT.md` and `analysis/derived/e2_*.csv`.

### 9.4 Experiment 3 and 3b

Rate with request-cluster 95% interval. The single-component baseline is E1 `alone` plus E3b for the 150 skill requests, and E2 `mcp_alone` for the tool requests.

| Model | Series | Single component | `mixed_smaller` (100 skills + 437 tools) | `mixed_larger` (400 skills + 791 tools) |
|---|---|---|---|---|
| Haiku | Skill requests (n=150) | 81.3% (75.3–87.3) | 23.3% (16.7–30.0) | 15.3% (9.3–21.3) |
| Haiku | Non-browser tool requests, accepted (n=90) | 84.4% (76.7–91.1) | 77.8% (68.9–86.7) | 75.6% (66.7–84.4) |
| Haiku | Non-browser tool requests, exact (n=90) | 84.4% | 60.0% (50.0–70.0) | 55.6% (45.6–65.6) |
| Sonnet | Skill requests (n=150) | 91.3% (86.7–95.3) | 74.7% (68.0–81.3) | 64.7% (56.7–72.7) |
| Sonnet | Non-browser tool requests, accepted (n=90) | 97.8% (94.4–100.0) | 80.0% (71.1–87.8) | 78.9% (70.0–86.7) |
| Sonnet | Non-browser tool requests, exact (n=90) | 97.8% | 61.1% (51.1–71.1) | 55.6% (45.6–65.6) |
| Opus 5.5 | Skill requests (n=150) | 95.3% (91.3–98.7) | 66.0% (58.7–73.3) | 56.0% (48.0–64.0) |
| Opus 5.5 | Non-browser tool requests, accepted (n=90) | 93.3% (87.8–97.8) | 77.8% (68.9–85.6) | 75.6% (66.7–84.4) |
| Opus 5.5 | Non-browser tool requests, exact (n=90) | 93.3% | 62.2% (52.2–72.2) | 57.8% (47.8–67.8) |

E3b alone: Haiku 24/30, Sonnet 29/30, Opus 30/30. All 20 tool targets, accepted: Haiku 95/120 and 95/120, Sonnet 98/120 and 97/120, Opus 97/120 and 95/120 (smaller, larger).

| Paired change from the single component (points, request-cluster 95%) | Haiku | Sonnet | Opus 5.5 |
|---|---|---|---|
| Skill requests → `mixed_smaller` | −58.0 (−66.0 to −50.0) | −16.7 (−23.3 to −10.7) | −29.3 (−37.3 to −22.7) |
| Skill requests → `mixed_larger` | −66.0 (−74.0 to −58.0) | −26.7 (−34.0 to −19.3) | −39.3 (−47.3 to −31.3) |
| Non-browser tool requests → `mixed_smaller` | −6.7 (−13.3 to −1.1) | −17.8 (−26.7 to −10.0) | −15.6 (−23.3 to −8.9) |
| Non-browser tool requests → `mixed_larger` | −8.9 (−15.6 to −2.2) | −18.9 (−27.8 to −11.1) | −17.8 (−25.6 to −10.0) |

**Skill-request misses** were mostly built-in actions only: Haiku 95 and 109 runs (77 and 87 of them turn-limited), Sonnet 18 and 30 (7 and 10), Opus 34 and 49 (29 and 39), for the smaller and the larger mix. The built-in actions in those runs were `Glob` (327 runs), `Grep` (189), `Bash` (46, all refused), `Read` (33) and `Write` (23), consistent with searching the folder for files the requests mention. An overlapping tool family was selected on 4 to 7 skill requests per setup.

**The same targets in E1.** On the 20 E1 targets, the mixed setups gave Haiku 24 and 15 of 120, Sonnet 87 and 76, Opus 79 and 64 (smaller, larger). In E1 the same models reached 50, 82 and 90 of 120 at `pack20`, 26, 61 and 78 at `crowd200`, and 13, 32 and 40 at `crowd1000`. Skill selection in the mixed setups was therefore not below the skills-only setups of similar size. The captured listings give one reason: every E1 target kept its description in both mixed setups, as at `crowd200`, while 6 of 20 did at `crowd1000` (§10). The sampled skills also differ from E1's. The data do not separate these from an effect of the tools.

## 10. What the model saw: captured skill listings

The raw logs do not contain the request a harness sends to the model. The skill listing was captured separately (`listing/`).

**Method.**
- `listing/capture.py` runs each harness with the commands, flags and test folders of the study, pointed at a local stand-in server in place of the model API. The server records the first model request and returns a canned reply, which ends the run. No model is called, nothing reaches Anthropic or OpenAI, and request headers are never stored.
- One request per setup (the first `pdf` request), and one per `alone` folder (that target's first request).
- `listing/analyze_listing.py` extracts the listing and writes `listing/summary.csv` (one row per capture and setup) and `listing/targets.csv` (one row per capture, setup and target: listed or not, description characters shown and installed).
- The request bodies are not published: they contain the harness system prompts and local paths.
- Skills only. The tool listings were not captured.

**Claude Code** (2.1.332, plain-terminal environment, as in §2.1). `collect_claude.sh` captured the listing before E1, after E1, after the raised-budget runs (with the budget raised) and at the end of the collection. Two more captures use a different usage record.

| Capture (`harness` in the CSV) | Setup | Entries | With a description | Listing characters | Targets with a description |
|---|---|---|---|---|---|
| End (`claude-end`) | `alone`, 20 folders | | | | 20: each target listed with its full description |
| Before E1, after E1 and at the end (`claude-before-e1`, `claude-after-e1`, `claude-end`): three captures, the same rows | `pack20` | 34 | 34 | 13,805 | 20 |
| | `crowd200` | 234 | 108 | 29,008 (28,996 at the end) | 20 |
| | `crowd1000` | 1,034 | 19 | 29,981 | 6: `grill-me`, `json-canvas`, `mcp-builder`, `pptx`, `seo-audit`, `tdd` |
| End (`claude-end`) | `mixed_typical` | 114 | 82 | 28,933 | 20 |
| | `mixed_heavy` | 414 | 67 | 29,276 | 20 |
| Budget raised (`claude-raised-budget`) | `pack20` | 34 | 34 | 13,805 | 20 |
| | `crowd200` | 234 | 234 | 48,254 | 20 |
| | `crowd1000` | 1,034 | 1,034 | 186,787 | 20 |
| Clean usage record (`claude-fresh`) | `pack20` | 34 | 34 | 13,403 | 20 |
| | `crowd200` | 234 | 131 | 28,793 | 8: `animate` … `humanizer`, the alphabetically first |
| | `crowd1000` | 1,034 | 25 | 29,980 | 0 |
| Record seeded with heavy use of `seo-audit` and `pdf` (`claude-seeded`) | `crowd1000` | 1,034 | 22 | 29,968 | 2: `pdf`, `seo-audit` |

Every target is listed by name in every Claude Code capture. For the mixed setups, "targets" are the 20 of E1.

**Codex** (CLI 0.160.0, captured in November 2026):

| Setup | Entries | With a description | Listing characters | Targets listed | Targets with a description |
|---|---|---|---|---|---|
| `alone` (20 folders) | | | | 20 | 20, in full |
| `pack20` | 24 | 24 | 9,173 | 20 | 20, in full |
| `crowd200` | 224 | 224 | 11,681 | 20 | 20, each cut to 30–32 characters |
| `crowd1000` | 321 | 0 | 7,435 | 3: `animate`, `caveman`, `copywriting` | 0 |

At 1,020 skills the Codex listing holds its own 4 skills and then the installed skills in alphabetical order up to "developer-listening". The number of entries that fit depends slightly on the folder path: captures from other paths, not among the CSV rows, had 323 and 329 entries, with the same three targets.

**Findings.**
- **At 20 skills every description is listed** in both harnesses. The decline from `alone` to `pack20` happened with the full listing in view. The 14 entries besides the targets in Claude Code's listing are harness skills; the `init` event reports 20 built-in skills, so 6 of them are not listed to the model. The Claude Code `alone` folders are not among the captured rows; their listing is shorter than the uncapped one at 20 skills.
- **Claude Code caps the listing at about 30,000 characters.** The cap applies from ~220 skills on. Past it, skills keep their names and lose their descriptions.
- **Which Claude Code skills keep a description depends on a usage record** on the machine (`skillUsage` in `~/.claude.json`: a use count and last-used time per skill, shared across projects). In the experimenter's record the 20 targets had many recorded uses: all 20 are described at ~220 skills and 6 at 1,020. With a clean record (a separate `CLAUDE_CONFIG_DIR`) 8 are described at ~220 and none at 1,020. With a record seeded with two skills, exactly those two are described at 1,020.
- **The runs did not change the listing.** The three default-budget captures list the same number of entries and descriptions and the same described targets. A fresh folder per run does not reset the record, which is shared across projects.
- **Described targets were selected more often at 1,020 skills.** Counts from the E1 files: on the 6 described targets (36 requests) Haiku 11, Sonnet 19, Opus 22, Fable 31; on the other 14 (84 requests) Haiku 2, Sonnet 13, Opus 18, Fable 50. Fable selected most of its targets from bare names. The six targets were not assigned at random, so the comparison is descriptive.
- **Codex at 1,020 skills listed 3 of the 20 targets.** 11 of GPT-6 Astra's 12 hits there, and 11 of GPT-6 Sol's 14, were on those three (`copywriting` 5 of 6, `animate` 4 of 6, `caveman` 2 of 6 for both).
- **The Claude Code captures were made with Sonnet.** The harness builds the listing before any model call. Captures with the other three models are not among the published rows.

## 11. Checks

Three settings were changed one at a time to see how much each moves the result. Each check is 120 requests and is compared with a baseline batch of the same requests, both run on 2 December 2026 with Claude Code 2.1.332, in fresh folders outside any repository (`skills/checks/`, table in `analysis/derived/checks_paired.csv`, bootstrap of §8).

The baselines and the effort and turn checks were started from the Claude desktop app's environment (24 built-in skills: `n_skills` 44 and 1,044). The environment check compares that with the plain-terminal environment of the study at 20 skills.

| Check | Baseline | Check | Paired difference, points (request-cluster 95%) | Requests better / worse |
|---|---|---|---|---|
| Plain-terminal environment, Opus, `pack20` | 80/120 (66.7%) | 94/120 (78.3%) | +11.7 (+5.8 to +18.3) | 16 / 2 |
| Plain-terminal environment, Sonnet, `pack20` | 81/120 (67.5%) | 87/120 (72.5%) | +5.0 (+0.8 to +10.0) | 7 / 1 |
| `--effort high`, Opus, `pack20` | 80/120 (66.7%) | 88/120 (73.3%) | +6.7 (+2.5 to +10.8) | 8 / 0 |
| 8 turns in place of 3, Opus, `crowd1000` | 26/120 (21.7%) | 31/120 (25.8%) | +4.2 (−1.7 to +10.0) | 9 / 4 |
| 8 turns in place of 3, Sonnet, `crowd1000` | 26/120 (21.7%) | 31/120 (25.8%) | +4.2 (−1.7 to +10.0) | 10 / 5 |

- **Environment.** Starting Claude Code from the desktop app's environment lowered selection at 20 skills, by 12 points for Opus and 5 for Sonnet. The study uses the plain-terminal environment, which is what a user in a terminal gets.
- **Effort.** High effort raised Opus's selection at 20 skills by about 7 points. The study's rates are for the default effort.
- **Turns.** With 8 turns no run ended at the turn limit (65 Opus and 36 Sonnet baseline runs did), and selection rose by about 4 points, with an interval that includes zero. Most runs that stop at 3 turns without the skill do not select it with 5 more.
- **Run-to-run variation.** The two environment check batches have the settings of the study's `pack20` runs. They gave 94 and 87 of 120; §9.1 has 90 and 82 for the same models and requests.

**Limits of the checks.** One batch per check, two models, one setup each. In the `crowd1000` folders of the baselines and the turn checks the 20 targets were the first files a broad `Glob` returned; the study's folders use a shuffled order (§2.1). Baseline and check share this, so the paired difference is not affected, but the levels (21.7%, 25.8%) are not comparable with §9.1. The check records do not carry the version or model ID, and their raw logs are not published.

## 12. Tokens and cost

**Usage fields.**
- Claude Code records keep `total_cost_usd` (Claude Code's own list-price estimate) and input, cache-creation and cache-read tokens summed over the turns of the run. A tool run stopped at the accepted call reports neither.
- Codex reports `input_tokens`, `cached_input_tokens`, `cache_write_input_tokens` and `output_tokens` (which includes `reasoning_output_tokens`) per `turn.completed`, summed over all model requests of the run.

**Prices for Codex**, from the OpenAI model pages: `gpt-6-astra` (checked 20 November 2026) input $10, cached input $1, cache writes $12.50, output $50 per million tokens; `gpt-6-sol` (checked 25 November 2026) input $2, cached input $0.20, output $10, with the cache-write price not listed and taken as $2.50, the same ratio to input as for Astra. The Astra page prices requests over 272K input tokens at 2× (1.5× for output). No Astra run's summed input exceeded 272K; 51 GPT-6 Sol runs did (3 in E1, 48 in E2), across several model requests. Standard rates are applied throughout, so those runs' costs are lower bounds if a single request crossed a long-context threshold. The Codex amounts were not reconciled with an invoice.

| Configuration | E1 | E2 | E3 | E3b | Total in the results tables | Raised budget (120 runs) |
|---|---|---|---|---|---|---|
| Claude Code, Haiku | $2.01 | $0.40 | $2.59 | $0.09 | $5.08 (1,530 runs) | $2.15 |
| Claude Code, Sonnet | $29.24 | $4.09 | $41.53 | $0.99 | $75.85 (1,530 runs) | $37.96 |
| Claude Code, Opus 5.5 | $58.53 | $8.34 | $84.20 | $1.99 | $153.07 (1,530 runs) | $76.77 |
| Claude Code, Fable 5.2 | $120.29 | $16.63 | n/a | n/a | $136.91 (960 runs) | $148.28 |
| Codex, GPT-6 Astra | $119.13 | n/a | n/a | n/a | $119.13 (480 runs) | n/a |
| Codex, GPT-6 Sol | $30.81 | $35.79 | n/a | n/a | $66.60 (960 runs) | $12.60 |

- **Claude Code:** $370.91 at list price for the 5,550 runs and $265.17 for the 480 raised-budget runs, by Claude Code's own estimate. The runs were made on the experimenter's subscription and were not billed per token. The E2 and E3 figures leave out the tool runs stopped at the accepted call (2,218 runs), which report no cost.
- **Codex:** $198.33 billed per token through the API key ($185.73 for the runs in the results tables, $12.60 for the raised-budget runs), calculated from reported usage.
- Runs outside these results (the checks of §11, setup tests) are not in the table.

**Indirect evidence on listing size.** Codex's cache writes per run grew from 13,200 tokens (`alone`) to 20,300 (`crowd1000`) for GPT-6 Astra, and from 13,600 to 22,700 for GPT-6 Sol, far less than 1,000 added descriptions would take. This agrees with the capped listing of §10. Claude Code's summed input per Sonnet run rose from 38,600 to 74,100 tokens; that rise mixes listing size with extra turns. In E2, GPT-6 Sol's mean summed input per run was 74,000, 105,500, 161,300 and 200,700 tokens in the four setups. Per-setup means are in `analysis/derived/claude_usage_per_run.csv` and `gpt_usage_per_run.csv`.

## 13. Data, files, reproducing

| File | Content |
|---|---|
| `skills/<model>.jsonl` (`haiku`, `sonnet`, `opus`, `fable`) | E1, Claude Code, 480 runs each |
| `skills/gpt.jsonl`, `skills/gpt_sol.jsonl` | E1, Codex: GPT-6 Astra, GPT-6 Sol, 480 runs each |
| `skills/e1_fullbudget_<model>.jsonl` (the four Claude Code models, `gpt_sol`) | E1 `crowd1000` with the listing budget raised, 120 runs each |
| `mcp/<model>_tools.jsonl` | E2 for the four Claude Code models (480 runs); for `haiku`, `sonnet`, `opus` also the E3 tool requests (240 runs) |
| `mcp/<model>_skillmix.jsonl` (`haiku`, `sonnet`, `opus`) | E3b (30 runs) and the E3 skill requests (300 runs) |
| `mcp/gpt_sol_tools.jsonl` | E2, GPT-6 Sol, 480 runs |
| `skills/raw/`, `skills/raw_fullbudget/`, `mcp/raw_tools/`, `mcp/raw_skillmix/` | Raw event logs of all 6,030 Claude Code runs, scrubbed (below) |
| `skills/checks/` | Five check batches of 120 runs and two baseline files of 240 runs (§11) |
| `listing/capture.py`, `listing/analyze_listing.py`, `listing/summary.csv`, `listing/targets.csv` | Captured skill listings (§10, `listing/README.md`) |
| `analysis/analyze.py` | The single analysis entry point |
| `analysis/REPORT.md`, `analysis/derived/*.csv`, `analysis/derived/manifest.json` | Derived tables; SHA-256 of every input |
| `analysis/derived/checks_paired.csv` | The checks of §11 |
| `analysis/derived/paired_vs_alone.csv`, `analysis/derived/e3_chart_rates.csv` | Tables behind the post's forest plot and mixed-scenario chart |
| `analysis/alt_judge_prompt.md`, `analysis/alt_judge_input*.json`, `analysis/alt_judgments*.json`, `analysis/alt_judge_rules.py`, `analysis/alt_judge_make_batch.py` | Blind alternative ratings (§7.4) |
| `collect_claude.sh` | The Claude Code collection, as run |
| Experiment scripts | `skills/prompts.json`, `skills/build.py`, `skills/run.py`, `skills/run_codex.py`, `mcp/build.py`, `mcp/run.py`, `mcp/stub_server.py`, `mcp/mcp_targets.json`, `mcp/trending_skill_prompts.json`, `mcp/tools_inventory.json` |
| `survey/`, `sources/` | Survey scripts and outputs; the repository list and pinned commits |
| `post/` | The blog post and its figures, built from the derived tables |

**Result records** are as the runners wrote them, except that each record's `raw` path points to the published log folder. The `raw` paths in `mcp/gpt_sol_tools.jsonl` name logs that are not published.

**How the raw logs are scrubbed.** Each published log holds the command line, the event stream, stderr and the return code of one run. Before publication:
- local paths were replaced with placeholders (`<iso>` for the per-run folder, `<repo>`, `<tmp>`);
- the machine-specific fields of the `init` event (memory and scratch paths and similar) and every `rate_limit_event` (it carries the account's usage) were removed;
- the experimenter's name and email were replaced with `<user>` (Claude Code gives the model the account's display name, and one run signed a document with it);
- the result of any `Artifact` `list` or `read` call would be replaced; no run in the published logs made one;
- the copies of memory files that the runner stores in each log were left out.

**Reproducing.**
1. `python3 analysis/analyze.py` regenerates `analysis/REPORT.md` and `analysis/derived/` from the shipped files. It needs only PyYAML.
2. Re-running the experiments needs the cloned repositories at the commits in `sources/source_commits.tsv` (`sources/fetch_sources.sh`), then `python3 skills/build.py` and `python3 mcp/build.py` for the test folders (`envs/`, `envs2/`).
3. Claude Code: `./collect_claude.sh [OUT_DIR]` runs the whole collection of §2.1 from a plain terminal. Use an output folder of your own, not the shipped result files.
4. Codex: `skills/run_codex.py` for E1, and `mcp/run.py codex gpt-6-sol mcp <out>` with `CODEX_MODEL=gpt-6-sol CODEX_APPROVE_MCP=1 CODEX_WEB_SEARCH=disabled` for E2, with a scratch `CODEX_HOME` and test folders outside any git repository (`ENVS2_DIR`).
5. The listing capture (§10) needs the harnesses and the test folders. It calls no model (`listing/README.md`).
6. Results depend on the harness version, on the usage record of the machine (§10) and on model versions behind the aliases, so a rerun will not reproduce the numbers exactly.

## 14. Limitations

- **Selection, not quality.** The study measures whether the designated component was selected within the window. Skill bodies and tool results are stubs, so nothing is known about whether the request would have been completed, or completed better with the component.
- **Minimal setup.** The folder holds only the installed skills (and, in tool runs, the tool definition files): no project files, no repository, no browser state. Requests refer to files that do not exist, and many misses are searches for them. Because the skills are the only files, a file search can reach a `SKILL.md` directly. This is a routing test, not ordinary task execution.
- **Bounded window.** Claude Code skill requests have 3 turns. Rates are "within the window"; a turn-limited miss is not "never selected". The 8-turn check (§11) moved the 1,020-skill rate by about 4 points for two models. Codex has one turn without a cap, so the windows of the two harnesses differ.
- **The usage record decides which descriptions survive.** At ~220 skills and above, Claude Code lists descriptions for the skills its usage record ranks highest. In the experimenter's record the targets had many uses, which favoured them: all 20 were described at ~220 skills and 6 at 1,020. With a clean record 8 of 20 are described at ~220 and none at 1,020. The Claude Code rates at those sizes are specific to this record and are probably higher than a new installation would give.
- **One run per request, one filler sample, six LLM-written requests per target.** Run-to-run variation is not in the intervals (§11 shows differences of 3 to 4 points between two batches with the same settings). Results describe this sampled collection and these requests, not installations in general. 63 of 150 skill requests contain a word of the target's name.
- **Tool hits count accepted equivalents; skill hits are exact.** A call of a tool listed beforehand as equivalent is a hit, while another skill that could do the job is a miss, rated only retrospectively (§7.4). The exact-tool rates of §9.3 are the closer comparison with skills, and for Claude Code they are lower bounds. Accepted sets are tool names; arguments are not checked.
- **`Read` in place of `Skill`.** A Claude Code agent that opens the designated skill's file with `Read` and does not call `Skill` is a miss (19 E1 runs, 16 of them Haiku), while in Codex reading the file is the selection.
- **The harnesses were collected on different dates and with different controls.** Claude Code: one day, one version, raw logs for every run. Codex: November 2026; no raw logs for E1, so its environment in those runs cannot be verified, and its bundled skills were left on. Codex had a shell and Claude Code did not.
- **Configurations, not models.** Each result belongs to a model in a harness with its built-in skills and tools, permissions, listing budget and discovery mechanism (`ToolSearch` in Claude Code, a deferred tool list in Codex). Differences between Claude Code and Codex rows are not differences between models.
- **Settings matter.** The checks (§11) show that the starting environment and the effort level each move selection at 20 skills by 5 to 12 points. The rates hold for the protocol of §2, not for Claude Code in general.
- **No mixed scenarios for Fable and Codex; no tool runs for GPT-6 Astra.** The mixed scenarios are two constructed setups that change skills and tools together, so they identify no interaction.
- **Stubs change later behaviour.** The skill stub tells the agent to reply in one sentence, and every tool returns "Done.", so what happens after the first selection is not normal agent behaviour. Browser targets in the two small tool setups have no tool for opening a page.
- **Reconstructed tool schemas.** Three of the four sources have schemas rebuilt from documentation; 85 array parameters lack `items`. No claim is made that schema details cannot affect selection.
- **Listings were captured, not logged.** They show what each harness sends with the same version, flags and folders, before, between and after the runs, not the request of each run. Tool listings were not captured.
- **Retrospective choices.** The 15-target subset and the alternative ratings were decided after results had been seen.
- **The survey** covers a selected corpus and what a static scanner detects. It makes no claim about the ecosystem.

**Mitigations are untested.** Sharper descriptions, router skills, hooks, retrieval and larger listing budgets are hypotheses, apart from the one raised-budget comparison of §9.2. Installing fewer skills is the manipulation that was tested, and its effect on task quality was not measured.
