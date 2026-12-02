#!/bin/zsh
# The second collection of the Claude Code runs (2 December 2026), as it was run. METHODOLOGY.md §18.
#
#   ./collect_claude.sh [OUT_DIR]        # default: results_c2/   (about 6,000 runs; see README "What it costs")
#
# Protocol, the same for every run:
#   * CLEAN_ENV=1  Claude Code is started with only HOME, PATH, USER and TERM set, as from a plain terminal, and with
#                  auto-update off, so one Claude Code version serves the whole collection.
#   * ISOLATE=1    every run gets a fresh copy of its test folder under /private/tmp/closet_iso (outside any git repository)
#                  and a memory folder of its own; a run that does not is recorded as an error and repeated.
#   * The four models run each setup side by side, so they see the same skill-usage record.
#   * The skill listing is captured (no model called) before, between and after the runs.
# The runners resume from the output files, so the script can be restarted. Never point it at the shipped result files.
cd "$(dirname "$0")"
O=${1:-results_c2}; R=$O/raw; CAP=$O/captures
mkdir -p $O
export CLEAN_ENV=1 ISOLATE=1
log() { echo "[$(date '+%m-%d %H:%M:%S')] $*"; }
check() {  # stop if a phase ends with many failed requests (usage limit reached, or something broken)
  python3 - "$@" <<'PY' || { log "ABORT: too many errors in $*"; exit 3; }
import json,sys
bad=tot=0
for f in sys.argv[1:]:
    seen={}
    for l in open(f):
        r=json.loads(l); k=(r.get("cond") or r.get("env"),r["target"],r["i"],r.get("rep",0))
        if k not in seen or seen[k]: seen[k]=bool(r.get("error"))
    bad+=sum(seen.values()); tot+=len(seen)
print(f"   requests {tot}, still failing {bad}")
sys.exit(1 if tot==0 or bad/tot>0.10 else 0)
PY
}
capture() { env -i HOME="$HOME" PATH="$PATH" USER="$USER" TERM=xterm DISABLE_AUTOUPDATER=1 MODEL=sonnet TAG=-c2-$1 ONLY=$2 ${3:+SLASH_COMMAND_TOOL_CHAR_BUDGET=$3} python3 listing/capture.py $CAP claude >/dev/null 2>&1; log "listing captured: $1"; }
E1SETS=pack20,crowd200,crowd1000
log "claude version: $(claude --version)"
capture before-e1 $E1SETS
# ---- E1: skills, four setups, 3 turns
for cond in alone pack20 crowd200 crowd1000; do
  for pass in 1 2 3; do
    log "E1 $cond pass $pass"
    for m in haiku sonnet opus fable; do PAR=3 RAW_DIR=$R/skills_e1 python3 skills/run.py $cond 1 $m $O/${m}_e1.jsonl & done; wait
  done
  check $O/haiku_e1.jsonl $O/sonnet_e1.jsonl $O/opus_e1.jsonl $O/fable_e1.jsonl
done
capture after-e1 $E1SETS
# ---- E1 at 1,020 skills with the listing budget raised
for pass in 1 2 3; do
  log "raised budget pass $pass"
  for m in haiku sonnet opus fable; do SLASH_COMMAND_TOOL_CHAR_BUDGET=1000000 TIMEOUT=420 PAR=2 RAW_DIR=$R/e1_fullbudget python3 skills/run.py crowd1000 1 $m $O/${m}_fullbudget.jsonl & done; wait
done
check $O/haiku_fullbudget.jsonl $O/sonnet_fullbudget.jsonl $O/opus_fullbudget.jsonl $O/fable_fullbudget.jsonl
capture raised-budget $E1SETS 1000000
# ---- E2: MCP tools, four setups (8 turns, stopped at the accepted call)
for pass in 1 2 3; do
  log "E2 pass $pass"
  for m in haiku sonnet opus fable; do STOP_ON_HIT=1 MAX_TURNS=8 ALLOW_MCP=1 PAR=2 LOAD_MAX=18 RAW_DIR=$R/tools python3 mcp/run.py claude $m mcp $O/${m}_tools.jsonl & done; wait
done
check $O/haiku_tools.jsonl $O/sonnet_tools.jsonl $O/opus_tools.jsonl $O/fable_tools.jsonl
# ---- E3: mixed setups, tool requests (same settings as E2)
for pass in 1 2 3; do
  log "E3 tool requests pass $pass"
  for m in haiku sonnet opus; do STOP_ON_HIT=1 MAX_TURNS=8 ALLOW_MCP=1 ONLY_KIND=tool PAR=2 LOAD_MAX=18 RAW_DIR=$R/tools python3 mcp/run.py claude $m mixed $O/${m}_tools.jsonl & done; wait
done
check $O/haiku_tools.jsonl $O/sonnet_tools.jsonl $O/opus_tools.jsonl
# ---- E3: mixed setups, skill requests, and the five extra targets alone (3 turns, as in E1)
for pass in 1 2 3; do
  log "E3 skill requests pass $pass"
  for m in haiku sonnet opus; do
    ( MAX_TURNS=3 ALLOW_MCP=1 PAR=2 LOAD_MAX=18 RAW_DIR=$R/skillmix python3 mcp/run.py claude $m trend $O/${m}_skillmix.jsonl
      MAX_TURNS=3 ALLOW_MCP=1 ONLY_KIND=skill PAR=2 LOAD_MAX=18 RAW_DIR=$R/skillmix python3 mcp/run.py claude $m mixed $O/${m}_skillmix.jsonl ) &
  done; wait
done
check $O/haiku_skillmix.jsonl $O/sonnet_skillmix.jsonl $O/opus_skillmix.jsonl
capture end pack20,crowd200,crowd1000,mixed_typical,mixed_heavy
log "claude version at end: $(claude --version)"
log "ALL DONE"; wc -l $O/*.jsonl
