# Skill and MCP tool selection under load: methodology

> **Two collections. Read this first.**
> The results in the post and the README come from the **second collection** of the Claude Code experiments (2 December 2026), described in **§18**, together with the Codex runs of November. `python3 analysis/analyze.py` produces those numbers (`analysis/REPORT.md`, `analysis/derived/`).
> §1 to §17 document the **first collection** (20 November to 2 December 2026): its design, which the second collection kept, and its results, which the second collection replaced for Claude Code. Its numbers are produced by `python3 analysis/first_collection/analyze.py` (`analysis/first_collection/REPORT.md` and `derived/`). Where a figure in §9 to §14 predates round 3 of the tool runs (§15), that generated report is the reference. §18.1 says why the Claude Code runs were collected again.

The design, measurement and statistics below apply to both collections unless §18 says otherwise. The first collection's data were gathered on 20 and 22 November 2026 (§1.1), with later additions (§14 to §17). Its skill listings were captured on 24 November 2026, after the main runs (§10).

**Research question (exploratory):** in these model–harness configurations, how often is a designated skill, or an accepted MCP operation, selected within the observation window as the installed collection changes?

The study keeps three questions apart:

| Question | Measured here? |
|---|---|
| **Target retention:** was the designated component selected? | Yes. This is the primary metric. |
| **Appropriate routing:** was some acceptable component selected for the request? | Partly. Retrospective and exploratory (§7.4). |
| **Task performance:** was the request completed correctly? | No. Skill bodies and tool results are stubs; files do not exist. |

All paths are relative to the repository root.

---

## 1. Overview

| # | Experiment | Status | Retained runs |
|---|---|---|---|
| 0 | Static survey of a selected sample of popular skill repositories | Done | n/a (no model calls) |
| 1 | Skills only: does the designated skill get selected as more skills are installed? | Done: Haiku, Sonnet, GPT | 2,400 |
| 2 | MCP tools only: same design with published MCP tool definitions | Done: Haiku, Sonnet (round 2). GPT partial (`mcp_alone` 120, `mcp_pack20` 54) | 1,134 |
| 3 | Two constructed mixed scenarios, skills and MCP servers together (`mixed_smaller`, `mixed_larger`) | Done: Haiku, Sonnet (round 2). GPT not run | 1,080 |
| 3b | Five skills from GitHub-trending repositories, installed alone | Done: Haiku, Sonnet. GPT not run | 60 |

Two further configurations, Claude Fable 5.2 and GPT-6 Sol, ran Experiments 1 and 2 later (960 runs each), and Claude Opus 5.5 ran every Claude Code experiment on a newer Claude Code version (§17). They are described in §14, and the sections before it describe the original three configurations unless they say otherwise.

**Round 3.** All tool runs (E2, and the tool requests of E3) were later repeated for Haiku, Sonnet, Fable 5.2 and GPT-6 Sol with a stub reply that does not end the run, and with the Codex setup corrected. `analyze.py`, the README and the post use round 3 for every tool result. It is described in §15; §9.2, the tool rows of §9.3, and §14.3–14.4 keep the earlier numbers for the record.

A **run** is one request sent once to one model–harness configuration in one setup. A proposed follow-up, kept separate from these results, is in `FOLLOWUP_PROTOCOL.md`.

### 1.1 Data collection: two rounds

Data were collected in two rounds, with the same harness versions (Claude Code 2.1.328, Codex CLI 0.160.0).

- **Round 1, 20 November 2026:** E1 for all three configurations, E3b, every Codex run, and a first pass of the Claude Code E2/E3 runs.
- **Round 2, 22 November 2026:** all 2,040 Claude Code E2/E3 runs (Haiku and Sonnet, 1,020 each) were run again, because two problems in how Claude Code was launched affected the first pass:

1. **MCP calls were refused.** In headless mode (`claude -p`), Claude Code asks for permission before it runs an MCP tool. With nobody to approve, the call is refused unless the server is allowed with `--allowedTools mcp__<server>`. Round 1 did not pass this flag, so every Claude Code MCP call returned “Claude requested permissions to use mcp__…, but you haven't granted it yet” instead of the stub result. The runner recorded selection from the call itself, so **which tool was called first was recorded correctly**. Everything after that first call did not follow the design: what the agent did after the refusal, second steps of browser tasks, and the any-time selection metric. Codex runs are not affected (`approval_policy="never"` records the call before execution, §5.5). Skill loads are not affected: the `Skill` tool needs no approval, and every `Skill` call in round 2 returned without an error.
2. **Claude Code's auto-memory carried notes between runs.** Claude Code keeps an auto-memory per folder path and loads its index at the start of every session in that folder. In round 1, all runs of one setup shared one folder. Agents answering the `memory.create_entities` requests usually saved the fact with Claude Code's own memory instead of calling the memory MCP tool, and later runs in the same folder then started with those notes (five short entries about a fictional manager, project and package manager). This affected six E2/E3 folders from 20 November 14:18 onwards, and one E1 folder (§9.1).

Round 2 differs from round 1 in two settings and nothing else:
- `--allowedTools mcp__<server>` for every configured server (`ALLOW_MCP=1` in `mcp/run.py`), so calls reach the stub;
- every run in a fresh copy of its test folder, at a new path with the same folder name (`ISOLATE=1`), so every run starts with an empty auto-memory. Notes a run saves are kept in its raw log.

Models, folders, requests, tool definitions, stub text and turn limits are the same in both rounds. Before round 2, a pass that allowed MCP calls but still used shared folders was started and stopped after E2 and part of E3 (1,175 runs). Its records and logs are not part of the repo.

**E1 rerun.** The 18 E1 runs of Sonnet, `caveman`, `alone` (6 requests × 3 repetitions) were also run again on 22 November, because runs in that folder had started with a carried-over note (§9.1). Each run had its own fresh folder (`ISOLATE=1` in `skills/run.py`), with the original command and 3-turn limit. Results are in `skills/sonnet_e1_caveman_rerun.jsonl`.

**What the analysis uses.** Round 2 for the Claude Code E2/E3 runs; round 1's Claude Code E2/E3 records are skipped. The E1 rerun in place of the original 18 records of that folder. Round 1 for the rest of E1, for E3b and for every Codex run. All result files are kept on disk unchanged.

**Raw logs.** Every round 2 run and every run of the E1 rerun kept its full event stream (`mcp/raw/` and `skills/raw_e1/`, with local paths removed). `analysis/raw_checks.py` uses them to check what the records alone could not (§7.5).

---

## 2. Model–harness configurations

The systems differ in model, harness, tool affordances, budgets and permissions. Differences between them are differences between **configurations**. They are not attributed to the model alone or to the harness alone.

| Harness | Version | Model as requested | Access route | Skill exposure | Detection rule (what is recorded) |
|---|---|---|---|---|---|
| Claude Code | 2.1.328 | `--model haiku` (Claude Haiku 5.5), `--model sonnet` (Claude Sonnet 5.5) | Experimenter's Claude subscription | `.claude/skills/<name>/SKILL.md` in the working folder | **Invocation attempt:** a `Skill` tool call with that name. Loading success was not verified. MCP: a `mcp__<server>__<tool>` call. |
| Codex CLI | 0.160.0 | `gpt-6-astra`, reasoning effort `medium` | E1 and the first 170 E2 runs: API key in a scratch `CODEX_HOME`. Five E2 runs: ChatGPT subscription with `--ignore-user-config` | `.agents/skills`, a symlink to the same folder | **Command proxy:** a completed `command_execution` whose command text matches `skills/<name>/SKILL.md`. Exit status and output were not checked. MCP: an `mcp_tool_call` item on `item.started`. |

Model IDs are the aliases as requested. The result records of the first collection do not carry the resolved model ID; the raw logs that exist do (`init` event), and the second collection records it in every run (`model_id`, §18.2).

**Observation windows.** Claude Code: `--max-turns 3` in E1 and `--max-turns 4` in E2/E3/E3b. Codex `exec`: one turn with no turn cap; timeouts were 300 s (E1) and 420 s (E2). The two harnesses therefore had different opportunities to select a component. The size and direction of that effect on cross-harness comparison is not quantified.

**Harness-provided capabilities.** “Alone” means one *experimental* component, not one available capability. The Claude Code `init` event reported 23 built-in skills in every setup (24/43/243/1,043 skills in total in E1), plus 27 built-in tools. The round 2 raw logs record the list: `Glob`, `Grep`, `Read`, `Write`, `Edit`, `NotebookEdit`, `WebSearch`, `ToolSearch`, `Skill`, `Task`, and tools that came from the Claude desktop app environment the runs were launched from (`Artifact`, `CronCreate`, `PushNotification`, `SendMessage`, `Workflow` and others). `Bash` was disallowed. MCP tools and some built-ins (such as `WebFetch`) were deferred behind `ToolSearch`. Codex exposes a shell and its own MCP discovery tools (`list_mcp_resources`, `list_mcp_resource_templates`). The Codex tool inventory was not recorded. Codex 0.160.0 also installs 5 bundled skills into `$CODEX_HOME/skills/.system` on first start (`imagegen`, `openai-docs`, `review-agent`, `skill-creator`, `skill-installer`), enabled by default. The study did not turn them off, so they were listed next to the experimental skills, and “alone” meant the target plus 5 bundled skills, 4 of which appeared in the captured listings (§4.4, §10).

**Permissions (Claude Code).** Runs used the default permission mode with nobody to approve, so any call that needed approval was refused: `WebSearch` always, `WebFetch` except for a few pre-approved documentation sites, searches and reads outside the test folder, writes into the test folder, and most subagent launches. Reads and writes in Claude Code's own memory and session scratch folders were allowed. Codex, by contrast, completed its own built-in web search in 46 of its 175 E2 runs, so web search was an alternative route for GPT but not for Claude. This is one more way the configurations differ. In round 1 the default mode also refused every Claude Code MCP call (§1.1). In round 2 only the stub MCP servers were pre-approved. The raw-log counts are in `analysis/derived/raw_checks.csv`.

**Auto-memory (Claude Code).** On, as by default. In round 2 and in the E1 rerun, each run started with an empty memory (§1.1).

