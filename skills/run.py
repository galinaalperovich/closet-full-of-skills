import json, os, subprocess, sys, threading, re, shutil, uuid, gzip, time
from concurrent.futures import ThreadPoolExecutor
S=os.path.dirname(os.path.abspath(__file__))
conds=sys.argv[1].split(","); reps=int(sys.argv[2]); model=sys.argv[3]; out=sys.argv[4]; limit=int(sys.argv[5]) if len(sys.argv)>5 else 99
prompts=json.load(open(os.path.join(S,"prompts.json")))
done=set()
if os.path.exists(out):
    for l in open(out):
        r=json.loads(l)
        if not r.get("error"): done.add((r["cond"],r["target"],r["i"],r["rep"]))
jobs=[(c,k.split(":")[1],i,p,r) for c in conds for k,ps in prompts.items() for i,p in enumerate(ps[:limit]) for r in range(reps)]
if os.environ.get("ONLY_TARGET"): jobs=[j for j in jobs if j[1]==os.environ["ONLY_TARGET"]]
jobs=[j for j in jobs if (j[0],j[1],j[2],j[4]) not in done]
lock=threading.Lock(); f=open(out,"a")
# ISOLATE=1: run each job in a fresh copy of its test folder, at a new path with the same folder name, and keep the raw
# output. Claude Code keeps auto-memory per folder path (~/.claude/projects/<path>/memory); in the original E1 runs one
# folder (Sonnet, caveman, alone) picked up a note saved by an earlier run, and its 18 runs were rerun with ISOLATE=1.
# The copies must live outside this repo: newer Claude Code versions key auto-memory by git root, so a copy inside the
# repo shares the repo's memory folder with every other run, and also loads the repo's CLAUDE.md. ISO_BASE defaults to
# a folder under /private/tmp, which is in no git repo and has no CLAUDE.md above it. Each run checks the memory path
# Claude Code reports at startup, and a run whose memory folder is not its own is recorded as an error.
ISO=os.environ.get("ISOLATE")
ISO_BASE=os.environ.get("ISO_BASE","/private/tmp/closet_iso/envs")
PROJ=os.path.join(os.path.expanduser("~"),".claude","projects")
RAW=os.environ.get("RAW_DIR") or os.path.join(S,"raw_e1")
E=os.environ.get("ENVS_DIR", os.path.join(os.path.dirname(S),"envs"))   # where build.py put the test folders
# Options for the robustness checks of 2026-12-02 (METHODOLOGY.md §18); the defaults are the study's settings.
#   MAX_TURNS=<n>   turn limit (study: 3).   EFFORT=<level>   pass --effort (study: not passed, Claude Code sends "medium").
#   CLEAN_ENV=1     start Claude Code with only HOME, PATH, USER and TERM set, as from a plain terminal. Without it the
#                   run inherits the caller's environment; the study's runs were started from the Claude desktop app, whose
#                   environment (CLAUDE_CODE_ENTRYPOINT=claude-desktop) adds 4 built-in skills and 3 tools.
MAX_TURNS=os.environ.get("MAX_TURNS","3"); EFFORT=os.environ.get("EFFORT")
CHILD_ENV=dict({k:os.environ[k] for k in ("HOME","PATH","USER","TERM") if k in os.environ}, DISABLE_AUTOUPDATER="1") if os.environ.get("CLEAN_ENV") else None   # no auto-update: one Claude Code version per collection
if not os.environ.get("ISOLATE"): print("WARNING: without ISOLATE=1 runs share a folder and its memory; the published runs use ISOLATE=1 CLEAN_ENV=1",file=sys.stderr)
if CHILD_ENV is not None and os.environ.get("SLASH_COMMAND_TOOL_CHAR_BUDGET"): CHILD_ENV["SLASH_COMMAND_TOOL_CHAR_BUDGET"]=os.environ["SLASH_COMMAND_TOOL_CHAR_BUDGET"]
def proj_dir(path): return os.path.join(PROJ, re.sub(r"[^A-Za-z0-9]","-",path))
def read_memory(path):
    m=os.path.join(proj_dir(path),"memory"); res={}
    if os.path.isdir(m):
        for n in sorted(os.listdir(m)):
            try: res[n]=open(os.path.join(m,n),errors="replace").read()[:4000]
            except OSError: pass
    return res
