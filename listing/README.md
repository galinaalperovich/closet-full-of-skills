# Captured skill listings

What Claude Code and Codex put in the skill listing they send to the model, in each skills setup. No model is called. The method and findings are also in `METHODOLOGY.md` §10.

## How it works

- `capture.py` runs each harness exactly as in the study (same commands, flags and test folders), but points it at a local stand-in server instead of the model API. The server records the first model request and returns a canned reply, which ends the run.
- Nothing reaches Anthropic or OpenAI. Request headers, which carry credentials, are never stored.
- It sends one request per target folder in `alone` (the target's first request in `skills/prompts.json`) and one request (the first `pdf` request) in each of `pack20`, `crowd200`, `crowd1000` and the two mixed setups of Experiment 3.
- `analyze_listing.py` reads the recorded requests, extracts the skill listing and writes the two CSV files. No request text is copied into them.
- The raw request bodies are not published, because they contain the harness system prompts and local paths.
- Skills only: the tool listings were not captured.

## Files

| File | Content |
|---|---|
| `capture.py` | Runs the harnesses against the stand-in server and saves each request body to a folder you name |
| `analyze_listing.py` | Turns the saved requests into the two CSV files |
| `summary.csv` | One row per harness and setup: entries, entries with a description, listing characters, targets listed, targets with a description (and their names) |
| `targets.csv` | One row per harness, setup and target: listed (1/0), description characters shown, description characters installed |

The `harness` column:

| Value | What was captured |
|---|---|
| `claude-before-e1`, `claude-after-e1`, `claude-end` | Claude Code 2.1.332, started with a plain-terminal environment as in the study, with the experimenter's usage record: before the skills runs, after them, and at the end of all runs. The three list the same entries and descriptions. `claude-end` also has the 20 `alone` folders and the two mixed setups |
| `claude-raised-budget` | The same with `SLASH_COMMAND_TOOL_CHAR_BUDGET=1000000` |
| `claude-fresh` | The same with a clean usage record (a separate `CLAUDE_CONFIG_DIR`) |
| `claude-seeded` | The same with a usage record seeded with heavy use of `seo-audit` and `pdf` |
| `codex` | Codex CLI 0.160.0 |

## Findings

| Setup | Claude Code | Codex |
|---|---|---|
| `alone` | The target, with its full description (all 20 folders) | The target, with its full description (all 20 folders) |
| `pack20` (20 skills) | All 34 entries (20 targets + 14 harness skills), full descriptions | All 24 entries, full descriptions |
| `crowd200` (~220 skills) | 234 entries, 108 with a description; all 20 targets described | All 224 entries, every description cut to about 30 characters |
| `crowd1000` (1,020 skills) | 1,034 entries, 19 with a description; 6 targets described (`grill-me`, `json-canvas`, `mcp-builder`, `pptx`, `seo-audit`, `tdd`) | 321 entries: its own 4 skills, then installed skills in alphabetical order up to “developer-listening”; no descriptions; 3 of the 20 targets |
| `mixed_typical` (100 skills + 437 tools) | 114 entries, 82 with a description; all 20 Experiment 1 targets described | not run |
| `mixed_heavy` (400 skills + 791 tools) | 414 entries, 67 with a description; all 20 Experiment 1 targets described | not run |

- At 20 skills, both harnesses listed every description in full. The decline at 20 skills happened with every description visible.
- Claude Code capped the listing at about 30,000 characters from ~220 skills on. With the budget raised, every entry keeps its description (about 187,000 characters at 1,020 skills).
- Codex at 1,020 skills listed only 3 of the 20 targets: `animate`, `caveman` and `copywriting`. 11 of GPT-6 Astra's 12 hits at 1,020 skills, and 11 of GPT-6 Sol's 14, were these three targets.
- Which Claude Code skills keep a description depends on its global usage record (`skillUsage` in `~/.claude.json`: a use count and last-used time per skill, shared across projects):
  - with the experimenter's record, in which the targets had many uses: 6 of the 20 targets at 1,020 skills, all 20 at ~220;
  - with a clean record: none at 1,020, and 8 at ~220 (the alphabetically first, `animate` … `humanizer`);
  - with a record seeded with heavy use of `seo-audit` and `pdf`: exactly those two at 1,020.

**What this means for the study.** For Claude Code at ~220 skills and above, the results depend on the usage record of the machine they ran on. The record did not change which skills were described between the first and the last capture.

## Reproduce

You need Claude Code and/or Codex CLI, and the test folders in `envs/` and `envs2/` (`python3 skills/build.py`, `python3 mcp/build.py`, see the main `README.md`). Keep the capture folder outside the repository: the request bodies contain system prompts and local paths.

```bash
python3 listing/capture.py /path/to/captures              # both harnesses; add "claude" or "codex" to run one
python3 listing/analyze_listing.py /path/to/captures      # -> listing/summary.csv and listing/targets.csv
```

Environment variables for `capture.py`:
- `MODEL`: the Claude Code model (default `haiku`).
- `CONFIG_DIR`: a separate Claude Code state folder, passed as `CLAUDE_CONFIG_DIR`. Use it for a clean or seeded usage record.
- `TAG`: a suffix for the harness label, for example `TAG=-fresh` gives `claude-fresh`.
- `ONLY`: a comma-separated list of setups, for example `ONLY=crowd1000`.
- `CODEX_BIN`: the path to Codex.

`capture.py` passes its own environment on to the harness. The study's captures were started with a plain-terminal environment (`env -i HOME=… PATH=… USER=… TERM=xterm python3 listing/capture.py …`, as in `collect_claude.sh`), because Claude Code started from the Claude desktop app or another Claude session lists extra built-in skills.