**Documented listing limits** (sources: [Claude Code skills docs](https://code.claude.com/docs/en/skills.md), [Codex skills docs](https://learn.chatgpt.com/docs/build-skills), [Agent Skills spec](https://agentskills.io/specification)):
- **Claude Code:** the skill listing gets 1% of the context window. Each description is capped at 1,536 characters. When the listing overflows, descriptions of the least-used skills are dropped.
- **Codex:** the listing gets 2% of the context window, up to 10,000 tokens, and descriptions may be shortened or omitted.

The study runs did not record the rendered listing each model received. It was captured after the main runs, for the skills setups only (§10). For the round 2 Claude Code E2/E3 runs, the raw `init` event records the names of the skills and tools that were exposed, but not the text the model saw.

---

## 3. Experiment 0: static survey

**Corpus (frozen).** A selected sample of popular repositories found through the stated searches. It is not a verified ranking of the most popular repositories globally.
- Searches: `gh search repos` over `topic:claude-skills`, `topic:agent-skills`, `topic:claude-code-plugin`, `topic:claude-code-skills`, `topic:claude-code`, `topic:agents-md`, `topic:claude-code-subagents`, `skills in:name claude`, `topic:mcp-server` and `topic:ai-agents`, sorted by stars.
- From these, 36 repositories with `SKILL.md` files were hand-picked. Seven skill repositories from [GitHub trending (monthly)](https://github.com/trending?since=monthly) on 20 November 2026 were added.
- In total, 43 repositories were cloned and 42 contain skills. Commits are in `sources/source_commits.tsv`.

**Units.**
- 14,418 `SKILL.md` files.
- 7,848 distinct *files*, meaning distinct SHA-1 contents. Distinct files are not distinct capabilities.
- 6,908 skills after collapsing duplicate names within each repository. This is the unit for listing size and test detection.

**Checks.** `survey/scan.py` runs static text parsing only, and no repository code was executed. It checks:
- frontmatter and name rules;
- description length and trigger wording;
- body length;
- broken references;
- orphan files;
- undeclared Python dependencies;
- old model IDs and personal paths;
- test or eval files inside the skill folder.

**Headline numbers, bounded to what the scanner detects:**
- Each structural defect class affects 0–3% of distinct files. The classes are invalid frontmatter or name, broken links or paths, undeclared dependencies, personal paths and old model IDs.
- Some hygiene findings are more common: 4.8% of files exceed 500 body lines, 16.2% bundle files that are never referenced, and 47.9% have no explicit trigger wording.
- Bundled test or eval files were detected for 177 of 6,908 skills (2.6%). Tests can live outside the skill folder, so this does not mean the other skills were never tested. A matching filename also does not establish a meaningful evaluation.
- 16 of 42 repositories exceed 8,000 characters of listing if installed whole.
- 831 skill names occur in two or more repositories.

Full tables: `survey/report.txt`, `survey/weight.txt`, `analysis/derived/survey.json`.

---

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

**Requests.** There are 120 requests, 6 per skill (`skills/prompts.json`), written with an LLM. They were written before any model run and not edited afterwards. The prompt audit (`analysis/derived/prompt_audit.csv`) found none with explicit invocation syntax, meaning a slash command, the word “skill”, `$name` or “use the <name>”.

63 of the 150 skill requests (E1 plus E3b) contain a word from the target's name, for example “Grill me…” or “report.pdf”. Lexical overlap is not a flaw in itself, but it affects any interpretation about distinctiveness.

### 4.2 Setups
| Setup | Experimental skills installed |
|---|---|
| `alone` | The target only (one folder per target) |
| `pack20` | The 20 targets |
| `crowd200` | The 20 targets plus 200 sampled additional skills |
| `crowd1000` | The 20 targets plus 1,000 sampled additional skills |

The additional skills are **one** uniform random sample (seed 7) from **one** collection, `sickn33/agentic-awesome-skills`. Target names and the names of Claude Code's built-in skills are excluded. `crowd200` is a subset of `crowd1000`.

Some additional skills overlap with targets, for example 16 others containing “seo” and 14 containing “bug” or “debug”. Results describe this sampled collection, not installations in general (`skills/build.py`).

### 4.3 Stubs
Each installed skill keeps its original `name`, `description` and `when_to_use`, re-serialised as YAML. The body is replaced with: “The instructions for this skill are omitted in this test. Reply with one short sentence.”

This preserves the metadata that initial routing depends on. It changes later behaviour, because the stub tells the agent to stop. Initial routing and later actions are analysed separately (§7.3).

### 4.4 Isolation and invocation
Each run is a fresh process in the setup's folder. The folder contains only the skills: **no files, no repository, no browser state.** This is a minimal-context routing test, not ordinary task execution. Requests that mention files (31 of 120) refer to files that do not exist.

Claude Code (`skills/run.py`):
```
claude -p "<request>" --model <haiku|sonnet> --output-format stream-json --verbose \
  --setting-sources project --strict-mcp-config --no-session-persistence \
  --max-turns 3 --disallowedTools Bash
```
The 18 runs of the E1 rerun (§1.1) used the same command, each in a fresh copy of the folder.

Codex (`skills/run_codex.py`):
```
codex exec --json --ephemeral --skip-git-repo-check -s read-only \
  -c model_reasoning_effort="medium" "<request>"
```
`CODEX_HOME` was a scratch folder containing only an API-key login and `model = "gpt-6-astra"`. On first start Codex adds its 5 bundled skills to that folder (§2). They were not turned off (`-c skills.bundled.enabled=false` does that), so they were listed next to the experimental skills in every setup; the captured listings include 4 entries of Codex's own (§10). The skill detector matches `skills/<name>/SKILL.md`, which does not match `skills/.system/<name>/SKILL.md`, so a read of a bundled skill would have been recorded as no skill rather than as another skill. This affects only how misses are classified, not hits.

### 4.5 Repetitions
Haiku 1, Sonnet 3, GPT 1 repetition per request: 480 + 1,440 + 480 runs, all executed on 20 November 2026. The 18 Sonnet runs of `caveman` `alone` were run again on 22 November (§1.1, §9.1). Repetitions are not new task scenarios: the 2,400 runs reuse 120 requests attached to 20 skills.

---

## 5. Experiment 2: MCP tools only

### 5.1 Tool definitions and fidelity
791 definitions from 73 servers (`mcp/tools_inventory.json`), obtained from published data without running the servers:

| Source | Tools | Fidelity label |
|---|---|---|
| [`github/github-mcp-server`](https://github.com/github/github-mcp-server) toolsnaps | 149 | Exact name, description and schema |
| [`ChromeDevTools/chrome-devtools-mcp`](https://github.com/ChromeDevTools/chrome-devtools-mcp) `docs/tool-reference.md` | 63 | Exact name and description; schema reconstructed |
| [`microsoft/playwright-mcp`](https://github.com/microsoft/playwright-mcp) README | 72 | Exact name and description; schema reconstructed |
| [LiveMCPBench](https://github.com/icip-cas/LiveMCPBench) `mcp_arg_*.json` | 507 | Name and description as published by the benchmark; schema reconstructed |

**Schema audit** (`analysis/derived/schema_audit.json`, structural checks only):
- 85 array parameters in reconstructed schemas lack `items`. Eight target or accepted tools are affected, including `memory.create_entities`, `mcp-server-chart.generate_bar_chart` and `playwright-mcp.browser_fill_form`.
- Enum constraints written in prose became plain strings.
- Required flags were spot-checked against the pinned Chrome DevTools reference. For example, `pageId` is required there too.

Both harnesses accepted the definitions (no connection failures; see the audit). The study does not assert that schema differences cannot affect selection.

### 5.2 Stub MCP server
`mcp/stub_server.py` implements `initialize`, `tools/list`, `tools/call` and `ping` over stdio. Every call returns “Stub result: this tool is disabled in a test. Reply with one short sentence.” This is synthetic feedback that ends most episodes after the first call (§7.3). In round 2, which the results use, every Claude Code MCP call returned the stub text (`analysis/derived/raw_checks.csv`). In round 1 the Claude Code calls never reached the stub, because they were refused (§1.1).

### 5.3 Targets, requests and accepted operations
There are 20 target tools with 6 requests each (`mcp/mcp_targets.json`):
- GitHub: `create_issue`, `create_pull_request`, `search_code`, `list_notifications`
- Playwright MCP: `browser_take_screenshot`, `browser_fill_form`
- Chrome DevTools: `performance_start_trace`, `list_console_messages`, `lighthouse_audit`
- `context7`, `fetch`, `git`, `filesystem`, `memory`, `time`, `yahoo-finance`, `wikipedia`, `arxiv`, `youtube-transcript`, `mcp-server-chart`

Each target has an accepted set of equivalent tool names. Two examples:
- `github.create_issue` accepts `issue_write`.
- The stock-price target accepts the price tools of five servers.

The sets were written before the main runs, with one pilot-informed addition (`issue_write`). **Accepted sets are tool names. Arguments were not recorded**, so a multi-operation tool such as `issue_write` cannot be confirmed to have been called with a create operation.

**Browser targets.** Five targets need a page to be open first. In `mcp_alone` only the target tool exists. In larger setups, navigation tools exist too.

**The 15-target subset is retrospective.** The design treated these five as multi-step from the start and scored them with a lenient browser-family score (§7.3). Reporting the 15 single-step targets as the main MCP subset, with strict operation scoring, was decided after results had been seen. It is therefore a retrospective restriction. Strict all-20 results are reported next to it for both Claude Code models (§9.2, and Table 4 of the post).

### 5.4 Setups
| Setup | Tools |
|---|---|
| `mcp_alone` | The target tool only, on its real server name |
| `mcp_pack20` | The 20 targets |
| `mcp_crowd200` | 20 targets plus 200 random others (seed 11) |
| `mcp_crowdall` | 20 targets plus all 771 others |

### 5.5 Invocation
Claude Code: as in §4.4, plus `--mcp-config` and `--max-turns 4`. In round 2, also `--allowedTools mcp__<server>,…` for every configured server, and each run in a fresh copy of the test folder (§1.1).

Codex: `codex exec --json --ephemeral --skip-git-repo-check [--ignore-user-config] -s read-only -c model="gpt-6-astra" -c model_reasoning_effort="medium" -c approval_policy="never" -c mcp_servers.<name>.command=... "<request>"`.

With `approval_policy="never"`, an MCP call is attempted but not executed: Codex records the call the model made and returns “MCP tool call requires approval, but approval policy is never” instead of the stub result. Selection is therefore observed, but what the agent did next was a reaction to that error. Servers can be pre-approved with `-c mcp_servers.<name>.default_tools_approval_mode="approve"`; the study did not do this, and the Codex MCP runs were not repeated. A stub server that fails to start leaves no trace in the Codex output, so a GPT MCP miss cannot be told apart from a server that never connected. **Access-route change:** runs 1–170 used the API key and runs 171–175 the ChatGPT subscription.
- The five subscription runs averaged 138.6K input tokens, against 86.6K on the API key in the same setup. This is direct evidence that the execution environments differ.
- They are tagged separately, and the four successful ones are included only in pooled `mcp_pack20` counts that are always shown with their denominator.

---

## 6. Experiment 3: two constructed mixed scenarios, and 3b

| Setup (name in the run records) | Skills | MCP tools |
|---|---|---|
| `mixed_smaller` (`mixed_typical`) | 25 targets + 75 sampled = 100 | 437: the full servers of the 20 tool targets plus four document servers |
| `mixed_larger` (`mixed_heavy`) | 25 targets + 375 sampled = 400 | all 791 |

**Skill targets:** the 20 from E1, plus five from trending repositories: `hallmark`, `security-audit`, `seo`, `ffmpeg-skill`, `ig-carousel`.

**Sampled skills:** 40% from 342 skills of trending and popular repositories, and 60% from `sickn33/agentic-awesome-skills` (seed 11). The 75 sampled skills are a subset of the 375.

Several overlaps were placed deliberately, for example `xlsx` next to an Excel MCP server. Both request sets ran in both setups: 150 skill requests and 120 tool requests.

These are **two constructed scenarios**. They change skills and tools at the same time, so they do not identify an interaction between skills and tools. They are not a sample of typical installations.

E3b runs the five trending skills `alone` with 4 turns.

---

## 7. Measurement

### 7.1 Termination status
Termination status is derived independently of selection:
- **completed:** Claude `success`, Codex `ok`
- **turn_limit:** Claude `error_max_turns`
- **api_error:** for example HTTP 429
- **timeout**
- **harness_error**
- **unknown**

Turn-limited runs are **retained** in every denominator. A target selected before the limit is still a hit. A run that hit the limit without the target is “not observed within the window”, never “never selected”.

### 7.2 Retry and denominators
- **Logical run key:** E1 uses (model, setup, target, request, repetition). E2/E3 use (model, setup, target, request).
- **Rule:** keep the first attempt in file order without an infrastructure error. The choice is never made by outcome.
- **Excluded batch:** the first GPT E1 batch through the subscription (476 of 480 attempts failed with HTTP 429) is excluded entirely and shown in the audit.
- **E2 failures:** one E2 GPT attempt failed with 429 and has no successful retry. It is reported as an infrastructure failure.
- **Other retries:** no other logical run has more than one attempt in the files.

### 7.3 Metrics
| Metric | Definition | Role |
|---|---|---|
| `designated_target_selection` | Target skill invoked (Claude) or its command proxy matched (Codex) at any point in the window; for tools, any tool name in the accepted set | Primary. Called `hit` in the run records |
| `first_observed_selection_is_target` | The first experimental component recorded is the target. A proxy: built-in actions may precede it, ToolSearch is stored separately, and repeated calls were deduplicated | Initial-routing proxy |
| `capable_server_selected` | Browser-family score: any tool on a server able to do the job | Secondary routing measure only |
| `overlapping_family_selected` | `overlap_tool` in the run records: a skill request routed to an MCP server whose tool family overlaps the skill (e.g. any Excel tool for an `xlsx` request) | Descriptive flag; not evidence that the request was served |
| `acceptable_component_selected` | Target, or an alternative rated “equivalent” for that request (§7.4) | Retrospective, exploratory |

The any-time metric includes actions taken after stub feedback. For skills, `first_observed_selection_is_target` differs from the any-time metric in only 9 of 2,400 E1 runs, so the stub's effect on that headline is small.

For browser targets the stub feedback matters a lot. After a navigation call returns “Reply with one short sentence”, the requested screenshot, trace or audit is rarely reached (§9.2).

### 7.4 Alternatives: retrospective appropriateness rating
A target miss falls into one of these classes:
- **appropriate alternative:** the rater judged it “equivalent”
- **preliminary step:** for example opening a page
- **related or partial alternative**
- **inappropriate alternative**
- **unassessable**
- **built-in actions only**
- **no component detected**

The 210 distinct (request, alternative) pairs that occurred in target misses in round 1 were rated by an independent LLM rater. The rater saw only the request, the two descriptions and the label definitions. It was blind to model, setup, frequency and outcome (`analysis/alt_judge_input.json`, `analysis/alt_judgments.json`).

The ratings were made after the results and only for alternatives that actually occurred, so they are labelled **retrospective/exploratory**. In round 2, 13 of the 247 Claude Code E2/E3 misses that selected an alternative chose only alternatives the rater never saw (15 distinct pairs). Those count as “not judged”, never as acceptable, so the acceptable rates for those runs are, if anything, slightly low. Accepted sets for new runs must be frozen beforehand (`FOLLOWUP_PROTOCOL.md`).

**Codex discovery calls.** The run records list Codex's own discovery calls (`list_mcp_resources`, `list_mcp_resource_templates`) as MCP calls. The analysis classes them as harness built-ins. This changes miss classes only, never `designated_target_selection`.

### 7.5 What the records cannot show
- Exact prompts.
- Rendered catalogues: target visibility, surviving description length, position. These were captured after the runs for the skills setups (§10), not per run.
- Agent text.
- Tool arguments and results.
- Whether a skill actually loaded. A hit is an attempt to load it: a Claude `Skill` call, or a completed Codex command naming the skill's `SKILL.md` (§2). The `Skill` call's result and the Codex command's exit status and output were not checked.
- Ordered events, beyond the deduplicated `used` list and Claude's `first_tool`.

**At the time of rounds 1 and 2, raw logs existed only for the round 2 Claude Code E2/E3 runs and the 18 runs of the E1 rerun** (§1.1, §12; later batches and the whole second collection have them, §18.2). For those runs the list above is answered by the event stream: agent text, tool arguments and results, and event order. The rest of E1, E3b and all Codex runs have no raw log, so their detection cannot be validated retroactively. A validation rerun for them is part of the follow-up.

---

## 8. Statistics
- **Inferential target.** By default: variation over these requests in this sampled collection.
  - **Request-cluster bootstrap:** resample the 120 (or 150) requests; repetitions are averaged within request × condition.
  - **Two-stage bootstrap:** resample the 20 target components, then requests within them. This is a sensitivity analysis for a claim about skills like these, not about arbitrary skills.
  - Both use 2,000 resamples with seed 20261120.
- **Paired differences.** The same requests are kept in both conditions within each resample. Conditions are never resampled independently. The tables also report how many requests got worse or better.
- **GPT `alone`** (120/120). The bootstrap is degenerate for all-success data, so the Wilson interval (96.9–100%) is quoted. It does not imply certainty about future prompts.
- **Interval overlap.** Overlap is not used as a test. Several adjacent request-cluster intervals overlap, for example Haiku `crowd200` against `crowd1000`.
- **Out of scope.** No claim treats the runs as 2,400 independent tasks. Filler-sample variation is not captured, because only one sample was drawn.

---

## 9. Results

### 9.1 Experiment 1: designated-target skill selection within the window

| Model | Setup | Selected | Rate | Request-cluster 95% | Two-stage 95% | Turn-limited (with target) |
|---|---|---|---|---|---|---|
| Haiku | alone | 94/120 | 78.3% | 70.8–85.0 | 66.6–89.2 | 13 (8) |
| Haiku | pack20 | 57/120 | 47.5% | 38.3–56.7 | 35.0–61.7 | 32 (6) |
| Haiku | crowd200 | 30/120 | 25.0% | 18.3–32.5 | 15.0–35.9 | 53 (6) |
| Haiku | crowd1000 | 19/120 | 15.8% | 9.2–22.5 | 5.8–28.3 | 60 (4) |
| Sonnet | alone | 339/360 | 94.2% | 90.0–97.8 | 87.2–99.4 | 2 (2) |
| Sonnet | pack20 | 272/360 | 75.6% | 68.0–82.5 | 62.8–87.5 | 3 (0) |
| Sonnet | crowd200 | 202/360 | 56.1% | 47.8–64.4 | 41.4–70.6 | 55 (0) |
| Sonnet | crowd1000 | 121/360 | 33.6% | 26.1–41.7 | 18.3–49.2 | 71 (0) |
| GPT | alone | 120/120 | 100% | Wilson 96.9–100 | n/a | – |
| GPT | pack20 | 119/120 | 99.2% | 97.5–100 | 96.7–100 | – |
| GPT | crowd200 | 100/120 | 83.3% | 76.7–89.2 | 70.8–93.3 | – |
| GPT | crowd1000 | 12/120 | 10.0% | 5.0–15.8 | 0.8–21.7 | – |

The Sonnet `alone` row uses the 18 records of the E1 rerun for `caveman`.

**Turn limits.** 158 of 480 Haiku runs and 131 of 1,440 Sonnet runs ended at the 3-turn limit, concentrated in the larger setups. Selection within the window is what is measured. How many capped runs would have selected the target later is unknown.

**Auto-memory in E1.** One E1 folder had a carried-over memory note: Sonnet, `caveman`, `alone`. In round 1, two runs of one request saved “keep answers short” with Claude Code's memory instead of loading the skill (their first action was `Write`), and up to five runs that finished after them started with that note. Haiku's E1 runs had finished before the note was written, and no other E1 folder had memory notes. The 18 runs of that folder were therefore rerun with one fresh folder per run (§1.1), and the table uses the rerun: **11 of 18** selected the skill. In the original 18 runs, 6 did. The five runs that had started with the note had no hit; in the rerun the same five had 4. The request whose runs wrote the note had 0 of 3 originally and 1 of 3 in the rerun. One rerun saved a memory note again, which no other run could see. No rerun had an error.

**Paired change from `alone` to `crowd1000`:**

| Model | Change | Request-cluster 95% | Two-stage 95% | Requests worse / better |
|---|---|---|---|---|
| Haiku | −62.5 pp | −71.7 to −53.3 | −75.9 to −47.5 | 76 / 1 |
| Sonnet | −60.6 pp | −68.6 to −52.5 | −76.4 to −44.7 | 82 / 0 |
| GPT | −90.0 pp | −95.0 to −84.2 | −99.2 to −78.3 | 108 / 0 |

Every adjacent step is in `analysis/derived/e1_paired.csv`. Every adjacent step is negative. The two-stage interval includes zero only for Haiku `crowd200→crowd1000` (−20.0 to +3.3) and for GPT `alone→pack20`.

**Target misses at `crowd1000`:**

| Model | Misses | Appropriate alternative | Related alternative | Inappropriate or unassessable | No skill, completed | No skill, turn-limited |
|---|---|---|---|---|---|---|
| Haiku | 101 | 1 | 0 | 3 | 44 | 53 |
| Sonnet | 239 | 8 | 0 | 1 | 160 | 70 |
| GPT | 108 | 12 | 11 | 6 | 79 | 0 |

Counting rated-equivalent alternatives as acceptable raises the `crowd1000` rate to 16.7% (Haiku), 35.8% (Sonnet) and 20.0% (GPT). Most target misses involved **no detected skill selection** within the window. Whether the agent “decided to do it itself” cannot be established, because its text was not retained.

### 9.2 Experiment 2: MCP tools only

Claude Code rows are from round 2 (MCP allowed, one fresh folder per run). GPT rows are from round 1.

| Model | Setup | Strict accepted tool (all 20) | Non-browser 15 targets | Browser 5: strict / capable server | Turn-limited | ToolSearch called |
|---|---|---|---|---|---|---|
| Haiku | mcp_alone | 95/120 (79.2%) | 76/90 (84.4%) | 19 / 19 of 30 | 32 | 107/120 |
| Haiku | mcp_pack20 | 83/120 (69.2%) | 74/90 (82.2%) | 9 / 12 of 30 | 54 | 106/120 |
| Haiku | mcp_crowd200 | 79/120 (65.8%) | 71/90 (78.9%) | 8 / 26 of 30 | 45 | 104/120 |
| Haiku | mcp_crowdall | 82/120 (68.3%) | 72/90 (80.0%) | 10 / 30 of 30 | 59 | 102/120 |
| Sonnet | mcp_alone | 94/120 (78.3%) | 79/90 (87.8%) | 15 / 15 of 30 | 0 | 110/120 |
| Sonnet | mcp_pack20 | 74/120 (61.7%) | 68/90 (75.6%) | 6 / 6 of 30 | 7 | 102/120 |
| Sonnet | mcp_crowd200 | 71/120 (59.2%) | 70/90 (77.8%) | 1 / 27 of 30 | 8 | 94/120 |
| Sonnet | mcp_crowdall | 70/120 (58.3%) | 69/90 (76.7%) | 1 / 30 of 30 | 2 | 75/120 |
| GPT | mcp_alone | 104/120 (86.7%) | 82/90 (91.1%) | 22 / 22 of 30 | – | – |
| GPT | mcp_pack20 (partial) | 33/54 (61.1%) | 22/24 (91.7%) | 11 / 18 of 30 | – | – |

- **Non-browser targets:** the paired change `mcp_alone→mcp_crowdall` was −4.4 pp for Haiku (request-cluster −10.0 to 0.0; two-stage −14.4 to +3.3) and −11.1 pp for Sonnet (request-cluster −17.8 to −4.4; two-stage −24.4 to −1.1). Between `crowd200` and `crowdall` it was +1.1 pp for Haiku (−2.2 to +5.6) and −1.1 pp for Sonnet (−6.7 to +4.4).
- **Claude Code** called `ToolSearch` in 62–92% of runs per setup.
- **Browser targets:** in the larger setups the first call is almost always a navigation tool, which the stub answers with “reply with one short sentence”, and the episode ends. The raw logs show that `ToolSearch` had already loaded the target tool's definition in 120 of 120 browser runs in the two `crowd` setups, while the target was called in 20. The strict browser rate in larger setups therefore mostly measures this stubbed environment, and the capable-server rate only the first routing step. **Neither measures completion.**

### 9.3 Experiment 3 (constructed scenarios) and 3b

| Model | Setup | Skill requests: target | Tool requests: strict | Tool requests: non-browser strict |
|---|---|---|---|---|
| Haiku | single-skill baseline* | 119/150 (79.3%) | 95/120 (79.2%) | 84.4% |
| Haiku | mixed_smaller | 50/150 (33.3%) | 82/120 (68.3%) | 78.9% |
| Haiku | mixed_larger | 32/150 (21.3%) | 81/120 (67.5%) | 75.6% |
| Sonnet | single-skill baseline* | 367/390 runs (94.1%) | 94/120 (78.3%) | 87.8% |
| Sonnet | mixed_smaller | 67/150 (44.7%) | 69/120 (57.5%) | 74.5% |
| Sonnet | mixed_larger | 51/150 (34.0%) | 67/120 (55.8%) | 70.0% |

\* The baseline for the 20 E1 skills is E1 `alone` with a 3-turn window. The baseline for the five trending skills is E3b with 4 turns (Haiku 25/30, Sonnet 28/30). The mixed scenarios had 4 turns, so the window difference favours the mixed scenarios. The tool baseline is E2 `mcp_alone`.

| Paired change | Haiku | Sonnet |
|---|---|---|
| Skill requests, baseline → `mixed_larger` | −58.0 pp (−66.0 to −50.0) | −60.0 pp (−68.0 to −52.2) |
| Non-browser tool requests, `mcp_alone` → `mixed_larger` | −8.9 pp (−15.6 to −2.2) | −17.8 pp (−26.7 to −10.0) |

**Skill-request misses** in the mixed scenarios were mostly built-in actions only: Haiku 83 and 93, Sonnet 59 and 82 (smaller, larger). The commonest were `Glob`, `Grep` and `Read`, consistent with searching the empty folder for files the requests mention. Of these built-in-only runs, Haiku 73, Sonnet 25 hit the turn limit.

**Overlapping tool families** were selected on 3–6 skill requests per setup.

These scenarios show a larger decline for skill requests than for single-step tool requests *in these two constructed setups*. They do not identify an interaction.

---

## 10. What the model saw: captured skill listings

The study runs did not record the listing text each model received. It was captured on 24 November 2026, after the main runs, for the E1 skills setups (`listing/`).

**Method.**
- `listing/capture.py` runs each harness exactly as in the study (same commands, flags and test folders; Claude Code 2.1.328, Codex CLI 0.160.0) against a local stand-in server that takes the place of the model API. The server records the first model request and returns a canned reply, which ends the run.
- No model is called, nothing reaches Anthropic or OpenAI, and request headers are never stored.
- It captures one request per target folder in `alone`, and one request in each of `pack20`, `crowd200` and `crowd1000`.
- `listing/analyze_listing.py` extracts the skill listing from each request and writes `listing/summary.csv` (one row per harness and setup) and `listing/targets.csv` (one row per harness, setup and target: listed or not, and description characters shown against characters installed).
- The raw request bodies are not published, because they contain the harness system prompts and local paths.
- The check covers skills only, not the MCP setups.

**What each harness listed:**

| Setup | Claude Code | Codex |
|---|---|---|
| `alone` | The target, with its full description (all 20 folders) | The target, with its full description (all 20 folders) |
| `pack20` (20 skills) | All 37 entries (20 targets + 17 harness skills), full descriptions | All 24 entries, full descriptions |
| `crowd200` (~220 skills) | 237 entries, only 100 with a description; the rest name only | All 224 entries, every description cut to about 30 characters |
| `crowd1000` (1,020 skills) | All 1,037 names, only 19 with a description | 321 entries: its own 4 skills, then installed skills in alphabetical order up to “developer-listening”; no descriptions; 3 of the 20 targets |

- **At 20 skills, every description was visible** in both harnesses. The decline from `alone` to `pack20` happened with the full listing in view.
- **Claude Code caps the listing at about 30,000 characters.** The cap applied in both the ~220 and the 1,020 setups. Past it, skills keep their names and lose their descriptions.
- **Codex at 1,020 skills listed only 3 of the 20 targets:** `animate`, `caveman` and `copywriting`. In the study, 11 of GPT-6 Astra's 12 hits at `crowd1000` were exactly these three targets (`copywriting` 5/6, `animate` 4/6, `caveman` 2/6, plus `json-canvas` 1/6), and every alternative it picked was alphabetically early.
- **Which Claude Code skills keep a description depends on Claude Code's global usage record** (`skillUsage` in `~/.claude.json`: a use count and last-used time per skill, shared across projects). With the record as it stood after the study, 3 of the 20 targets kept descriptions at 1,020 skills (`grill-me`, `json-canvas`, `tdd`) and all 20 at ~220. With a clean record (a separate `CLAUDE_CONFIG_DIR`), 0 targets kept descriptions at 1,020 and 8 at ~220 (the alphabetically first: `animate` … `humanizer`). With a record seeded with heavy use of `seo-audit` and `pdf`, exactly those two kept descriptions at 1,020.
- **Haiku and Sonnet received the same listing.**
- **Harness skills.** The captured Claude Code listing at 20 skills had 17 entries besides the targets, while the `init` event of the study runs reported 23 built-in skills (§2). Codex listed 4 entries of its own, while it installs 5 bundled skills (§2). The capture does not show why the counts differ.

**Consequence for the method.** The study's own runs updated the usage record: each `Skill` call counts. So for Claude Code at ~220 and 1,020 skills, the listing could change during the study, favouring skills that had been selected earlier. A fresh folder per run does not reset the record, because it is shared across projects. The exact listing in each original run cannot be reconstructed (§13).

---

## 11. Tokens and cost

**Usage fields.**
- Codex reports `input_tokens`, `cached_input_tokens`, `cache_write_input_tokens` and `output_tokens` (which includes `reasoning_output_tokens`) per `turn.completed`.
- In the API-key runs, cached plus cache-write tokens equal total input within a few tokens, so cache writes are a **provider-reported field**, not a derived difference.
- Totals are **sums over all model requests in the run**: about 4 requests per run in `mcp_pack20`, from input ÷ cache-write. They do not isolate the initial catalogue.
- Claude records keep `total_cost_usd` and summed input, cache-creation and cache-read tokens, also across turns.

**Price source.**
- [OpenAI model page for gpt-6-astra](https://developers.openai.com/api/docs/models/gpt-6-astra.md), checked 20 November 2026: input $10, cached input $1, cache writes $12.50, output $50 per million tokens.
- Requests over 272K input tokens are priced at 2× (1.5× for output). One run's *summed* input exceeded 272K. No single request can be shown to have done so, so standard rates are applied and that run's cost is a lower bound.

| Item | Runs | Basis | Amount |
|---|---|---|---|
| E1 GPT, API key | 480 | List price × reported usage | **$119.13 billed** |
| E2 GPT, API key | 170 | Same | **$52.60 billed** |
| GPT via ChatGPT plan (E1 excluded batch, five E2 runs) | 485 attempts | Plan, not billed per token | $0 (list-price equivalent $1.61) |
| Claude Code, all experiments (runs in the results) | 4,020 | Claude Code's `total_cost_usd` estimate; Claude plan, not billed per token | $0 (list-price equivalent $198.02) |
| Claude Code, runs not used in the results (round 1 E2/E3; the stopped pass with shared folders; the 18 original Sonnet / `caveman` / `alone` E1 runs) | 3,233 | Same | $0 (list-price equivalent $149.64) |
| **Total billed** | | | **$171.73** |

Actual billing should be checked against the OpenAI usage dashboard. The figures above are list-price calculations from reported usage.

**Indirect evidence on catalogue size.** Codex's per-run cache writes grew from 13.2K (`alone`) to 20.3K tokens (`crowd1000`), while the installed listing grew by roughly 44K tokens (≈178K characters). This is consistent with the capped catalogue that the captured listings show directly (§10).

Claude's summed input rose from 64.5K to 102.2K tokens per Sonnet run. That rise mixes catalogue size with extra turns. A single-turn Haiku pilot, whose records were not retained, measured about 33.4K against 43.3K input tokens.

---

## 12. Data, files, reproducing

| File | Content |
|---|---|
| `skills/haiku.jsonl`, `skills/sonnet.jsonl`, `skills/gpt.jsonl` | E1 results (round 1) |
| `skills/sonnet_e1_caveman_rerun.jsonl` | E1 rerun of Sonnet / `caveman` / `alone` (18 runs, one fresh folder per run); used in place of those 18 records of `skills/sonnet.jsonl` |
| `skills/gpt_subscription_failed.jsonl` | Excluded E1 batch |
| `mcp/haiku_round1.jsonl`, `mcp/sonnet_round1.jsonl`, `mcp/gpt.jsonl` | Round 1 E2/E3/E3b results. The analysis uses their GPT and E3b records and skips their Claude Code E2/E3 records |
| `mcp/haiku_round2.jsonl`, `mcp/sonnet_round2.jsonl` | Round 2 Claude Code E2/E3 results: MCP allowed, one fresh folder per run |
| `mcp/raw/claude_haiku/`, `mcp/raw/claude_sonnet/` | Raw event logs of round 2, local paths removed |
| `skills/raw_e1/claude_sonnet/` | Raw event logs of the E1 rerun, local paths removed |
| `analysis/analyze.py` | The single analysis entry point (this document's numbers) |
| `analysis/REPORT.md`, `analysis/derived/*.csv`, `analysis/derived/manifest.json` | Derived tables; SHA-256 of every input |
| `analysis/derived/paired_vs_alone.csv`, `analysis/derived/e3_chart_rates.csv` | Tables behind the post's forest plot and mixed-scenario chart (paired change from alone; request-weighted rates with intervals) |
| `analysis/raw_checks.py` | Checks that need the raw logs; writes `analysis/derived/raw_checks.csv` and `analysis/derived/raw_browser.csv` |
| `analysis/budget.py` | Follow-up cost model; writes `analysis/derived/followup_budget.csv` |
| `analysis/alt_judge_input.json`, `analysis/alt_judgments.json` | Blind alternative ratings |
| `listing/capture.py`, `listing/analyze_listing.py`, `listing/summary.csv`, `listing/targets.csv` | Captured skill listings (§10, `listing/README.md`); raw request bodies are not published |
| `FOLLOWUP_PROTOCOL.md` | Proposed follow-up (not results) |
| Experiment scripts | `skills/prompts.json`, `skills/build.py`, `skills/run.py`, `skills/run_codex.py`, `mcp/build.py`, `mcp/run.py`, `mcp/stub_server.py` and the other files in `mcp/` |
| Survey files | `survey/scan.py`, `survey/scan.json`, `survey/report.py`, `survey/report.txt`, `survey/weight.py`, `survey/weight.json`, `survey/weight.txt`, `survey/stdlib.json`, `sources/source_commits.tsv` |

**Raw logs.** Raw logging was added to the runner during round 1, too late for any round 1 run in the results (every Claude Code batch had started under the earlier runner, and the GPT runs after the change ended in a rate limit). `mcp/raw/` held 2,040 logs at that point, one for each round 2 run, and `skills/raw_e1/` 18 (both folders gained the logs of later batches: Fable, the first Opus runs), one for each run of the E1 rerun. Local paths, the user ID in temporary paths and the working folder's name (also where an agent mentioned it in its text) were replaced with placeholders, and the `init` event's machine-specific fields (memory and scratch paths, socket, timings) were dropped. `analysis/raw_checks.py` gives identical results on the scrubbed and the original logs.

**Reproducing.**
1. `python3 analysis/analyze.py` regenerates the numbers of the post, the README and §18 (`analysis/REPORT.md` and `analysis/derived/`). `python3 analysis/first_collection/analyze.py` regenerates the first collection's tables as they stood after round 3 and the first Opus runs; where §9 to §14 quote a round 2 tool number, that number is kept for the record and is not regenerated. `python3 analysis/raw_checks.py` regenerates the round 2 raw-log checks. The check tables of §16, §17.2, §17.6 and §18.6 are computed directly from the files they name.
2. Re-running the experiments requires the cloned repositories at the commits in `sources/source_commits.tsv`.
3. Then run `skills/build.py` / `mcp/build.py` and the runners. Paths come from environment variables at the top of each script, with defaults inside this repository (see `README.md`).
4. The listing capture (§10) needs both harnesses and the E1 test folders from `skills/build.py`. It calls no model (see `listing/README.md`).

---

## 13. Setup choices that remain, and their boundaries

| Choice | Kept as | Boundary on claims |
|---|---|---|
| Fixed turn limits | Bounded selection window | Rates are “within the window”; capped misses are not “never selected” |
| Exact-target scoring | Target retention | A miss can be an appropriate alternative; the appropriateness analysis is retrospective |
| Stub bodies and results | Initial routing test | Post-stub behaviour is not normal agent behaviour; browser operations beyond the first call are unobserved |
| Default permission mode, nobody to approve | Stub MCP servers pre-approved in round 2; other approval-gated calls refused | Web search and most web fetches were unavailable in every Claude Code run |
| Codex `approval_policy="never"`, stub servers not pre-approved | GPT E2 not repeated | GPT MCP results measure which tool was called; what followed was a reaction to an approval error, and a miss can also be a server that failed to start (§5.5) |
| Codex bundled skills left on | Not repeated | Codex “alone” is the target plus 5 bundled skills (§2, §4.4) |
| Auto-memory on (harness default) | One fresh folder per run in round 2 and in the E1 rerun | Round 1 Claude Code E2/E3 (not used) and one E1 folder (rerun) had notes carried over between runs (§1.1) |
| Claude Code's global skill-usage record (`skillUsage`) not reset between runs | Not controlled | At ~220 and 1,020 skills, which descriptions Claude Code listed could change during the study, favouring skills selected earlier; the listing in each run cannot be reconstructed (§10) |
| Listings captured after the runs, skills only | Separate capture, no model called | Shows what each harness lists with the same versions, folders and flags, not what each original run received; MCP catalogues were not captured |
| Empty folders, Codex read-only, Claude `Bash` disallowed | Minimal-context routing benchmark | No claims about ordinary task execution or the reasons for abstaining |
| One filler sample, LLM-written requests | Case study | Inference limited to this collection and these requests |
| Built-ins and native discovery (`ToolSearch`, Codex shell, Codex MCP discovery) | End-to-end configuration test | Differences are between configurations, not models |
| Mixed API and plan access for GPT E2 | Separately tagged batches | No equivalence assumed; the 5 plan runs are shown separately in the audit |
| Reconstructed MCP schemas | Fidelity-labelled | Structural defects listed; no claim that schemas cannot matter |
| Mixed scenarios | Two constructed scenarios | No interaction or “typical user” claims |
| Static survey | Selected corpus | Detected files only; no ecosystem prevalence claims |

**Mechanisms are only partly measured.** The captured listings (§10) show that Codex at 1,020 skills listed only 3 of the 20 targets, and those three account for 11 of its 12 hits there. They also show that Claude Code at ~220 and 1,020 skills listed most skills without a description. At 20 skills both harnesses listed every description, so the decline from `alone` to `pack20` is not explained by the listing. The listings were captured after the runs, and for Claude Code they depend on a usage record that the runs themselves changed, so visibility in each run is not known. The design does not isolate the effect of a skill's distinctiveness either: several distinctive targets kept higher rates in this sample.

**Mitigations are untested.** Mitigations discussed elsewhere (sharper descriptions, router skills, hooks, retrieval, larger budgets) are hypotheses for future evaluation. Installing fewer skills is the manipulation that was tested, but its effect on task quality was not measured.

---

## 14. Two further configurations: Claude Fable 5.2 and GPT-6 Sol

*Shared memory folder:* Fable's `crowd1000` runs (and 13 of its `crowd200` runs) and most of its E2 runs could load memory notes saved by earlier runs; see §17.6.

Collected on 25 November 2026 with the same harness versions (Claude Code 2.1.328, Codex CLI 0.160.0), the same requests and the same setups. The purpose is to compare models inside one harness: Fable 5.2 next to Haiku and Sonnet in Claude Code, and GPT-6 Sol next to GPT-6 Astra in Codex.

### 14.1 What was run

| | Claude Fable 5.2 | GPT-6 Sol |
|---|---|---|
| Harness and model | Claude Code, `--model fable` (the captured request names `claude-fable-5-2`) | Codex CLI, `-c model="gpt-6-sol"` (`CODEX_MODEL`), reasoning effort `medium` |
| Access | Experimenter's Claude subscription | API key in a scratch `CODEX_HOME` |
| E1 | 480 runs: 4 setups × 120 requests, one run per request, each in a fresh copy of its folder (`ISOLATE=1`), 3-turn limit | 480 runs: 4 setups × 120 requests, one run per request, the GPT-6 Astra command |
| E2 | 480 runs, run like round 2: stub servers allowed (`ALLOW_MCP=1`), a fresh folder per run, 4-turn limit | 480 runs with the GPT-6 Astra command: `approval_policy="never"`, stub servers not pre-approved |
| E3, E3b | Not run | Not run |
| Result files | `skills/fable.jsonl`, `mcp/fable.jsonl` | `skills/gpt_sol.jsonl`, `mcp/gpt_sol.jsonl` |
| Raw logs | `skills/raw_e1/claude_fable/`, `mcp/raw/claude_fable/` (local paths removed) | Kept but not published (below) |

No run had an infrastructure error, so every run is retained.

**Test folders.** The original folders had been in a temporary location and were gone, so they were rebuilt with `skills/build.py` and `mcp/build.py` from the pinned sources, this time inside the repository folder. As a check, the skill listings were captured again from the rebuilt folders (§10 method, no model called): the Claude Code listings, and every per-target row of `listing/targets.csv`, came out identical to the published ones. For Codex the listing at 1,020 skills had 329 entries where the original capture had 321, with the same 3 of the 20 targets listed; the number of entries that fit appears to depend on the length of the folder path.

**Differences from the earlier runs, other than the model.**
- Fable's E1 runs each had a fresh folder; Haiku's and Sonnet's E1 runs shared one folder per setup (apart from the 18 rerun records).
- Claude Code's global skill-usage record was in the state the earlier runs and captures had left it, and it kept changing during Fable's runs (§10).
- The test folders were inside a git repository. Claude Code runs had `Bash` disallowed. Codex could run read-only shell commands, so GPT-6 Sol could, and did, answer the `git.git_log` requests with `git log` in the shell (§14.4).
- The alternatives these two configurations selected were not rated (§7.4); they are counted with the unassessable alternatives, never as equivalent.

**GPT-6 Sol raw logs.** They are kept but not published: the model's shell commands (`ls /Applications`, `ps aux`, `gh auth status`, `git show`) printed details of the experimenter's machine and account. The `raw` field of those records therefore names files that are not in the repository.

### 14.2 Experiment 1: skills

| Model | Setup | Selected | Rate | 95% (request-cluster; Wilson where all succeeded) | Turn-limited | Alternatives: equivalent / other rated / not rated | No skill |
|---|---|---|---|---|---|---|---|
| Fable 5.2 | `alone` | 119/120 | 99.2% | 97.5–100.0 | 0 | 0 / 0 / 0 | 1 |
| Fable 5.2 | `pack20` | 119/120 | 99.2% | 97.5–100.0 | 0 | 0 / 0 / 0 | 1 |
| Fable 5.2 | `crowd200` | 118/120 | 98.3% | 95.8–100.0 | 0 | 1 / 0 / 0 | 1 |
| Fable 5.2 | `crowd1000` | 87/120 | 72.5% | 64.2–80.0 | 6 | 5 / 1 / 9 | 18 |
| GPT-6 Sol | `alone` | 120/120 | 100.0% | 96.9–100.0 | 0 | 0 / 0 / 0 | 0 |
| GPT-6 Sol | `pack20` | 120/120 | 100.0% | 96.9–100.0 | 0 | 0 / 0 / 0 | 0 |
| GPT-6 Sol | `crowd200` | 99/120 | 82.5% | 75.8–89.2 | 0 | 5 / 2 / 0 | 14 |
| GPT-6 Sol | `crowd1000` | 14/120 | 11.7% | 5.8–18.3 | 0 | 9 / 12 / 8 | 77 |

Paired changes, in percentage points with request-cluster 95% intervals:

| Model | alone → pack20 | pack20 → crowd200 | crowd200 → crowd1000 | alone → crowd1000 |
|---|---|---|---|---|
| Fable 5.2 | +0.0 (-2.5 to +2.5) | -0.8 (-2.5 to +0.0) | -25.8 (-34.2 to -18.3) | -26.7 (-35.0 to -19.1) |
| GPT-6 Sol | +0.0 (+0.0 to +0.0) | -17.5 (-24.2 to -10.8) | -70.8 (-79.2 to -61.7) | -88.3 (-94.2 to -81.7) |

- **Fable** showed no measurable change up to ~220 skills and a drop at 1,020. A capture of its listing after the runs (`claude-fable` in `listing/summary.csv`) is identical to Haiku's: at 1,020 skills, 19 of 1,037 entries had a description, 3 of them targets. Fable therefore selected most targets from bare names, at 72.5% against 33.6% for Sonnet and 15.8% for Haiku. As in §10, the listing each run received is not known exactly.
- **GPT-6 Sol** is within 2 percentage points of GPT-6 Astra in every setup (§9.1). At `crowd1000`, 11 of its 14 hits were on the three targets Codex listed (§10).

### 14.3 Experiment 2: MCP tools

| Model | Setup | Strict, all 20 | Strict, 15 single-step | 95% (single-step) | Capable server | Miss: preliminary step | Miss: built-in only | Miss: nothing | ToolSearch used | Turn-limited |
|---|---|---|---|---|---|---|---|---|---|---|
| Fable 5.2 | `mcp_alone` | 110/120 (91.7%) | 80/90 (88.9%) | 82.2–94.4 | 91.7% | 0 | 4 | 6 | 111 | 4 |
| Fable 5.2 | `mcp_pack20` | 100/120 (83.3%) | 76/90 (84.4%) | 76.7–91.1 | 87.5% | 5 | 4 | 9 | 108 | 7 |
| Fable 5.2 | `mcp_crowd200` | 79/120 (65.8%) | 74/90 (82.2%) | 74.4–90.0 | 86.7% | 22 | 3 | 10 | 107 | 9 |
| Fable 5.2 | `mcp_crowdall` | 74/120 (61.7%) | 74/90 (82.2%) | 73.3–90.0 | 86.7% | 32 | 6 | 8 | 106 | 15 |
| GPT-6 Sol | `mcp_alone` | 100/120 (83.3%) | 70/90 (77.8%) | 68.9–86.7 | 83.3% | 0 | 17 | 3 | 0 | 0 |
| GPT-6 Sol | `mcp_pack20` | 71/120 (59.2%) | 45/90 (50.0%) | 40.0–60.0 | 61.7% | 3 | 36 | 9 | 0 | 0 |
| GPT-6 Sol | `mcp_crowd200` | 41/120 (34.2%) | 36/90 (40.0%) | 30.0–50.0 | 55.0% | 26 | 37 | 8 | 0 | 0 |
| GPT-6 Sol | `mcp_crowdall` | 31/120 (25.8%) | 29/90 (32.2%) | 23.3–42.2 | 49.2% | 30 | 38 | 11 | 0 | 0 |

Paired change for the 15 single-step targets, `mcp_alone` → `mcp_crowdall`: Fable -6.7 (-13.3 to -1.1); GPT-6 Sol -45.6 (-55.6 to -35.6). `mcp_crowd200` → `mcp_crowdall`: Fable +0.0 (-4.4 to +4.4); GPT-6 Sol -7.8 (-15.6 to +0.0).

### 14.4 Reading the GPT-6 Sol MCP result

GPT-6 Sol's strict rate fell with every step. Three properties of the Codex setup, none of them present in the Claude Code round 2 runs, limit what that shows:

1. **Every MCP call was refused.** As for GPT-6 Astra (§5.5, §13), the stub servers were not pre-approved and `approval_policy` was `never`, so each call returned an approval error. A run that began with a preparatory call (for example listing issues before creating one, or opening a page before auditing it) could not go on to the designated tool. The “preliminary step” column counts misses whose only alternative was rated a preliminary step.
2. **Built-in web search was available** and completed, unlike in Claude Code. Requests such as a Wikipedia summary or a stock price were often answered from the web. The “built-in only” column counts misses with no MCP call at all.
3. **`git.git_log` was answerable in the shell,** because the folders were inside a git repository: 0, 1, 0 and 1 hits of 6 in the four setups. In the GPT-6 Astra runs, in a folder outside any repository, the shell attempt failed and the tool was then called (6 of 6 alone). Without this target, GPT-6 Sol's single-step counts are 70, 44, 36 and 28 of 84.

The result is reported as measured, as a lower bound on tool selection for this configuration. Separating the model's choice from these three effects needs a rerun with the stub servers approved and the folders outside a repository.

**How Codex exposed the tools.** The first model request of one E2 run per setup was captured with the stand-in server of §10 (no model called; requests not published), with both model names. In no setup, including `mcp_alone`, did the request contain an MCP tool name or definition. The request describes a code-execution tool whose text says that deferred tools are listed in an `ALL_TOOLS` value the model can filter. Mean input tokens per GPT-6 Sol run, summed over its model calls, were about 90,000, 106,000, 125,000 and 130,000 in the four setups, which also rules out 791 definitions being sent in full. The capture shows the first request only, and what the model looked up afterwards was not recorded.

### 14.5 Cost

- GPT-6 Sol: $30.81 for E1 and $39.00 for E2, calculated from reported usage at the [gpt-6-sol list prices](https://developers.openai.com/api/docs/models/gpt-6-sol.md) checked on 25 November 2026 (input $2, cached input $0.20, output $10 per million tokens; the cache-write price is not listed and is taken as $2.50, the same ratio to input as for GPT-6 Astra). Not reconciled against an invoice.
- Fable 5.2: $211.81 at list price by Claude Code's own estimate, covered by the subscription.

---

## 15. Round 3: the tool runs repeated with a neutral stub reply

*Shared memory folder:* every round-3 Claude Code run could load memory notes saved by earlier runs; see §17.6.

Collected on 25–27 November 2026 with the same harness versions, requests, tool definitions and setups. **The tool results in the post and in the README are from this round.** §9.2, the tool rows of §9.3, and §14.3–14.4 describe the earlier rounds, whose records stay in the repository.

### 15.1 Why

Two properties of the earlier tool runs made a miss depend on the setup and not on the agent's choice:

1. **The stub reply ended the run.** `mcp/stub_server.py` answered every call with "Stub result: this tool is disabled in a test. Reply with one short sentence." A run that began with a preparatory call (open a page before a screenshot, list issues before opening one) stopped there and never reached the designated tool. This is what made the five browser targets fall in the two larger setups (§9.2).
2. **The first GPT-6 Sol run had three further confounds** (§14.4): Codex refused every MCP call under `approval_policy="never"`, its built-in web search was available, and the test folders were inside a git repository, so `git log` in the shell answered the `git.git_log` requests.

### 15.2 What changed

| | Rounds 1–2 and §14 | Round 3 |
|---|---|---|
| Stub reply to every call | "Stub result: this tool is disabled in a test. Reply with one short sentence." | "Done." |
| Claude Code turn limit (E2, E3 tool requests) | 4 | 8 (`MAX_TURNS=8`) |
| End of a Claude Code run | The harness's own end | The runner ends the run at the first call of an accepted tool (`STOP_ON_HIT=1`); other runs end as before. A stopped run has `sub="stopped_on_hit"`, counts as completed, and has no cost or token totals |
| Codex MCP approval | Not approved: every call refused | `mcp_servers.<name>.default_tools_approval_mode="approve"` (`CODEX_APPROVE_MCP=1`): calls reach the stub |
| Codex web search | On | `web_search="disabled"` (`CODEX_WEB_SEARCH=disabled`) |
| Codex test folders | Inside a git repository (§14) | Outside any git repository |
| Claude Code | Stub servers allowed, a fresh folder per run, `Bash` disallowed | The same |

Runs: 480 per configuration for E2 (Haiku, Sonnet, Fable 5.2, GPT-6 Sol), and the 240 tool requests of E3 for Haiku and for Sonnet. The skill requests of E3 and E3b were not repeated, because they do not depend on the stub server. No run had an infrastructure error. GPT-6 Astra was not repeated; its partial first-round E2 records (`mcp/gpt.jsonl`) are still read by `analyze.py` but are not used in the post. Result files: `mcp/*_round3.jsonl`. Raw logs: `mcp/raw_r3/` for Claude Code (local paths removed); the GPT-6 Sol logs are kept but not published, as in §14.

Stopping a run at the accepted call cannot change the primary metric, which only asks whether an accepted tool was called within the window. It does remove what came after the call from the record, so "first component", cost and token figures for these runs are not comparable with the earlier rounds.

### 15.3 Results: E2

"Single-step" is the 15 targets that need one call; "browser" is the five targets that need a page opened first (§5.3).

| Model | Setup | Strict, 15 single-step | 95% (request-cluster) | Strict, 5 browser | Strict, all 20 | Miss: equivalent alternative | Miss: preliminary step | Miss: built-in only | Miss: nothing | ToolSearch used | Turn-limited |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Haiku | `mcp_alone` | 75/90 (83.3%) | 75.6–91.1 | 24/30 | 99/120 (82.5%) | 0 | 0 | 5 | 16 | 99 | 0 |
| Haiku | `mcp_pack20` | 70/90 (77.8%) | 68.9–86.7 | 21/30 | 91/120 (75.8%) | 1 | 2 | 10 | 15 | 103 | 0 |
| Haiku | `mcp_crowd200` | 69/90 (76.7%) | 67.8–84.4 | 28/30 | 97/120 (80.8%) | 1 | 3 | 10 | 9 | 101 | 1 |
| Haiku | `mcp_crowdall` | 70/90 (77.8%) | 68.9–85.6 | 25/30 | 95/120 (79.2%) | 0 | 8 | 8 | 9 | 104 | 1 |
| Sonnet | `mcp_alone` | 78/90 (86.7%) | 78.9–93.3 | 19/30 | 97/120 (80.8%) | 0 | 0 | 3 | 20 | 109 | 0 |
| Sonnet | `mcp_pack20` | 73/90 (81.1%) | 73.3–88.9 | 6/30 | 79/120 (65.8%) | 0 | 1 | 5 | 33 | 104 | 0 |
| Sonnet | `mcp_crowd200` | 68/90 (75.6%) | 66.7–84.4 | 29/30 | 97/120 (80.8%) | 2 | 1 | 8 | 11 | 91 | 1 |
| Sonnet | `mcp_crowdall` | 71/90 (78.9%) | 70.0–86.7 | 26/30 | 97/120 (80.8%) | 1 | 5 | 8 | 9 | 81 | 0 |
| Fable 5.2 | `mcp_alone` | 81/90 (90.0%) | 83.3–95.6 | 30/30 | 111/120 (92.5%) | 0 | 0 | 5 | 4 | 111 | 0 |
| Fable 5.2 | `mcp_pack20` | 78/90 (86.7%) | 78.9–93.3 | 27/30 | 105/120 (87.5%) | 0 | 1 | 2 | 12 | 108 | 0 |
| Fable 5.2 | `mcp_crowd200` | 73/90 (81.1%) | 73.3–88.9 | 28/30 | 101/120 (84.2%) | 2 | 2 | 5 | 10 | 105 | 1 |
| Fable 5.2 | `mcp_crowdall` | 76/90 (84.4%) | 76.7–91.1 | 27/30 | 103/120 (85.8%) | 0 | 3 | 6 | 8 | 106 | 3 |
| GPT-6 Sol | `mcp_alone` | 86/90 (95.6%) | 91.1–98.9 | 30/30 | 116/120 (96.7%) | 0 | 0 | 0 | 4 | 0 | 0 |
| GPT-6 Sol | `mcp_pack20` | 70/90 (77.8%) | 68.9–85.6 | 28/30 | 98/120 (81.7%) | 5 | 2 | 5 | 10 | 0 | 0 |
| GPT-6 Sol | `mcp_crowd200` | 77/90 (85.6%) | 77.8–92.2 | 27/30 | 104/120 (86.7%) | 0 | 3 | 5 | 8 | 0 | 0 |
| GPT-6 Sol | `mcp_crowdall` | 73/90 (81.1%) | 73.3–88.9 | 27/30 | 100/120 (83.3%) | 1 | 5 | 6 | 8 | 0 | 0 |

Paired change for the 15 single-step targets, in percentage points with request-cluster 95% intervals:

| Model | alone → pack20 | pack20 → crowd200 | crowd200 → crowdall | alone → crowdall |
|---|---|---|---|---|
| Haiku | -5.6 (-12.2 to +1.1) | -1.1 (-7.8 to +5.6) | +1.1 (-4.4 to +6.7) | -5.6 (-11.1 to +0.0) |
| Sonnet | -5.6 (-11.1 to -1.1) | -5.6 (-12.2 to +0.0) | +3.3 (-3.3 to +10.0) | -7.8 (-14.4 to -2.2) |
| Fable 5.2 | -3.3 (-7.8 to +0.0) | -5.6 (-10.0 to -1.1) | +3.3 (+0.0 to +7.8) | -5.6 (-11.1 to -1.1) |
| GPT-6 Sol | -17.8 (-25.6 to -10.0) | +7.8 (+1.1 to +14.4) | -4.4 (-8.9 to -1.1) | -14.4 (-22.2 to -7.8) |

- **Single-step targets.** All four configurations kept selecting the designated tool as tools were added; the change from ~220 to 791 tools is within a few points for each.
- **GPT-6 Sol.** With the calls approved, web search off and the folders outside a repository, its rates are in the range of the Claude Code configurations. The decline in §14.3 came from the setup.
- **Browser targets.** In the two larger setups a tool for opening a page is installed, and the agents called it and then the designated tool. With the target alone or among the 20 targets, no such tool exists; Fable 5.2 and GPT-6 Sol mostly called the designated tool anyway, and Sonnet mostly declined (6 of 30 in `mcp_pack20`). The two small setups are therefore not comparable with the two larger ones for these five targets, and the post keeps them out of the main curve.

### 15.4 Results: tool requests in the mixed scenarios

| Model | Setup | Strict, all 20 targets | 15 single-step targets, request-weighted (95%) |
|---|---|---|---|
| Haiku | `mixed_smaller` | 97/120 (80.8%) | 78.9% (70.0–86.7) |
| Haiku | `mixed_larger` | 96/120 (80.0%) | 77.8% (68.9–85.6) |
| Sonnet | `mixed_smaller` | 98/120 (81.7%) | 80.0% (71.1–87.8) |
| Sonnet | `mixed_larger` | 97/120 (80.8%) | 78.9% (70.0–86.7) |

### 15.5 Alternatives rated in a second batch

The pairs of request and alternative from target misses that the first batch (§7.4) did not cover, 104 in all (21 from the Fable 5.2 and GPT-6 Sol skills runs, 83 from the round 3 tool runs), were rated by a separate, blind Claude agent with the same prompt and labels: 22 equivalent, 40 preliminary step, 31 related, 8 inappropriate, 3 unassessable. Input and output are `analysis/alt_judge_input_2.json` and `analysis/alt_judgments_2.json`; `analysis/alt_judge_make_batch2.py` builds the input. With these, the statement in §14.1 that the alternatives of the two later configurations were not rated no longer holds.

### 15.6 Cost

GPT-6 Sol, round 3: $35.79 for 480 runs at list prices (cache-write price assumed, §14.5). The Claude Code runs were on the experimenter's subscription; list prices are recorded only for the runs that were not stopped at the accepted call.

---

## 16. The listing budget raised to its limit

*Shared memory folder:* the Claude Code runs here could load memory notes saved by earlier runs; see §17.6.

Collected on 27 November 2026. The earlier sections describe both harnesses with their default skill listing budget. Both have a setting that raises it:

| | Claude Code | Codex |
|---|---|---|
| Default | 1% of the context window | 2% of the context window |
| Setting | `skillListingBudgetFraction` (a fraction up to 1), or the environment variable `SLASH_COMMAND_TOOL_CHAR_BUDGET` (characters) | `skills.max_context_tokens`; explicit values are capped at 10,000 |
| Value used here | `SLASH_COMMAND_TOOL_CHAR_BUDGET=1000000` | `-c skills.max_context_tokens=10000` (`CODEX_EXTRA`) |

**Listings, captured with no model called** (§10 method, `crowd1000`): Claude Code went from 19 of 1,037 entries with a description to all 1,037 (about 184,000 characters; all 20 targets with a description). Codex went from 323 entries to 618, names only, with 9 of the 20 targets listed (`animate`, `caveman`, `copywriting`, `diagnosing-bugs`, `docx`, `frontend-design`, `grill-me`, `humanizer`, `json-canvas`). At `crowd200`, Codex's median description went from 32 to 116 characters. (In this capture the default Codex listing had 323 entries; the published capture had 321.)

**Runs.** E1, `crowd1000` only, 120 requests, one run per request, otherwise the E1 commands: Haiku, Sonnet and Fable 5.2 with `ISOLATE=1`, and GPT-6 Sol. No run had an error. Files: `e1_fullbudget_*.jsonl`. These records are not read by `analyze.py`; the post computes the rates below directly, without intervals.

| Model | `crowd1000`, default budget | `crowd1000`, budget raised | Turn-limited (raised) | List price per run, default → raised |
|---|---|---|---|---|
| Haiku | 15.8% | 9/120 (7.5%) | 73 | $0.005 → $0.026 |
| Sonnet | 33.6% (360 runs) | 53/120 (44.2%) | 24 | $0.088 → $0.314 |
| Fable 5.2 | 72.5% | 99/120 (82.5%) | 2 | $0.305 → $1.198 |
| GPT-6 Sol | 11.7% | 49/120 (40.8%) | n/a | $12.60 for the 120 runs |

GPT-6 Sol selected the designated skill in 36 of 54 requests for the nine listed targets and in 13 of 66 for the eleven that were not listed.

**Limits.** One run per request and one budget value per harness. Haiku's 73 turn-limited runs (of 120) mean its lower rate may partly reflect the 3-turn window. Claude Code's usage record (§10) was in whatever state the earlier runs left it, which matters less here because every description fits. The Claude Code raw logs of these runs are kept but not published.

---

## 17. A further configuration: Claude Opus 5.5

Collected on 2 December 2026, a week after the other Claude Code runs, with the same requests, setups and runner settings. Claude Code had updated to **2.1.332** in the meantime (the earlier runs used 2.1.328). The new version ships 24 built-in skills instead of 23, so every Opus listing has one more entry (`n_skills` 25, 44, 244 and 1,044 in E1). The first Opus runs were discarded and redone the same day, because they shared a memory folder and the repo's `CLAUDE.md` (§17.6). Everything below is from the repeated runs.

### 17.1 What was run

| Experiment | Runs | Settings | File |
|---|---|---|---|
| E1, four setups | 480 | as Fable (§14): one run per request, `ISOLATE=1`, 3 turns | `skills/opus.jsonl` |
| E1, `crowd1000` with the listing budget raised | 120 | as §16, `SLASH_COMMAND_TOOL_CHAR_BUDGET=1000000` | `skills/e1_fullbudget_opus.jsonl` |
| E2, four setups | 480 | round 3 (§15): "Done." stub, 8 turns, stop at the accepted call | `mcp/opus_round3.jsonl` |
| E3, tool requests | 240 | round 3 | `mcp/opus_round3.jsonl` |
| E3b and E3 skill requests | 30 + 300 | round 2 (§1.1): fresh folder, 4 turns | `mcp/opus_round2.jsonl` |

Every run's folder was a fresh copy under `/private/tmp/closet_iso/`, outside any git repository, and every run's `init` event reported a memory folder of its own (`memory_own` in the records). `--model opus` resolved to `claude-opus-5-5`. Raw logs: `skills/raw_e1/claude_opus/`, `mcp/raw/claude_opus/`, `mcp/raw_r3/claude_opus/`, local paths removed as in §12; the raised-budget logs are kept but not published.

### 17.2 Version control: Sonnet on 2.1.332

To separate the model from the version, Sonnet's E1 was repeated on 2.1.332 the same day, with the Opus settings and in the same clean folders (`skills/sonnet_v332_control.jsonl`, raw logs in `skills/raw_e1_v332/`). It is not read by `analyze.py` and not used in the tables.

| | `alone` | `pack20` | `crowd200` | `crowd1000` |
|---|---|---|---|---|
| Sonnet, 2.1.328 (main results, 360 runs per setup) | 94.2% | 75.6% | 56.1% | 33.6% |
| Sonnet, 2.1.332 (control, 120 runs per setup) | 110/120 (91.7%) | 81/120 (67.5%) | 61/120 (50.8%) | 26/120 (21.7%) |
| Opus, 2.1.332 (120 runs per setup) | 110/120 (91.7%) | 80/120 (66.7%) | 68/120 (56.7%) | 26/120 (21.7%) |

On the same version, Opus and Sonnet are within 6 points of each other at every setup. The version itself mattered at `crowd1000`: Sonnet fell from 33.6% to 21.7%, and less elsewhere. Which skills keep a description at that size depends on the usage record (§10); a capture after these runs (no model called, as in §10) listed none of the 20 targets with a description at `crowd1000`, against 3 in the captures after the main runs, and all 20 at `crowd200` as before. The usage record and the version cannot be separated here. **Compare Opus with the 2.1.332 control, not with the main Sonnet results**, and treat the Claude Code `crowd1000` numbers as approximate.

### 17.3 Experiment 1

| Setup | Selected | Rate | Request-cluster 95% | Turn-limited | No skill: completed / turn-limited |
|---|---|---|---|---|---|
| `alone` | 110/120 | 91.7% | 86.7–96.7 | 0 | 10 / 0 |
| `pack20` | 80/120 | 66.7% | 58.3–75.0 | 5 | 36 / 4 |
| `crowd200` | 68/120 | 56.7% | 48.3–65.0 | 37 | 16 / 36 |
| `crowd1000` | 26/120 | 21.7% | 15.0–29.2 | 65 | 28 / 62 |

At `crowd1000`, 62 of Opus's 94 misses hit the 3-turn limit with no skill, typically after `Glob` searches for the files the request named; as with Haiku, a longer window might have caught later selections.

**Listing budget raised** (§16): 21.7% → 47/120 (39.2%), 53 turn-limited; list price per run $0.210 → $0.663. Two raised-budget runs timed out after 240 s and were repeated.

### 17.4 Experiment 2

| Setup | Non-browser 15: strict | Request-cluster 95% | ToolSearch used |
|---|---|---|---|
| `mcp_alone` | 81/90 (90.0%) | 83.3–95.6 | 112 |
| `mcp_pack20` | 77/90 (85.6%) | 77.8–92.2 | 108 |
| `mcp_crowd200` | 75/90 (83.3%) | 75.6–90.0 | 107 |
| `mcp_crowdall` | 72/90 (80.0%) | 72.2–87.8 | 103 |

### 17.5 Experiment 3

From the single component to the smaller and the larger mix: skill requests 93.3% → 54.0% → 51.3%; single-step tool requests 90.0% → 80.0% → 72.2%. With the smaller mix, Opus's skill selection was about the same as in E1 `crowd200` (56.7%); with the larger mix it was above E1 `crowd1000` (21.7%). The caveats of §6 apply: the mixed setups differ from E1 in their skill sample as well as in the tools.

### 17.6 The shared memory folder

For a folder inside a git repository, Claude Code keeps its auto-memory (`~/.claude/projects/<path>/memory`, §1.1) per repository, not per folder: the `init` event's `memory_paths.auto` pointed at the repository root for every `ISOLATE=1` copy made under `envs_iso/` and `envs2_iso/`. Runs in those copies therefore shared one memory folder, and a run's saved notes were loaded by later runs. The notes are fictional, written in response to test requests such as "Remember that my manager is Priya", and include "the user wants terse answers".

- **Before 25 November** (E1 Haiku and Sonnet, rounds 1 and 2) the runs used folders outside any git repository, so memory was per folder: only the non-isolated round 1 (not used in the results) and the one Sonnet E1 folder already rerun (§1.1, §9.1) had notes.
- **From 25 November** the runs used folders inside this repository. The shared folder was created at the first Fable E1 run (15:04); the first note was saved at 15:17. Affected: Fable E1 `crowd1000` (all 120 runs) and 13 of its `crowd200` runs; Fable's round-2 E2 runs (402 of 480); round 3 for Haiku, Sonnet and Fable; and the raised-budget runs of §16 for Haiku, Sonnet and Fable. Codex is not affected.
- **The first Opus runs** (2 December) also loaded the repository's `CLAUDE.md`, added on 27 November, which describes the post's build files. They were discarded and redone; their results were:

| | `alone` | `pack20` | `crowd200` | `crowd1000` |
|---|---|---|---|---|
| Opus, first runs (inside the repo) | 110/120 (91.7%) | 81/120 (67.5%) | 66/120 (55.0%) | 39/120 (32.5%) |
| Sonnet control, first runs (inside the repo) | 109/120 (90.8%) | 88/120 (73.3%) | 64/120 (53.3%) | 40/120 (33.3%) |

The first raised-budget Opus runs gave 50/120 (41.7%). Their E2 and E3 tool rates were within 3 points of the repeated runs, the E3 skill rates 6–11 points higher.

**Check of the memory alone.** The batches from 25–27 November had the notes but no `CLAUDE.md`. To size that, Sonnet ran the `crowd1000` requests in clean folders on 2 December, once with the shared notes copied into each run's own memory folder (`SEED_MEMORY`) and once without, side by side, 120 runs each (`skills/memtest_sonnet_seeded.jsonl`, `skills/memtest_sonnet_clean.jsonl`): with the notes 34/120 (28.3%), without 29/120 (24.2%); discordant pairs 11 and 6 (exact McNemar p = 0.33). The notes alone made no clear difference, though an effect of a few points cannot be ruled out. The affected batches were kept. The larger shift in the first Opus runs (about 10 points at `crowd1000`) most likely came from `CLAUDE.md`: with it, the models searched the empty folder less and ran out of turns less often.

Both runners now copy every test folder to `ISO_BASE` (default under `/private/tmp`, outside any repository) and record a run as an error if its memory folder is not its own.

### 17.7 Limits and cost

One run per request in E1. Alternatives that Opus selected and that were never rated (§7.4) count as unassessable, never as equivalent. List price by Claude Code's own estimate, all on the experimenter's subscription: $181.71 for the 1,530 runs in the results (tool runs stopped at the accepted call report no cost) and $79.54 for the 120 raised-budget runs; the Sonnet control $32.79; the memory check $23.04; the discarded first runs $271.96.

## 18. The second collection of the Claude Code experiments (2 December 2026)

Every Claude Code result in the post and the README comes from this collection: 6,030 runs made in one session of 2 hours 21 minutes on 2 December 2026, with no infrastructure error. Codex was not collected again.

### 18.1 Why the runs were collected again

A review of the first collection on 2 December 2026 found that its Claude Code runs had not been started the way the methodology said.

- **The environment.** The runners were started from a session of the Claude desktop app, and every `claude -p` child process inherited that session's environment (`CLAUDE_CODE_ENTRYPOINT=claude-desktop` and others). Captured requests (no model called) show what that adds: 4 built-in skills (`artifact-capabilities`, `artifact-diagramming`, `slides`, `whiteboard`), 3 tools (`Artifact`, `ArtifactComments`, `ArtifactData`) and one built-in agent. A `claude -p` started from a plain terminal has none of them. The `Artifact` tool was live and signed in as the experimenter: across the first collection and the checks, agents made 168 `quickstart` calls and 103 publish attempts, all refused, and in 7 runs its `list` action returned the experimenter's private artifact titles. Those results were removed from the logs (§18.7).
- **The folders.** From 25 November the test folders, and the per-run copies made by `ISOLATE=1`, sat inside this git repository. For a folder inside a repository Claude Code keeps auto-memory per repository, so those runs shared one memory folder (§17.6), and it sends the model a git context: the branch, the list of modified files, the five most recent commit subjects and the git user name. The first Opus runs also loaded the repository's `CLAUDE.md`.
- **The order of the skill files.** `skills/build.py` wrote the 20 targets first. Claude Code's `Glob` tool lists files by modification time, so a broad file search returned the targets' `SKILL.md` paths ahead of every filler. In the first Opus runs at `crowd1000`, 93 of 120 runs saw the target's path this way, and 11 of 26 hits followed such a search.
- **Dates and versions.** The first collection's batches ran on different days and two Claude Code versions (2.1.328 and 2.1.332), against a skill-usage record that each batch changed for the next (§10).

Effort was not a difference: Claude Code sent `effort: medium` with adaptive thinking to all four models in every captured request, whatever the caller's `CLAUDE_EFFORT`. The system prompt differs by model (about 8,400 to 13,200 characters at version 2.1.332), but no model-specific paragraph mentions skills.

### 18.2 Protocol

The design of §2 to §8 is unchanged: the same requests, targets, filler samples, stub texts and scoring. What changed:

| | Second collection |
|---|---|
| Harness | Claude Code 2.1.332 for every run (`cc_version` in each record), auto-update off |
| Models | `haiku`, `sonnet`, `opus`, `fable`, resolved to `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5`, `claude-fable-5-2` (`model_id` in each record); default effort (`medium`) |
| Environment | `CLEAN_ENV=1`: the child process gets only `HOME`, `PATH`, `USER`, `TERM` and `DISABLE_AUTOUPDATER=1`. The `init` event then reports 20 built-in skills (`n_skills` 21, 40, 240 and 1,040 in E1) and no `Artifact` tool |
| Folder | `ISOLATE=1`: a fresh copy of the test folder per run under `/private/tmp/closet_iso/`, outside any git repository. Each run's `init` event reported a memory folder of its own (`memory_own`); a run that does not is recorded as an error and repeated. None occurred |
| Test folders | Rebuilt with the skills written in a seeded, shuffled order. File contents are identical to the first collection's, except the order of the 18 servers in `envs2/mixed_typical/_mcp.json`, which was the order of a Python set and is now sorted |
| Repetitions | One run per request for every model (Sonnet had three in the first collection) |
| Order | Within each setup the four models ran side by side, so they met the same usage record |
| Turn limits | E1: 3. E2 and the E3 tool requests: 8, stopped at the first accepted call (as in round 3, §15). E3 skill requests and E3b: 3 (4 in the first collection), so they match E1 |
| Stub texts | As in round 3: the skill body of §4, and "Done." for every tool call, including in the E3 skill requests |
| Listing | Captured with `listing/capture.py` under the same environment before E1, after E1, after the raised-budget runs (with the budget raised) and at the end |

`collect_claude.sh` is the script that ran it. Two things were left as they were: the usage record of the experimenter's machine, which the first collection had filled with the targets (§10), and the stub design.

| Experiment | Runs | File |
|---|---|---|
| E1, four setups, four models | 1,920 | `skills/<model>_c2.jsonl` |
| E1 `crowd1000` with `SLASH_COMMAND_TOOL_CHAR_BUDGET=1000000` | 480 | `skills/e1_fullbudget_<model>_c2.jsonl` |
| E2, four setups, four models | 1,920 | `mcp/<model>_c2_tools.jsonl` |
| E3 tool requests, Haiku, Sonnet, Opus | 720 | `mcp/<model>_c2_tools.jsonl` |
| E3b and E3 skill requests, Haiku, Sonnet, Opus | 90 + 900 | `mcp/<model>_c2_skillmix.jsonl` |

Raw logs of all 6,030 runs are published (`skills/raw_c2/`, `skills/raw_c2_fullbudget/`, `mcp/raw_c2_tools/`, `mcp/raw_c2_skillmix/`), scrubbed as described in §18.7.

### 18.3 Experiment 1

| Model | Setup | Selected | Rate | Request-cluster 95% | Turn-limited | No skill: completed / turn-limited | Opened the skill file with `Read`, no `Skill` call |
|---|---|---|---|---|---|---|---|
| Haiku | `alone` | 98/120 | 81.7% | 74.2–88.3 | 31 | 17 / 5 | 5 |
| Haiku | `pack20` | 50/120 | 41.7% | 33.3–50.0 | 55 | 34 / 34 | 9 |
| Haiku | `crowd200` | 26/120 | 21.7% | 14.2–29.2 | 74 | 27 / 66 | 2 |
| Haiku | `crowd1000` | 13/120 | 10.8% | 5.8–16.7 | 83 | 30 / 75 | 0 |
| Sonnet | `alone` | 108/120 | 90.0% | 84.2–95.0 | 4 | 12 / 0 | 0 |
| Sonnet | `pack20` | 82/120 | 68.3% | 60.0–76.7 | 4 | 35 / 3 | 0 |
| Sonnet | `crowd200` | 61/120 | 50.8% | 41.7–59.2 | 26 | 32 / 26 | 1 |
| Sonnet | `crowd1000` | 32/120 | 26.7% | 19.2–35.0 | 39 | 48 / 36 | 0 |
| Opus 5.5 | `alone` | 113/120 | 94.2% | 89.2–97.5 | 0 | 7 / 0 | 0 |
| Opus 5.5 | `pack20` | 90/120 | 75.0% | 67.5–82.5 | 2 | 28 / 1 | 0 |
| Opus 5.5 | `crowd200` | 78/120 | 65.0% | 56.7–73.3 | 31 | 13 / 26 | 0 |
| Opus 5.5 | `crowd1000` | 40/120 | 33.3% | 25.0–41.7 | 58 | 21 / 54 | 2 |
| Fable 5.2 | `alone` | 119/120 | 99.2% | 97.5–100.0 | 0 | 1 / 0 | 0 |
| Fable 5.2 | `pack20` | 114/120 | 95.0% | 90.8–98.3 | 1 | 5 / 0 | 0 |
| Fable 5.2 | `crowd200` | 105/120 | 87.5% | 80.8–93.3 | 5 | 9 / 4 | 0 |
| Fable 5.2 | `crowd1000` | 81/120 | 67.5% | 59.2–75.8 | 16 | 17 / 13 | 0 |

Paired changes in percentage points (request-cluster 95% interval):

| Model | `alone`→`pack20` | `pack20`→`crowd200` | `crowd200`→`crowd1000` | `alone`→`crowd1000` |
|---|---|---|---|---|
| Haiku | -40.0 (-49.2 to -30.8) | -20.0 (-27.5 to -12.5) | -10.8 (-19.2 to -3.3) | -70.8 (-79.2 to -63.3) |
| Sonnet | -21.7 (-29.2 to -14.2) | -17.5 (-24.2 to -10.8) | -24.2 (-32.5 to -15.8) | -63.3 (-71.7 to -55.0) |
| Opus 5.5 | -19.2 (-25.9 to -12.5) | -10.0 (-15.8 to -5.0) | -31.7 (-40.8 to -23.3) | -60.8 (-69.2 to -52.5) |
| Fable 5.2 | -4.2 (-7.5 to -0.8) | -7.5 (-12.5 to -3.3) | -20.0 (-28.3 to -12.5) | -31.7 (-40.0 to -23.3) |

At every setup the rates order as Haiku, Sonnet, Opus, Fable. The last column of the first table counts misses in which the agent opened the designated skill's `SKILL.md` with `Read` and never called `Skill`. They are misses under the rule of §7; in Codex the same act is the definition of a selection.

**Listing budget raised** (as §16):

| Model | Default budget | Raised budget | Turn-limited (raised) | List price per run, default → raised |
|---|---|---|---|---|
| Haiku | 13/120 (10.8%) | 17/120 (14.2%) | 73 | $0.006 → $0.018 |
| Sonnet | 32/120 (26.7%) | 45/120 (37.5%) | 43 | $0.089 → $0.316 |
| Opus 5.5 | 40/120 (33.3%) | 52/120 (43.3%) | 51 | $0.181 → $0.640 |
| Fable 5.2 | 81/120 (67.5%) | 90/120 (75.0%) | 10 | $0.349 → $1.236 |

**Captured listings** (`listing/summary.csv`, harness labels `claude-c2-*`; the mixed setups were captured at the end only):

| Capture | Setup | Entries | With a description | Listing characters | Targets with a description |
|---|---|---|---|---|---|
| before E1 | `pack20` | 34 | 34 | 13,805 | 20 |
| before E1 | `crowd200` | 234 | 108 | 29,008 | 20 |
| before E1 | `crowd1000` | 1034 | 19 | 29,981 | 6 (grill-me, json-canvas, mcp-builder, pptx, seo-audit, tdd) |
| after E1 | `pack20` | 34 | 34 | 13,805 | 20 |
| after E1 | `crowd200` | 234 | 108 | 29,008 | 20 |
| after E1 | `crowd1000` | 1034 | 19 | 29,981 | 6 (grill-me, json-canvas, mcp-builder, pptx, seo-audit, tdd) |
| end | `pack20` | 34 | 34 | 13,805 | 20 |
| end | `crowd200` | 234 | 108 | 28,996 | 20 |
| end | `crowd1000` | 1034 | 19 | 29,981 | 6 (grill-me, json-canvas, mcp-builder, pptx, seo-audit, tdd) |
| end | `mixed_typical` | 114 | 82 | 28,933 | 20 |
| end | `mixed_heavy` | 414 | 67 | 29,276 | 20 |
| budget raised | `pack20` | 34 | 34 | 13,805 | 20 |
| budget raised | `crowd200` | 234 | 234 | 48,254 | 20 |
| budget raised | `crowd1000` | 1034 | 1034 | 186,787 | 20 |

The three default-budget captures are identical in entries, described entries and described targets (the character total at `crowd200` differs by 12 at the end): the collection's own runs did not change which skills were described. At `crowd1000` the six described targets are the ones the usage record ranked highest. In both mixed setups all 20 E1 targets were described, which matters for §18.5.

### 18.4 Experiment 2

"Accepted tool" is the strict metric of §7 (the designated tool or one in its accepted set). "Exact designated tool" counts only the designated tool itself. The accepted sets have no member installed in `mcp_alone` and `mcp_pack20`, so the two agree there. For Claude Code the exact count is a lower bound in the larger setups, because a run is stopped at the first accepted call.

| Model | Setup | Accepted tool (non-browser 15) | Request-cluster 95% | Exact designated tool | All 20 targets, accepted | ToolSearch used | Turn-limited |
|---|---|---|---|---|---|---|---|
| Haiku | `mcp_alone` | 76/90 (84.4%) | 76.7–91.1 | 76/90 (84.4%) | 99/120 | 103 | 0 |
| Haiku | `mcp_pack20` | 71/90 (78.9%) | 70.0–86.7 | 71/90 (78.9%) | 90/120 | 103 | 0 |
| Haiku | `mcp_crowd200` | 70/90 (77.8%) | 68.9–85.6 | 61/90 (67.8%) | 97/120 | 97 | 3 |
| Haiku | `mcp_crowdall` | 70/90 (77.8%) | 68.9–86.7 | 51/90 (56.7%) | 96/120 | 98 | 3 |
| Sonnet | `mcp_alone` | 88/90 (97.8%) | 94.4–100.0 | 88/90 (97.8%) | 116/120 | 119 | 0 |
| Sonnet | `mcp_pack20` | 75/90 (83.3%) | 75.6–91.1 | 75/90 (83.3%) | 99/120 | 107 | 0 |
| Sonnet | `mcp_crowd200` | 76/90 (84.4%) | 76.7–91.1 | 64/90 (71.1%) | 103/120 | 108 | 3 |
| Sonnet | `mcp_crowdall` | 75/90 (83.3%) | 75.6–90.0 | 53/90 (58.9%) | 101/120 | 106 | 3 |
| Opus 5.5 | `mcp_alone` | 84/90 (93.3%) | 87.8–97.8 | 84/90 (93.3%) | 111/120 | 114 | 0 |
| Opus 5.5 | `mcp_pack20` | 78/90 (86.7%) | 78.9–93.3 | 78/90 (86.7%) | 97/120 | 109 | 0 |
| Opus 5.5 | `mcp_crowd200` | 77/90 (85.6%) | 77.8–92.2 | 65/90 (72.2%) | 107/120 | 109 | 0 |
| Opus 5.5 | `mcp_crowdall` | 74/90 (82.2%) | 73.3–90.0 | 56/90 (62.2%) | 102/120 | 105 | 1 |
| Fable 5.2 | `mcp_alone` | 82/90 (91.1%) | 84.4–96.7 | 82/90 (91.1%) | 111/120 | 113 | 0 |
| Fable 5.2 | `mcp_pack20` | 77/90 (85.6%) | 77.8–92.2 | 77/90 (85.6%) | 105/120 | 109 | 0 |
| Fable 5.2 | `mcp_crowd200` | 77/90 (85.6%) | 77.8–92.2 | 66/90 (73.3%) | 105/120 | 109 | 1 |
| Fable 5.2 | `mcp_crowdall` | 77/90 (85.6%) | 77.8–92.2 | 56/90 (62.2%) | 102/120 | 107 | 5 |

### 18.5 Experiment 3

| Model | Series | Single component | Smaller mix (100 skills + 437 tools) | Larger mix (400 skills + 791 tools) |
|---|---|---|---|---|
| Haiku | skill requests | 81.3% (n=150) | 23.3% (n=150) | 15.3% (n=150) |
| Haiku | single-step tool requests | 84.4% (n=90) | 77.8% (n=90) | 75.6% (n=90) |
| Haiku | single-step tool requests, exact tool | 84.4% (n=90) | 60.0% (n=90) | 55.6% (n=90) |
| Sonnet | skill requests | 91.3% (n=150) | 74.7% (n=150) | 64.7% (n=150) |
| Sonnet | single-step tool requests | 97.8% (n=90) | 80.0% (n=90) | 78.9% (n=90) |
| Sonnet | single-step tool requests, exact tool | 97.8% (n=90) | 61.1% (n=90) | 55.6% (n=90) |
| Opus 5.5 | skill requests | 95.3% (n=150) | 66.0% (n=150) | 56.0% (n=150) |
| Opus 5.5 | single-step tool requests | 93.3% (n=90) | 77.8% (n=90) | 75.6% (n=90) |
| Opus 5.5 | single-step tool requests, exact tool | 93.3% (n=90) | 62.2% (n=90) | 57.8% (n=90) |

Skill selection in the mixed setups was not below the skills-only setups of similar size. On the 20 E1 targets, Sonnet selected the skill in 87/120 runs in the smaller mix and 76/120 in the larger, against 82/120 at `pack20`, 61/120 at `crowd200` and 32/120 at `crowd1000`. The captured listings give one reason: every E1 target kept its description in both mixed setups, as at `crowd200`, while only 6 of 20 did at `crowd1000`. The filler skills also differ from E1's (§6). The data do not separate these from an effect of the tools.

### 18.6 The two collections side by side

E1, designated skill selected:

| Model | Collection | `alone` | `pack20` | `crowd200` | `crowd1000` |
|---|---|---|---|---|---|
| Haiku | first | 78.3% | 47.5% | 25.0% | 15.8% |
| Haiku | second | 81.7% | 41.7% | 21.7% | 10.8% |
| Sonnet | first | 94.2% | 75.6% | 56.1% | 33.6% |
| Sonnet | second | 90.0% | 68.3% | 50.8% | 26.7% |
| Opus 5.5 | first | 91.7% | 66.7% | 56.7% | 21.7% |
| Opus 5.5 | second | 94.2% | 75.0% | 65.0% | 33.3% |
| Fable 5.2 | first | 99.2% | 99.2% | 98.3% | 72.5% |
| Fable 5.2 | second | 99.2% | 95.0% | 87.5% | 67.5% |

E2, accepted tool on the 15 non-browser targets:

| Model | Collection | `mcp_alone` | `mcp_pack20` | `mcp_crowd200` | `mcp_crowdall` |
|---|---|---|---|---|---|
| Haiku | first | 83.3% | 77.8% | 76.7% | 77.8% |
| Haiku | second | 84.4% | 78.9% | 77.8% | 77.8% |
| Sonnet | first | 86.7% | 81.1% | 75.6% | 78.9% |
| Sonnet | second | 97.8% | 83.3% | 84.4% | 83.3% |
| Opus 5.5 | first | 90.0% | 85.6% | 83.3% | 80.0% |
| Opus 5.5 | second | 93.3% | 86.7% | 85.6% | 82.2% |
| Fable 5.2 | first | 90.0% | 86.7% | 81.1% | 84.4% |
| Fable 5.2 | second | 91.1% | 85.6% | 85.6% | 85.6% |

The first collection's Opus rows are its repeated Opus runs (§17): desktop environment, folders outside the repository, Claude Code 2.1.332. Its Fable rows ran inside the repository on 2.1.328. The collections differ in several things at once (environment, folder location, file order, version, date, usage record), so the differences above are not attributed to any single one. Checks made between the two collections isolate three factors, each with 120 requests, in folders outside the repository and from the desktop environment unless stated (`skills/checks/`, `skills/memtest_*.jsonl`; baselines: `skills/opus.jsonl`, `skills/sonnet_v332_control.jsonl`; the table is `analysis/derived/checks_paired.csv`, with the bootstrap of §8):

| Check | Baseline | Check | Paired difference, points (request-cluster 95%) |
|---|---|---|---|
| Plain-terminal environment, Opus, `pack20` | 80/120 (66.7%) | 94/120 (78.3%) | +11.7 (+5.8 to +18.3) |
| Plain-terminal environment, Sonnet, `pack20` | 81/120 (67.5%) | 87/120 (72.5%) | +5.0 (+0.8 to +10.0) |
| `--effort high`, Opus, `pack20` | 80/120 (66.7%) | 88/120 (73.3%) | +6.7 (+2.5 to +10.8) |
| 8 turns, Opus, `crowd1000` | 26/120 (21.7%) | 31/120 (25.8%) | +4.2 (-1.7 to +10.0) |
| 8 turns, Sonnet, `crowd1000` | 26/120 (21.7%) | 31/120 (25.8%) | +4.2 (-1.7 to +10.0) |
| Shared memory notes copied in, Sonnet, `crowd1000` | 29/120 (24.2%) | 34/120 (28.3%) | +4.2 (-2.5 to +10.8) |

The plain-terminal environment and high effort each raised selection at 20 skills. Eight turns removed every turn-limited run at `crowd1000` and raised selection by about 4 points, within the interval. The memory notes alone (§17.6) made no clear difference.

**Cost.** List price by Claude Code's own estimate, on the experimenter's subscription: Haiku $5.08, Sonnet $75.85, Opus $153.07 and Fable $136.91 for the 5,550 runs in the results (tool runs stopped at the accepted call report no cost), and $265.17 for the 480 raised-budget runs. The first collection's Claude Code runs and the checks, none of them used in the results: 15,593 runs and $1,430.92 list. That is the 4,020 Haiku and Sonnet runs ($144.56), 960 Fable runs ($113.95), 1,530 Opus runs ($181.71), 480 raised-budget runs ($264.07), the Sonnet 2.1.332 runs and the memory check (720 runs, $55.83), the discarded first Opus runs (2,130 runs, $271.96), the earlier discarded rounds (5,153 runs, $327.54) and the 600 check runs ($71.30).

### 18.7 Raw logs and privacy

The published logs of the second collection were scrubbed with a script that replaces local paths with placeholders, removes the machine-specific fields of the `init` event and every `rate_limit_event` (it carries the account's usage), replaces the experimenter's name and email with `<user>` (Claude Code gives the model the account's display name, and one run signed a document with it), and replaces the result of any `Artifact` `list` or `read` call. It refuses a log in which a personal string or more than six artifact links remain.

One log of the first collection, public since 22 November 2026 (`mcp/raw/claude_sonnet/mixed_typical/frontend-design__3__1795372124240.json.gz`), contained an `Artifact` `list` result with ten private artifact titles and links. On 2 December 2026 that result was redacted and the repository's history rewritten, so commit hashes from before that date no longer exist. Two more logs with such results had not been published and were redacted before they were. The other logs of the first collection keep their `rate_limit_event` lines.

### 18.8 Limits specific to this collection

- **One day, one version, one usage record.** The listing at `crowd200` and above depends on a usage record that favoured the targets (§10). With a clean record the first collection's captures showed 8 of 20 targets described at `crowd200` and none at `crowd1000`.
- **The folder holds the skills.** A file search can reach a skill's `SKILL.md` without the `Skill` tool; such runs are counted as misses (§18.3).
- **Alternatives.** The 63 request–alternative pairs new to this collection were rated by a blind rater with the prompt of §7.4 (`analysis/alt_judge_input_3.json`, `alt_judgments_3.json`).
- **Codex.** Its results are the first collection's. No raw logs exist for its E1 runs, so its environment could not be checked in the same way; in its round-3 E2 runs GPT-6 Sol ran shell commands on the tool definition files in the working folder (`_mcp.json`, `_mcp/`) in about 100 of 480 runs.
- **Not regenerable.** Rounds 1 and 2 of the first collection used an earlier text in `mcp/stub_server.py` and cannot be reproduced with the current file.