def one(j):
    c,t,i,p,rep=j
    cwd=os.path.join(E,"alone",t) if c=="alone" else os.path.join(E,c)
    iso=None
    if ISO:
        iso=os.path.join(ISO_BASE,uuid.uuid4().hex[:12]); dst=os.path.join(iso,os.path.basename(cwd))
        shutil.copytree(cwd,dst,symlinks=True,ignore=shutil.ignore_patterns(".DS_Store")); cwd=dst   # .DS_Store: macOS may drop these into the folders
        # SEED_MEMORY=<folder>: copy these memory notes into the run's own memory folder first (used only for the
        # 2026-12-02 check of how much the shared memory folder changed the 25-27 November runs).
        if os.environ.get("SEED_MEMORY"): shutil.copytree(os.environ["SEED_MEMORY"],os.path.join(proj_dir(cwd),"memory"))
    rec={"cond":c,"target":t,"i":i,"rep":rep,"model":model,"fired":[],"first_tool":None}
    try:
        cmd=["claude","-p",p,"--model",model,"--output-format","stream-json","--verbose","--setting-sources","project","--strict-mcp-config","--no-session-persistence","--max-turns",MAX_TURNS,"--disallowedTools","Bash"]
        if EFFORT: cmd+=["--effort",EFFORT]
        pr=subprocess.run(cmd,cwd=cwd,env=CHILD_ENV,capture_output=True,text=True,timeout=int(os.environ.get("TIMEOUT","240")),stdin=subprocess.DEVNULL if ISO else None)
        if MAX_TURNS!="3": rec["max_turns"]=int(MAX_TURNS)
        if EFFORT: rec["effort"]=EFFORT
        if CHILD_ENV is not None: rec["clean_env"]=True
        if ISO:
            mem=read_memory(cwd); rec["memory_files_after"]=len(mem)
            d=os.path.join(RAW,f"claude_{model}",f"{c}__{t}"); os.makedirs(d,exist_ok=True)
            fn=os.path.join(d,f"{t}__{i}__{rep}__{int(time.time()*1000)}.json.gz")
            with gzip.open(fn,"wt") as g: json.dump({"cmd":cmd,"stdout_events":pr.stdout,"stderr":pr.stderr[-20000:],"returncode":pr.returncode,"isolated":True,"memory_after":mem},g)
            rec["raw"]=os.path.relpath(fn,S)
        for l in pr.stdout.splitlines():
            try: e=json.loads(l)
            except Exception: continue
            if e.get("type")=="system" and e.get("subtype")=="init":
                rec["n_skills"]=len(e.get("skills",[])); rec["cc_version"]=e.get("claude_code_version"); rec["model_id"]=e.get("model")
                if ISO:
                    mp=(e.get("memory_paths") or {}).get("auto") or ""
                    rec["memory_own"]=mp.rstrip("/").startswith(proj_dir(cwd)) and "closet-full-of-skills" not in mp
            if e.get("type")=="assistant":
                for b in e.get("message",{}).get("content",[]):
                    if b.get("type")=="tool_use":
                        rec["first_tool"]=rec["first_tool"] or b.get("name")
                        if b.get("name")=="Skill": rec["fired"].append((b.get("input") or {}).get("skill") or json.dumps(b.get("input")))
                        # the agent opened the designated skill's file with Read instead of the Skill tool: recorded, not a hit
                        if b.get("name")=="Read" and f"skills/{t}/SKILL.md" in str((b.get("input") or {}).get("file_path","")): rec["read_target"]=True
            if e.get("type")=="result":
                rec["cost"]=e.get("total_cost_usd"); rec["sub"]=e.get("subtype"); u=e.get("usage",{})
                rec["in_tok"]=(u.get("input_tokens") or 0)+(u.get("cache_creation_input_tokens") or 0)+(u.get("cache_read_input_tokens") or 0)
        if "sub" not in rec: rec["error"]=(pr.stderr or pr.stdout)[-300:]
        elif ISO and not rec.get("memory_own"): rec["error"]="shared or missing memory path"
    except Exception as ex: rec["error"]=repr(ex)[:300]
    finally:
        if iso:   # remove the copy and the per-path data Claude Code created for it (memory is already in the raw log)
            shutil.rmtree(iso,ignore_errors=True)
            pd=proj_dir(cwd)
            if "-closet-iso-" in os.path.basename(pd) and os.path.dirname(pd)==PROJ: shutil.rmtree(pd,ignore_errors=True)
    if ISO: rec["isolated"]=True
    rec["hit"]=t in [x.split(":")[-1] for x in rec["fired"]]
    with lock: f.write(json.dumps(rec)+"\n"); f.flush()
    return rec
with ThreadPoolExecutor(int(os.environ.get("PAR","6"))) as ex: rs=list(ex.map(one,jobs))
print("ran",len(rs),"errors",sum(1 for r in rs if r.get("error")),"cost",round(sum(r.get("cost") or 0 for r in rs),3))
