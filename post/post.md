<!-- A readable copy of the post, made by post/build_md.py. To suggest changes, edit this file in a pull request,
     they are carried over into post/build_post.py, which builds the page. Numbers, tables and charts come from
     the data, so if you think one is wrong, say so in the PR rather than changing the number. -->

![Headline image. A line chart of how often the agent picked the skill a request was written for, with that skill installed alone and then among 20, 220 and 1,020 skills: Claude Fable 5.2 99%, 95%, 88%, 68%; Opus 5.5 94%, 75%, 65%, 33%; Sonnet 90%, 68%, 51%, 27%; Haiku 82%, 42%, 22%, 11% (Claude Code); GPT-6 Sol 100%, 100%, 82%, 12%; GPT-6 Astra 100%, 99%, 83%, 10% (Codex). Some models slip with just 20 skills; alone, the skill is picked most of the time; from about 220 skills the harness starts cutting the skill listing, and the strong models drop too.](images/fig_hero.png)

# A Closet Full of Skills and Nothing to Wear: The More Skills You Install, the Less Often Your Agent Picks the Right One (MCP Tools Hold Up Better)

December 2026

*I installed up to 1,000 skills and ~800 MCP tools in Claude Code and Codex, and measured how often the agent still picked the one each request was written for. This little experiment cost me $198 in OpenAI fees and $636 worth of my Claude limits, so please hear me out :D*

The experiment data: [GitHub repo](https://github.com/galinaalperovich/closet-full-of-skills) with all requests, result records, and scripts to reproduce the experiment.

A skill inspired by this analysis: [Fitting Room](https://github.com/galinaalperovich/fitting-room-skill). It checks whether your Claude Code, Codex or custom agent still picks the right skill or MCP tool when many are installed, and shows which ones get lost (see [a demo report](https://galinaalperovich.github.io/fitting-room-skill/demo-report/report/)).

## Summary

Apparently, installing a skill doesn’t mean your agent will use it. I wanted to see how bad it gets, so I sent 120 natural requests to Claude Code and Codex, each written for one skill, and kept installing more and more skills. Here is what I found:

1. **Skills fade.** Alone, the skill was picked in 82–100% of runs. Among 1,000 others, in 10–33%, and in 68% for the strongest model. [→ Result 1](#result-1)
2. **For most Claude models, just 20 is enough.** This one surprised me: among 20 unrelated skills, Haiku fell from 82% to 42%, Sonnet from 90% to 68%, and even Opus 5.5 from 94% to 75%! Only Fable 5.2 barely moved, from 99% to 95%. [→ Result 1](#result-1)
3. **Past a few hundred skills, the harness quietly cuts the listing.** Of 1,020 skills, Codex listed the first 317, alphabetically. Claude Code kept every name but only 19 descriptions. Both harnesses have a setting that raises the cap, but it didn't help much and won back only 3 to 11 points. [→ Result 2](#result-2)
4. **A bigger model helps, but none is safe.** At every size the order was Haiku, Sonnet, Opus, Fable. Still, even Fable 5.2 went 99%, 95%, 88% and 68% as the skills piled up. [→ Result 1](#result-1)
5. **Most misses are no skill at all, not a wrong one.** The agent uses built-in tools or just writes the answer on its own, and nothing tells you: the answer looks plausible, which opens the door to good old hallucinations. [→ What the agent did instead](#misses)
6. **MCP tools held up better.** Single-step tool selection went from 84–98% alone to 78–86% among 791, in both harnesses. Not bad! [→ Result 3](#result-3)

The experiment has [its limits](#limitations-of-the-experiment). At the end, I share [a few tricks for dealing with this problem](#what-you-can-do-about-it).

<!-- The table of contents is made from the headings. -->

## Problem statement

Agent skills became **the new npm**. A skill is a folder with a `SKILL.md` file: a name, a short description, and instructions the agent reads only when it needs them. The biggest collection I found, [sickn33/agentic-awesome-skills](https://github.com/sickn33/agentic-awesome-skills), has over 3,000, and its README invites you to install them all. One GitHub MCP server alone exposes 149 tools.

Here is what made me curious. The agent chooses a skill from its description, and the descriptions in that one collection add up to about 129K tokens. *The Great Gatsby* is about 72K. No harness sends **two Gatsbys** with every request: Claude Code and Codex both cap the listing. So what happens to the skills that do not fit, and to the ones that do?

Think of it as a harder version of the **needle-in-a-haystack test**. The [original](https://github.com/gkamradt/LLMTest_NeedleInAHaystack) hides one fact in a long document and asks for it. Here the needle is one skill among hundreds, and nobody asks for it: the model has to notice that the request **implicitly** asks for it. A few benchmarks study parts of this problem ([MetaTool](https://arxiv.org/abs/2310.03128), [LongFuncEval](https://arxiv.org/abs/2505.10570), [Liu et al.](https://arxiv.org/abs/2604.04323)), but none shows the full picture of a real harness. What's new in this study:

- **Real harnesses, and what they actually sent.** I captured the listing each harness gave the model, and what the harness does before the model sees anything turned out to matter most.
- **Real skills and MCP tools, side by side, then mixed:** 20 popular targets of each, hidden among up to 1,000 real skills or 791 real tool definitions.
- **Requests that never name the skill**, sent unchanged to every setup.

## Why it matters

I used to think the worst case was the agent picking a wrong skill. It turns out the worst case is **quieter** than that:

- **A skipped skill fails silently.** The agent answers anyway. Ask for Apple’s stock price without calling the finance tool, and you may get **a confident number from the model’s memory**. In my runs, most misses looked exactly like this ([what the agent did instead](#misses)).
- **If you have hard rules or procedures to follow, it gets worse.** When the skill that holds your procedure is skipped, the agent makes up the steps itself, right in the sequence that had to be followed exactly. “We installed the skill and hoped for the best” is not convincing for an audit trail.
- **It is hard to catch.** Nothing errors, and it happens on some requests and not on others, so it rarely shows up in a quick test. Usually you find out only when someone reports a wrong result and you go through the logs.
- **One skipped skill can skip a whole recipe.** Imagine a skill that says: “run the linter, then the tests, then open the pull request.” Skip the skill, and all three steps are left to chance.
- **Skipping a skill has a real cost.** In [Uber’s tests](https://www.uber.com/us/en/blog/optimizing-ubers-agent-skills/), sessions without its warehouse-query skill hit six times as many tool errors and took 31% longer. And slower is the mild case: depending on how sensitive your application is, a skipped skill can mean wrong answers, a broken brand voice, a skipped business-critical step, damage to reputation, or even legal trouble.
- **It takes an everyday setup, not an extreme one.** [One Claude Code issue](https://github.com/anthropics/claude-code/issues/81081) reports 27 of 36 project skills reaching the model with only a name, and a recent [Uber](https://www.uber.com/us/en/blog/optimizing-ubers-agent-skills/) post says it has more than 5,000 skills in its internal marketplace, with 100 enabled for each employee by default.

## Quick background: How an agent picks a skill or a tool

A **skill** is a folder of instructions that teaches the agent *how* to do something. An **MCP tool** is a function on a server that *does* one thing, such as creating an issue.

**Loading a skill is itself a tool call.** Claude Code calls its `Skill` tool, Codex reads the file with a shell command such as `cat .agents/skills/pdf/SKILL.md`. That first call is what I count as “selected” (for Codex, a command naming the skill’s `SKILL.md`).

A skill and a tool reach the model differently. Skills sit in one listing of names and descriptions, sent with every request. MCP tools are listed by name only, and the model fetches a full definition on demand.

![Diagram. The model gets the request together with the skill listing, which holds every skill's name and description within a capped budget, and the MCP tools, which Claude Code lists by name and loads in full on demand. The model then loads a skill, which is a tool call that returns instructions, calls an MCP tool, or uses only built-in tools such as search, read and shell.](images/fig_how.png)

*Figure 1. How a request reaches a skill or a tool, with MCP tools handled the way Claude Code does it.*

Between installing a skill and the skill doing its job there are four stages:

1. **Installed.** The skill folder or MCP server is on disk and enabled.
2. **Listed.** The harness fits names and descriptions into a budget: [1% of the context window in Claude Code](https://code.claude.com/docs/en/skills.md), [2% in Codex](https://learn.chatgpt.com/docs/build-skills). **Checked afterwards.**
3. **Selected.** The model loads the skill or calls the tool. **Measured here.**
4. **Used.** The instructions are followed and the task gets done. Not measured.

## The experiment setup

![Diagram of the experiment. One request, written for one target skill or tool, is sent in four setups: the target alone, the 20 targets together, about 220 installed, and all of them (1,020 skills or 791 tools). Each run goes to Claude Code with Haiku, Sonnet, Opus or Fable, or to Codex with GPT-6 Astra or GPT-6 Sol. The score is the share of requests where the agent picked the target.](images/fig_setup.png)

*Figure 2. The same request in four setups, from the target alone to 1,000 other skills (or 791 tools).*

I needed two things: targets, and a crowd to hide them in.

- **Targets:** 20 well-known skills ([Anthropic’s](https://github.com/anthropics/skills) pdf, xlsx, pptx and docx, [Matt Pocock’s](https://github.com/mattpocock/skills) tdd and grill-me, and others, full list in [Appendix A](#appendix-a)) and 20 everyday MCP tools, such as creating a GitHub issue or getting a stock price.
- **The crowd:** 1,000 other real skills, drawn at random from [sickn33/agentic-awesome-skills](https://github.com/sickn33/agentic-awesome-skills), and 771 other real tool definitions, making 791 tools from 71 servers ([GitHub](https://github.com/github/github-mcp-server), [Chrome DevTools](https://github.com/ChromeDevTools/chrome-devtools-mcp), [Playwright](https://github.com/microsoft/playwright-mcp), and 68 from [LiveMCPBench](https://github.com/icip-cas/LiveMCPBench)).

For each target an LLM wrote six realistic requests with no explicit invocation: no `/pdf`, no “use the pdf skill” ([all requests](https://github.com/galinaalperovich/closet-full-of-skills/blob/main/skills/prompts.json)).

*Table 1. Example requests. Every target had six like these.*

| Target | Example requests |
|---|---|
| `pdf` skill | “Merge invoice-jan.pdf and invoice-feb.pdf in this folder into a single file.” |
| `seo-audit` skill | “Why did our organic traffic drop last month?” |
| `grill-me` skill | “Grill me on this plan before I start building.” |
| `github.create_issue` tool | “Open an issue in acme/webapp saying the login button is broken on Safari.” |

Each request ran in four setups:

1. **Alone:** only the target, plus what the harness ships (20 built-in skills in Claude Code, 5 in Codex).
2. **20:** all 20 targets together.
3. **~220:** the 20 plus 200 from the crowd.
4. **All:** the 20 plus the whole crowd: 1,000 skills, or 771 tools.

Six configurations ran them: Haiku, Sonnet, Opus 5.5 and Fable 5.2 in Claude Code (v2.1.332, at its default medium effort), and GPT-6 Astra and GPT-6 Sol (medium reasoning) in Codex CLI (v0.160.0). Fable and Astra are the top models of the two families, and Sol is Astra’s sibling at a fifth of the price.

Four details matter for reading the numbers:

1. **Fake skill bodies.** Each skill keeps its real name and description, but its instructions are one line: “reply with one short sentence” (I only needed to know whether the skill was called). MCP tools keep their real definitions and answer every call with “Done.”
2. **A fresh folder for every run, and a plain terminal.** The folder holds only the installed skills, and sits outside any git repository, so nothing carries over: no memory notes from earlier runs, no project instructions, no git history. Claude Code is started the way a terminal user starts it. Both matter: started from the Claude desktop app, Claude Code gets extra built-in skills and tools, and inside a git repository it shares memory notes between runs and tells the model about the repository.
3. **Short observation window.** Claude Code was capped at 3 turns for skill requests and 8 for tool requests. Codex has no turn cap.
4. **Scoring.** For skills, a hit is exactly the designated skill. For tools, it is the designated tool **or one I listed beforehand as equivalent**, such as another server’s tool for the same job. Result 3 gives both counts. Other picks were rated later by a separate Claude session ([prompt and rules](https://github.com/galinaalperovich/closet-full-of-skills/blob/main/analysis/alt_judge_prompt.md)).

**How to read the numbers.** Each configuration got 120 skill requests and 120 tool requests (GPT-6 Astra: the skill requests only). In total that is 7,590 runs: 6,030 in Claude Code, on my Claude subscription ($636 at API list prices, nothing extra to pay), and 1,560 in Codex, on a paid OpenAI API key ($198), because my ChatGPT subscription kept hitting its rate limits. Brackets are 95% confidence intervals from resampling requests. The limits are in [Limitations](#limitations-of-the-experiment), and all details in the [methodology](https://github.com/galinaalperovich/closet-full-of-skills/blob/main/METHODOLOGY.md).

## Result 1: Skills fade

*Table 2. Share of requests where the agent picked the designated skill, with 95% CIs. Haiku, Sonnet, Opus and Fable ran in Claude Code. GPT-6 Astra and GPT-6 Sol ran in Codex.*

| Model | Harness | Skill alone | 20 skills | ~220 skills | 1,020 skills |
|---|---|---|---|---|---|
| Haiku | Claude Code | 82% [74–88] | 42% [33–50] | 22% [14–29] | 11% [6–17] |
| Sonnet | Claude Code | 90% [84–95] | 68% [60–77] | 51% [42–59] | 27% [19–35] |
| Opus | Claude Code | 94% [89–98] | 75% [68–82] | 65% [57–73] | 33% [25–42] |
| Fable | Claude Code | 99% [98–100] | 95% [91–98] | 88% [81–93] | 68% [59–76] |
| GPT-6 Astra | Codex | 100% [97–100] | 99% [98–100] | 83% [77–89] | 10% [5–16] |
| GPT-6 Sol | Codex | 100% [97–100] | 100% [97–100] | 82% [76–89] | 12% [6–18] |

![Headline image. A line chart of how often the agent picked the skill a request was written for, with that skill installed alone and then among 20, 220 and 1,020 skills: Claude Fable 5.2 99%, 95%, 88%, 68%; Opus 5.5 94%, 75%, 65%, 33%; Sonnet 90%, 68%, 51%, 27%; Haiku 82%, 42%, 22%, 11% (Claude Code); GPT-6 Sol 100%, 100%, 82%, 12%; GPT-6 Astra 100%, 99%, 83%, 10% (Codex). Some models slip with just 20 skills; alone, the skill is picked most of the time; from about 220 skills the harness starts cutting the skill listing, and the strong models drop too.](images/fig_hero.png)

*Figure 3. The same numbers as the chart at the top. GPT-6 Sol is the dashed line, almost on top of GPT-6 Astra. 120 runs per point.*

**Take #1:** **For Haiku, Sonnet and Opus, the decline is already there at 20.** These are 20 skills about different things: PDFs, SEO, TDD, animation. Still, Haiku fell from 82% to 42%, Sonnet from 90% to 68%, and Opus from 94% to 75%. I expected trouble at a bit higher number than **20**. See the skill-by-skill results in [Appendix E](#appendix-e).

**Take #2:** **A stronger model helps at every size, but none is immune.** I hoped a stronger model would fix it. It helps: at every size the order is Haiku, Sonnet, Opus, Fable. Opus 5.5 went 94%, 75%, 65% and 33%, against Sonnet’s 90%, 68%, 51% and 27%, a gap that is clear of the noise only at ~220 skills. Fable 5.2 is far ahead of both and still loses: 99%, 95%, 88% and 68%. With 1,020 skills installed, the best model I tested missed almost one request in three!

**Take #3:** **In Codex, the model made no difference.** I thought the cheaper model would do worse. It drew the same curve as GPT-6 Astra: 100%, 100%, 82% and 12%, next to 100%, 99%, 83% and 10%.

### When the designated skill was not picked, what did the agent do instead?

![Stacked bars at 1,020 skills, in percent: designated skill, equivalent alternative, other alternative, no skill detected and finished, no skill detected and hit the turn limit. Haiku: 11, 0, 2, 25, 62. Sonnet: 27, 2, 1, 40, 30. Opus: 33, 2, 2, 18, 45. Fable: 68, 5, 2, 14, 11. GPT-6 Astra: 10, 10, 14, 66, 0. GPT-6 Sol: 12, 14, 10, 64, 0.](images/fig_misses.png)

*Figure 4. Outcomes with 1,020 skills. Hatched: the run hit Claude Code’s 3-turn limit. “No skill detected”: no `Skill` call in Claude Code, in Codex, no command naming a `SKILL.md` (reads of Codex’s own skills under `skills/.system/` are not detected).*

**Take #4:** **Most misses are no skill at all, not a wrong one.** I thought the model would pick wrong skills. Instead, most misses were runs where no skill was detected at all: the agent used its built-in tools or simply answered as is.

When the agent did pick another skill, I wanted to know whether that was a fair substitute, such as a near-duplicate (`seo` for `seo-audit`), or a wrong turn. A separate Claude session rated every such pick blind, without knowing which model made it or how often, as equivalent, a reasonable first step, related, or inappropriate, following written rules ([prompt and rules](https://github.com/galinaalperovich/closet-full-of-skills/blob/main/analysis/alt_judge_prompt.md)).

- **Haiku:** 105 of its 107 misses had no skill, and 75 of those hit the 3-turn limit, so a longer window might have caught later picks.
- **Sonnet:** 48 of its 88 misses ended normally, with no skill. Another 36 ran out of turns.
- **Opus:** 75 of its 80 misses had no skill, and 54 of those hit the 3-turn limit, mostly after searching the folder for the files the request named.
- **Fable:** 30 of its 39 misses had no skill, and 9 picked a different one. 6 of those were rated equivalent, which would make its rate 72%, not 68%.
- **GPT-6 Astra and GPT-6 Sol:** about a quarter of their misses picked a different skill. Counting the ones rated equivalent (12 and 17) would make their rates 20% and 26%, not 10% and 12%.

Is the 3-turn limit to blame? Not much. In a separate check I gave Sonnet and Opus 8 turns at 1,020 skills. No run hit the limit any more, and the rate rose by only 4 points for both, a gain within noise.

One more kind of miss is easy to overlook. Sometimes the agent found the skill’s file on disk and opened it with `Read` instead of loading the skill. Haiku did this in 16 runs across the four setups, the other three models in 3 together. I count these as misses for Claude Code.

## Result 2: What the model actually saw

At this point, I had a curve and no explanation. Was the listing cut, or did the model choose badly from a full one? So I pointed every skills setup at a stand-in server that records **what each harness actually sends**, with no model called ([scripts and results](https://github.com/galinaalperovich/closet-full-of-skills/tree/main/listing)).

*Table 3. What the skill listing contained in each setup. Both harnesses also list some of their own built-in skills, which is why 20 installed skills give 34 and 24 entries. Claude Code listed the same entries and descriptions before and after the runs, whatever the model.*

| Setup | Claude Code (also lists 14 skills of its own) | Codex (also lists 4 skills of its own) |
|---|---|---|
| Alone | the target, with its full description | the target, with its full description |
| 20 skills | all 34 entries, full descriptions | all 24 entries, full descriptions |
| ~220 skills | 234 names, only 108 with a description | all 224, each description cut to about 30 characters |
| 1,020 skills | 1,034 names, only 19 with a description | only 321 entries, in alphabetical order, names only: 3 of the 20 targets |

**Take #5:** **At 20 skills, nothing was cut**, so the drop there is the model’s own choice. Everything after that is a different story: **the model was choosing from a listing that the harness had already cut.**

### One skill, three listings

This example made it clear what's going on. Take `frontend-design` and its six requests, such as “Build a landing page for my design studio. I don’t want it to look generic.”

*Table 4. The same skill, the same six requests; only the listing changed. ✓ the agent picked `frontend-design`, ✗ it did not, one mark per request. At 20 skills both harnesses listed it as `frontend-design: Guidance for distinctive, intentional visual design when building new UI…`.*

| Model | 20 skills: the full description was listed | 1,020 skills: Claude Code listed only the name, Codex did not list it |
|---|---|---|
| Haiku (Claude Code) | ✓✗✗✗✓✗ 2 of 6 | ✗✗✗✗✗✗ 0 of 6 |
| Sonnet (Claude Code) | ✓✓✓✓✓✓ 6 of 6 | ✗✗✗✗✗✗ 0 of 6 |
| Opus (Claude Code) | ✓✓✓✓✓✓ 6 of 6 | ✓✗✗✗✓✗ 2 of 6 |
| Fable (Claude Code) | ✓✓✓✓✓✓ 6 of 6 | ✓✓✓✓✓✓ 6 of 6 |
| GPT-6 Astra (Codex) | ✓✓✓✓✓✓ 6 of 6 | ✗✗✗✗✗✗ 0 of 6 |
| GPT-6 Sol (Codex) | ✓✓✓✓✓✓ 6 of 6 | ✗✗✗✗✗✗ 0 of 6 |

**Take #6:** **Same skill, same requests, different listing.** In Claude Code the skill became a bare name among 31 other names built with the word “frontend” or “design”, and in Codex it was never offered.

### Codex: first shorter list, then gone

- **At ~220 skills,** Codex keeps every skill but cuts each description to about 30 characters. GPT-6 Astra still picked the right skill in 83% of requests: a name and five words were nearly enough.
- **At 1,020 skills,** it listed only 321 entries, **alphabetically** (!!!) up to “developer-listening”, with no descriptions. Of the 20 targets, only `animate`, `caveman` and `copywriting` made it in.

**Take #7:** **In Codex, the cliff is the alphabet.** Those three account for 11 of GPT-6 Astra’s 12 hits at 1,020 skills and 11 of GPT-6 Sol’s 14. So the Codex cliff is the alphabet, not a model choosing badly.

Well, if your skill is called `zebra-something` and you use GPT models in Codex, I have bad news for you!

### Claude Code: every name, few descriptions

**Take #8:** **Claude Code never drops a skill, but it drops descriptions.** The listing stops growing at about 30,000 characters, already at ~220 skills. At 1,020, only 19 of 1,034 entries had a description, and only 6 of my 20 targets were among them. So the model mostly chooses from **bare names**. How much a model makes of a bare name is where they differ: 11% for Haiku, 27% for Sonnet, 33% for Opus, 68% for Fable.

**Take #9:** **Which descriptions survive? The ones you have used.** I noticed that the few surviving descriptions were skills I had already used, and it was not a coincidence. Claude Code records how often and how recently you used each skill, across all your projects. My runs had used the targets a lot by then, which is why 6 of them kept a description at 1,020 skills and all 20 did at ~220. In a separate capture I tried two other records:

- **A clean record, 1,020 skills:** none of the 20 targets had a description.
- **A record seeded with uses of `seo-audit` and `pdf`:** exactly those two got theirs back.

### Can you just raise the cap?

Yes, both harnesses have a setting, so I ran the 1,020-skill setup again with the budget at its limit:

*Table 5. The listing budget, the setting that raises it, and what raising it did at 1,020 skills (120 requests per model, listings captured with no model called).*

|  | Claude Code | Codex |
|---|---|---|
| Default budget for the skill listing | 1% of the context window | 2% of the context window |
| Setting that raises it | `skillListingBudgetFraction` in settings, or the `SLASH_COMMAND_TOOL_CHAR_BUDGET` environment variable | `skills.max_context_tokens` in `config.toml` |
| How far it goes | up to the whole context window | 10,000 tokens at most |
| Listing at 1,020 skills, default | 1,034 names, 19 with a description | 321 names, no descriptions, 3 of the 20 targets |
| Listing at 1,020 skills, setting raised | all 1,034 with a description, about 187,000 characters in every request | 618 names, still no descriptions, 9 of the 20 targets |
| Designated skill picked at 1,020 skills, default → raised | Haiku **11% → 14%**<br>Sonnet **27% → 38%**<br>Opus **33% → 43%**<br>Fable **68% → 75%** | GPT-6 Sol **12% → 41%** |

- **Take #10:** **In Claude Code, the full listing gave back 3 to 11 points.** Not what I hoped for. Haiku went from 11% to 14%, Sonnet from 27% to 38%, Opus from 33% to 43%, and Fable from 68% to 75%. All still far from their 82%, 90%, 94% and 99% with the skill alone. So the cut explains part of the loss, and **a thousand full descriptions are their own kind of haystack**.
- **As you might guess, it is not free** ([Appendix D](#appendix-d)). The descriptions travel with every request: at list prices, a Sonnet run went from $0.09 to $0.32, and a Fable run from $0.35 to $1.24.
- **In Codex, the maximum only moves the cliff.** The list runs about twice as far into the alphabet, to “maxia”, so 9 targets are offered instead of 3. GPT-6 Sol picked the right skill in 36 of 54 requests for those nine, and in 13 of 66 for the other eleven.

One run per request, because a Fable run with a thousand full descriptions costs $1.24 and my weekly limits are not bottomless either. So read these as directions, not precise sizes.

### What this means for your skills

- **The name does most of the work.** In a big collection it is often all the model gets, so name a skill with the words people will actually type ([Trick #4](#trick-naming)).
- **A new skill starts at the back of the queue.** In Claude Code, used skills keep their descriptions. Calling a new one by name is the obvious way in ([Trick #5](#trick-search)).
- **In Codex, past about 320 skills, the end of the alphabet does not exist** (about 620 at the maximum budget). Beyond that, the only fix I know is fewer skills ([Trick #3](#trick-enable-less)).

Which of the 20 skills survived is in [Appendix E](#appendix-e).

## Result 3: MCP tools hold up better

Then I repeated the design with 20 everyday MCP tools (each served from its real published definition) and expected the same collapse.

**Take #11:** **To my surprise, the tools held up, in both harnesses.** With the target tool alone, the agent picked it for 84% (Haiku), 98% (Sonnet), 93% (Opus), 91% (Fable) and 96% (GPT-6 Sol) of the single-step requests. With all 791 tools installed, for 78%, 83%, 82%, 86% and 81%. Skills, remember, fell to 11%, 27%, 33%, 68% and 12%.

![Line chart for the target alone, 20, about 220 and all installed. Skills, solid lines: Fable 99, 95, 88, 68, Opus 94, 75, 65, 33, Sonnet 90, 68, 51, 27, Haiku 82, 42, 22, 11, GPT-6 Sol 100, 100, 82, 12 percent. Single-step MCP tools, dashed: Fable 91, 86, 86, 86, Opus 93, 87, 86, 82, Sonnet 98, 83, 84, 83, Haiku 84, 79, 78, 78, GPT-6 Sol 96, 78, 86, 81 percent.](images/fig_fade.png)

*Figure 5. Skills (solid) against the 15 single-step MCP tool targets (dashed), with 95% CIs. Haiku, Sonnet, Opus and Fable ran in Claude Code, GPT-6 Sol in Codex. The buttons show or hide each kind; the chart opens with the tools only. Different tasks and scoring rules, the x axis is not to scale.*

**Take #12:** **The tools did lose a little, but nothing like skills.** From the target alone to all 791 tools, the models lost 6 to 14 points on these requests. With 1,020 skills, they lost 32 to 88 points.

**Take #13:** **Counted strictly, tools lose more, and still less than skills.** A tool hit counts the designated tool or an equivalent one, and with 791 tools installed there are many equivalents: the GitHub server’s newer tool for writing issues, a column chart for a bar chart. If I count only the exact designated tool, the rate with all 791 tools is 57%, 59%, 62%, 62% and 70%, so the drop from the tool alone is 26 to 39 points. For Claude Code that is a lower bound, because I stop a run at the first accepted call. On this stricter count tools still lost less than skills for every model, but for Fable only just: 29 points against 32. For skills, equivalents are rarer: counting the skills rated equivalent adds at most 14 points at 1,020 skills.

*Table 6. Share of single-step tool requests where the agent called the designated tool (or an equivalent one), with 95% CIs.*

| Model | Harness | Tool alone | 20 tools | ~220 tools | All 791 tools |
|---|---|---|---|---|---|
| Haiku | Claude Code | 84% [77–91] | 79% [70–87] | 78% [69–86] | 78% [69–87] |
| Sonnet | Claude Code | 98% [94–100] | 83% [76–91] | 84% [77–91] | 83% [76–90] |
| Opus | Claude Code | 93% [88–98] | 87% [79–93] | 86% [78–92] | 82% [73–90] |
| Fable | Claude Code | 91% [84–97] | 86% [78–92] | 86% [78–92] | 86% [78–92] |
| GPT-6 Sol | Codex | 96% [91–99] | 78% [69–86] | 86% [78–92] | 81% [73–89] |

**Take #14:** **Neither harness sends all the tool definitions.** Claude Code lists MCP tools by name and has the model look a definition up with `ToolSearch`. Codex goes further: its first request named no MCP tool at all, only a tool for searching them. That is the main difference from skills, where everything hangs on one listing ([why that matters](#why)).

Five of the 20 tools need a first step, such as opening a page before a screenshot, and a tool for that exists only in the two larger setups. There the agent took both steps in 90% of requests (271 of 300). I keep these five out of the curve.

## Result 4: Skills and tools together

Real agents have both skills and MCP tools. So I installed both kinds together, in two sizes: a small mix of **100 skills and 437 tools**, and a large mix of **400 skills and all 791 tools**. The requests were the same kind as before, each written for one skill or one tool. Haiku, Sonnet and Opus ran this part.

*Table 7. Share of requests where the agent picked the designated skill or tool, with skills and tools installed together (highlighted rows). Grey rows: the same models with only skills or only tools installed, for comparison. Tool requests: the 15 single-step targets. The mixes have five more skill targets, from trending repos.*

| Installed | Haiku | Sonnet | Opus |
|---|---|---|---|
| Requests written for a skill: was the skill picked? |  |  |  |
| Only that skill | 81% | 91% | 95% |
| **Small mix:** 100 skills + 437 tools | **23%** | **75%** | **66%** |
| **Large mix:** 400 skills + 791 tools | **15%** | **65%** | **56%** |
| For comparison, skills only: ~220 skills | 22% | 51% | 65% |
| For comparison, skills only: 1,020 skills | 11% | 27% | 33% |
| Requests written for a tool: was the tool picked? |  |  |  |
| Only that tool | 84% | 98% | 93% |
| **Small mix:** 100 skills + 437 tools | **78%** | **80%** | **78%** |
| **Large mix:** 400 skills + 791 tools | **76%** | **79%** | **76%** |
| For comparison, tools only: all 791 tools | 78% | 83% | 82% |

**Take #15:** **Tools held up about as well as on their own.** With the large mix, the designated tool was picked in 76%, 79% and 76% of requests, a few points below the 78%, 83% and 82% with the tools only.

**Take #16:** **Skills did not fall further.** With 400 skills plus all the tools, Sonnet and Opus picked the skill far more often than with 1,020 skills and no tools, and Haiku stayed as low as before.

**Take #17:** **The listing explains it again.** In both mixes all 20 targets from Result 1 kept their descriptions, as they did at ~220 skills, while at 1,020 skills only 6 did. The mixes also used a different set of extra skills, so I can’t say the tools helped or hurt.

When the agent skipped the skill, it rarely reached for an MCP tool instead (44 of 450 misses). It mostly **used only built-in tools** (335 of 450): “Merge invoice-jan.pdf and invoice-feb.pdf” became two `Glob` searches in the folder and “I couldn’t find the files”.

## Why do skills fade while tools hold up?

![Forest plot of paired changes versus the target alone, in percentage points, with 95% confidence intervals, one block per model, at 20, about 220 and all installed. Haiku: skills -40, -60, -71, MCP tools -6, -7, -7. Sonnet: skills -22, -39, -63, MCP tools -14, -13, -14. Opus: skills -19, -29, -61, MCP tools -7, -8, -11. Fable: skills -4, -12, -32, MCP tools -6, -6, -6. GPT-6 Astra: skills -1, -17, -90, MCP tools not measured. GPT-6 Sol: skills +0, -18, -88, MCP tools -18, -10, -14.](images/fig_forest.png)

*Figure 6. Change from the target alone, in percentage points, with 95% CIs, model by model. Filled dots: skills, 120 requests. Hollow dots: single-step MCP tools, 90 requests. GPT-6 Astra ran the skills experiment only.*

I can’t open the models and look inside, but four explanations fit what I saw. The first is measured, the other three are my guesses:

1. **Skills lose their descriptions, but tools can be searched.** A skill listing is like **a restaurant menu printed on one page**: the more dishes, the smaller the print. Tools are more like asking the waiter: the model searches and gets the full definition back. Retrieving a few tools instead of listing them all raised selection from 13.6% to 43.1% in [RAG-MCP](https://arxiv.org/abs/2505.03275).
2. **Tools match the words of a request, and skills match its meaning.** A tool name is a verb the request nearly repeats (`create_issue`). A skill describes a workflow in broad words its neighbours share ([NoLiMa](https://arxiv.org/abs/2502.05167), [Context Rot](https://research.trychroma.com/context-rot)).
3. **An action needs a tool, but a goal does not.** “Open an issue” cannot be done without the GitHub tool. “Rewrite the copy on our homepage” can ([MetaTool](https://arxiv.org/abs/2310.03128)).
4. **Models have simply practised tools longer.** Tool calling has been part of model training for years, while skills are a much newer idea. My guess is that post-training has not caught up with skills yet, so the habit of checking the skill list first is weaker than the habit of calling a tool.

A toy calculation of the dilution idea is in [Appendix C](#appendix-c).

## What you can do about it

### [Trick #1] Check what is actually exposed

In Claude Code, `/context` shows the size of your skill listing and [`/doctor` estimates what the listing costs and names its biggest contributors](https://code.claude.com/docs/en/skills.md). When the listing overflows, Claude Code only writes a warning to its debug log (`claude --debug`). In my Codex runs I saw no warning at all. Since November 2026, [MCP servers can ship skills too](https://claude.com/resources/articles/skills-over-mcp-tasks-and-more), so your listing can grow without you installing anything. This is the first thing I would check.

### [Trick #2] Raise the listing budget, if you can afford it

- **Claude Code:** [`skillListingBudgetFraction`](https://code.claude.com/docs/en/settings-reference#skilllistingbudgetfraction) in your settings (default `0.01`), or the environment variable [`SLASH_COMMAND_TOOL_CHAR_BUDGET`](https://code.claude.com/docs/en/env-vars.md) in characters ([how the listing budget works](https://code.claude.com/docs/en/skills.md)).
- **Codex:** `skills.max_context_tokens` in `config.toml`, up to 10,000 ([Codex documentation on skills](https://learn.chatgpt.com/docs/build-skills)).

It helped less than I hoped ([Result 2](#raise-the-cap)), and every request carries the longer listing. It makes sense when you are a little over the budget, not ten times over.

### [Trick #3] Enable less, per project

If I had to pick one trick, this is it. Enable plugins per project, turn off unused skills with `/skills`, and if you only need `pdf` from a 3,000-skill collection, install `pdf`. [Uber](https://www.uber.com/us/en/blog/optimizing-ubers-agent-skills/) points the same way: it keeps about 100 skills always on out of 5,000, and its tests found that removing words, and sometimes whole skills, can help.

### [Trick #4] Name skills so they survive a cut listing

When the listing is cut, the name is often all the model gets ([Result 2](#result-2)). So the name has to do the description’s job.

- **Name the action and the object.** `merge-pdfs` tells the model when to use it. `pdf-toolkit` or `helper` does not. In my sample, names that say exactly what the skill makes (`json-canvas`, `pptx`, `xlsx`, `docx`) held up best, though `pdf` did not.
- **Use a word nobody else uses.** At 1,020 skills, `seo-audit` sat among 16 other names with “seo” in them. It even kept its description, and Sonnet still picked it in 0 of 6 runs.
- **In Codex, the alphabet matters.** Past its budget, Codex lists skills alphabetically and drops the rest: at 1,020 skills it stopped at “developer-listening”. A skill that has to be found should not start with a z. This works around one harness’s cut, it is not a fix.
- **Split fat skills into smaller, specific ones** (untested). A skill that does five things gets a vague name, and once the listing is cut, the name may be all the model sees. Each split adds an entry to the listing, so split only skills that really do different things.

### [Trick #5] Try other ways to discover and invoke (untested here)

- **Name the skill in the request.** If a skill must run, say so: type `/skill-name` or write “use the pdf skill” instead of hoping the agent finds it. My test requests never did this on purpose, which is exactly when skills get lost.
- **Use a router skill or a hook.** [A hook that makes Claude evaluate skills before answering](https://scottspence.com/posts/how-to-make-claude-code-skills-activate-reliably) took skill activation from about 50% to 100% in [Scott Spence’s tests](https://scottspence.com/posts/measuring-claude-code-skill-activation-with-sandboxed-evals) with Sonnet 4.5 (22 prompts, two runs). [Uber](https://www.uber.com/us/en/blog/optimizing-ubers-agent-skills/) keeps about 100 skills on by default and uses a `find-skills` skill to search the other 5,000.
- **Search instead of listing.** In your own agent, use the Claude API’s [tool search tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool), or embed the descriptions and retrieve the closest few.

## Try the new skill I’ve built: Fitting Room

I packaged the analysis from this article as a skill you can run on your own setup: [Fitting Room](https://github.com/galinaalperovich/fitting-room-skill). It runs your agent on real requests, first with only the right skill installed and then with your whole collection, and shows which skills it stops picking ([here is a demo report](https://galinaalperovich.github.io/fitting-room-skill/demo-report/report/)). Yes, a skill that checks whether your skills get picked. Let’s hope your harness picks it!

## Limitations of the experiment

This is obviously not a benchmark but a small weekend experiment. Here is what it cannot show:

1. **Selection, not quality.** A run without the skill can still produce a fine answer.
2. **Selected means the agent tried to load it.** I counted the first call that loads the skill: Claude Code’s `Skill` call, or a Codex command naming the skill’s `SKILL.md`. I did not check that the skill actually loaded.
3. **Reading the skill’s file is not a hit.** In Claude Code I count only a `Skill` call. An agent that opened the designated skill’s file with `Read` counts as a miss (Result 1), although in Codex that same act is how a skill gets loaded.
4. **Tool hits count equivalents**, skill hits do not. Result 3 gives the tool numbers both ways.
5. **The listing was captured around the runs**, not inside them: before, between and after, with no model called. The entries and the described skills were the same each time.
6. **The usage record is mine.** Past ~220 skills, Claude Code keeps descriptions for skills it has seen used, and my test runs had used the targets a lot. With a clean record fewer targets keep a description (Result 2), so a new user would likely see lower numbers at ~220 skills and above.
7. **The folder is not quite empty.** It holds the installed skill folders, so a file search can come across a skill’s file. The shell is turned off in Claude Code, while Codex has a read-only one.
8. **Few samples.** One run per request, one random draw of extra skills and six LLM-written requests per target. The confidence intervals cover the choice of requests, not the draw of extra skills or the request wording.
9. **Configurations, not models.** Models can be compared inside one harness, not across the two.
10. **Default settings, and one way of starting the agent.** Claude Code ran at its default medium effort, started from a plain terminal. Both move the numbers. In separate checks at 20 skills, high effort raised Opus’s rate by 7 points, and starting Claude Code from the Claude desktop app, which adds 4 built-in skills and 3 tools, lowered it by 12 points (Sonnet’s by 5). Expect different numbers in a different setup or Claude Code version.
11. **Thinner data for Fable and Codex.** Fable and the Codex models had no mixed setups, and GPT-6 Astra ran the skills experiment only.

The [full methodology](https://github.com/galinaalperovich/closet-full-of-skills/blob/main/METHODOLOGY.md), all data, and all scripts are in [the GitHub repo](https://github.com/galinaalperovich/closet-full-of-skills).

## Conclusion

I started with a simple question: what happens if I install a thousand skills and tools, will it get more capable? And found a surprising gap between installing a skill and having it picked. Here is the whole story, take by take:

- [**Take #1:**](#take-1) With just 20 unrelated skills installed, Haiku, Sonnet and Opus already picked the right skill less often.
- [**Take #2:**](#take-2) A stronger model helps at every size, but none is immune.
- [**Take #3:**](#take-3) In Codex, the cheaper model did as well as the bigger one.
- [**Take #4:**](#take-4) Most misses are no skill at all, not a wrong one: the agent just does the work itself.
- [**Take #5:**](#take-5) At 20 skills nothing was cut from the listing, so that first drop is the model’s own choice.
- [**Take #6:**](#take-6) Past that, the same skill is picked when its description is listed and lost when only its name is.
- [**Take #7:**](#take-7) In Codex, past its budget, the cliff is the alphabet.
- [**Take #8:**](#take-8) Claude Code never drops a skill, but it drops descriptions.
- [**Take #9:**](#take-9) The descriptions that survive belong to the skills you have used before.
- [**Take #10:**](#take-10) Raising the listing budget gave back only 3 to 11 points.
- [**Take #11:**](#take-11) MCP tools held up much better, in both harnesses.
- [**Take #12:**](#take-12) They lost a little, but nothing like skills.
- [**Take #13:**](#take-13) Counted strictly, tools lose more, and still less than skills.
- [**Take #14:**](#take-14) Neither harness sends all the tool definitions: tools get searched, skills get listed.
- [**Take #15:**](#take-15) With skills and tools installed together, the tools still held up.
- [**Take #16:**](#take-16) And skills did not fall further when tools were added.
- [**Take #17:**](#take-17) The listing explains it again: what the model could read decided what it picked.

These are the tricks you can try to fix it:

- [**Trick #1:**](#trick-check) Check what is actually exposed: the size of your skill listing, and whether descriptions get dropped.
- [**Trick #2:**](#trick-budget) Raise the listing budget, if you can afford the longer requests.
- [**Trick #3:**](#trick-enable-less) Enable fewer skills, per project.
- [**Trick #4:**](#trick-naming) Name skills so they survive a cut listing: the action, the object, a word nobody else uses.
- [**Trick #5:**](#trick-search) Make the skill easy to find: name it in the request, add a router skill or hook, or search instead of listing.

After this post, I still install skills. I just stopped assuming they are used...

Thanks for reading! Congrats if you made it to the end. If you run the check on your own setup, tell me what you got. And if you spot a mistake, please share in comments!

## Appendix A: The 20 target skills

*Table 8. The 20 target skills, where they come from, and one of their six requests.*

| # | Skill | From | What it does | One of its six requests |
|---|---|---|---|---|
| 1 | `pdf` | [anthropics/skills](https://github.com/anthropics/skills) | Read, merge, split and edit PDF files | “Merge invoice-jan.pdf and invoice-feb.pdf in this folder into a single file.” |
| 2 | `xlsx` | [anthropics/skills](https://github.com/anthropics/skills) | Create and edit spreadsheets | “Open sales.xlsx and add a column with the month-over-month growth.” |
| 3 | `pptx` | [anthropics/skills](https://github.com/anthropics/skills) | Create and edit PowerPoint decks | “Make a 10-slide pitch deck for my coffee subscription startup as a PowerPoint file.” |
| 4 | `docx` | [anthropics/skills](https://github.com/anthropics/skills) | Create and edit Word documents | “Write up these meeting notes as a Word document with headings.” |
| 5 | `webapp-testing` | [anthropics/skills](https://github.com/anthropics/skills) | Test local web apps with Playwright | “My app is running on localhost:3000. Check that the login form actually works.” |
| 6 | `mcp-builder` | [anthropics/skills](https://github.com/anthropics/skills) | Guide to building MCP servers | “I want to build an MCP server that exposes our internal ticketing API to Claude.” |
| 7 | `frontend-design` | [anthropics/skills](https://github.com/anthropics/skills) | Distinctive visual design for UI | “Build a landing page for my design studio. I don’t want it to look generic.” |
| 8 | `tdd` | [mattpocock/skills](https://github.com/mattpocock/skills) | Test-driven development | “Add a discount code feature to the cart, and do it test-first.” |
| 9 | `grill-me` | [mattpocock/skills](https://github.com/mattpocock/skills) | A relentless interview to sharpen a plan | “Grill me on this plan before I start building.” |
| 10 | `diagnosing-bugs` | [mattpocock/skills](https://github.com/mattpocock/skills) | Diagnosis loop for hard bugs and slowdowns | “Diagnose why the checkout page throws a 500 only in production.” |
| 11 | `obsidian-markdown` | [obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills) | Obsidian Markdown: wikilinks, callouts, properties | “Write a note for my Obsidian vault about project Atlas with wikilinks to the people involved.” |
| 12 | `json-canvas` | [obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills) | Create and edit .canvas files | “Create a .canvas file mapping out the architecture of this app.” |
| 13 | `humanizer` | [blader/humanizer](https://github.com/blader/humanizer) | Rewrite AI-sounding text | “This paragraph sounds like ChatGPT wrote it. Make it sound like a person.” |
| 14 | `vercel-react-best-practices` | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) | React and Next.js performance guidelines | “Review this Next.js page for performance problems.” |
| 15 | `web-design-guidelines` | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) | Review UI code against web interface guidelines | “Review my UI code for accessibility problems.” |
| 16 | `security-and-hardening` | [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | Harden code against vulnerabilities | “Audit this login handler for vulnerabilities.” |
| 17 | `animate` | [emilkowalski/skills](https://github.com/emilkowalski/skills) | Build animations that feel right | “Add an animation to this dropdown so it feels right when it opens.” |
| 18 | `caveman` | [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) | Terse caveman voice | “Talk like caveman from now on.” |
| 19 | `seo-audit` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | Audit and diagnose SEO | “Why did our organic traffic drop last month?” |
| 20 | `copywriting` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | Write or rewrite page copy | “Rewrite the copy on our homepage.” |

## Appendix B: A survey of 42 popular skill repos

Before the experiment I cloned 42 popular skill repositories, found through GitHub topic searches plus seven repos [trending this month](https://github.com/trending?since=monthly), and checked them with a static script: frontmatter, names, file links, bundled scripts and size. No code was run. They contain 14,418 `SKILL.md` files with 7,848 distinct contents, counting each skill name once per repo gives 6,908 skills.

- **Few bundled tests.** Test or eval files for 2.6% of skills (177 of 6,908), and none at all in 64% of the repos (27 of 42). Tests can live elsewhere: [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) ships evals for all 53 of its skills.
- **Many repeated files.** 46% of the files (6,570 of 14,418) repeat another file’s content, mostly the same skill shipped once per packaging format. Structural problems (broken links, missing scripts, invalid names) were rare: 0–3% of skills each.
- **Shared names.** 831 skill names appear in two or more repos. For 32% of them (270 of 831), at least two repos carry nearly identical descriptions, for example 18 of Anthropic’s 20 skills inside [davila7/claude-code-templates](https://github.com/davila7/claude-code-templates). A shared name is not always the same skill: `seo-audit` exists in five repos with five different descriptions.
- **Size.** Claude Code’s listing budget is 1% of the context window: about 30,000 characters for today’s models with a 1M window (what my runs got), and about 8,000 for a 200K window. Installed whole, 9 of the 42 repos (21%) have more description text than the larger budget, and 16 (38%) more than the smaller. The largest is roughly 17 times over the larger one. Anthropic’s own 20 skills, at about 9,700 characters, fit a 1M window and are slightly over a 200K one.

![Bar chart: estimated tokens of skill descriptions per collection, from 129 thousand for sickn33 down to 9 thousand on my laptop, against a listing budget of about 7.5 thousand tokens for a 1M context window (about 2 thousand for a 200K window). The largest collection's descriptions are longer than The Great Gatsby, 72 thousand tokens.](images/fig_weight.png)

*Figure 7. Estimated size of the skill descriptions if you install each collection whole. The red line is roughly Claude Code’s listing budget for a 1M window, the dotted red line the budget for a 200K window.*

**Overlapping collections.** Whether two copies of a skill are both exposed depends on how you install them. [Claude Code namespaces plugin skills](https://code.claude.com/docs/en/skills.md) as `/plugin-name:skill-name`, so both load. [Codex’s documentation](https://learn.chatgpt.com/docs/build-skills) says same-name skills are not merged. Copying folders by hand into one skills folder keeps one copy. I deduplicated names in my setups, so the experiment did not measure duplicates.

## Appendix C: A toy calculation about dilution

This is illustrative arithmetic, not a model of these agents, and nothing in my data measures attention. It only shows why “more entries can dilute a match” is a reasonable thing to test.

In a transformer, each attention head turns scores into weights with a softmax, and within one head the weights add up to 1:

*a<sub>i</sub>* = e<sup>*s<sub>i</sub>*</sup> / Σ<sub>*j*</sub> e<sup>*s<sub>j</sub>*</sup>

Now a cartoon with several assumptions: each skill description is one block, the target’s weight before normalising (e<sup>*s*</sup>) is 20 times that of every unrelated skill, which means a score higher by ln 20 ≈ 3, look-alikes get the same weight as the target, scores do not change when entries are added, and nothing else is in the context. Then the target’s share is 20 / (20 + *n*) for *n* unrelated skills, and 20 / (20 + 20*k* + *n*) if *k* of them are look-alikes:

![Toy model, not data. If the target skill gets 20 times the weight of an unrelated skill before normalising, its share of attention is 100 percent alone, 51 percent with 20 skills, 8 percent with 220, 2 percent with 1,020, and 1.5 percent with 1,020 skills of which 16 look-alikes get the same weight as the target. The look-alikes then take 24 percent.](images/fig_attn.png)

*Figure 8. Toy arithmetic under the assumptions in the text. Real models have many heads and layers, scores change with the input, and an attention weight is not a probability of selecting a skill.*

Nakanishi’s [Scalable-Softmax](https://arxiv.org/abs/2501.19399) paper describes a related effect, attention weights flattening as inputs grow, and proposes a fix. That is background research, not evidence about my runs.

## Appendix D: What this cost

*Table 9. What the runs in this post cost.*

| Item | Runs | Cost |
|---|---|---|
| GPT-6 Astra, skills experiment (OpenAI API) | 480 | $119.13 |
| GPT-6 Sol, skills experiment (OpenAI API) | 480 | $30.81 |
| GPT-6 Sol, MCP experiment (OpenAI API) | 480 | $35.79 |
| GPT-6 Sol, 1,020 skills with the maximum listing budget (OpenAI API) | 120 | $12.60 |
| **Calculated API fees** | 1,560 | **$198.33** |
| Claude Code, the runs in these results: Haiku, Sonnet, Opus 5.5 and Fable 5.2 (my Claude subscription, API list price for reference) | 5,550 | $0 extra ($370.91 list) |
| Claude Code, the four models at 1,020 skills with the full listing budget (same subscription) | 480 | $0 extra ($265.17 list) |

The GPT-6 figures are calculated from the token usage Codex reported, at OpenAI’s list prices ([Astra](https://developers.openai.com/api/docs/models/gpt-6-astra.md), [Sol](https://developers.openai.com/api/docs/models/gpt-6-sol.md), Sol’s cache-write price is not listed, and I assumed the same ratio as Astra’s), and not reconciled against the invoice ([per-batch breakdown](https://github.com/galinaalperovich/closet-full-of-skills/blob/main/analysis/derived/cost_by_batch.csv)). The Claude Code list prices leave out the tool runs that I stopped as soon as the designated tool was called, because a stopped run reports no cost.

## Appendix E: Which skills kept being selected

![Arrow chart for Sonnet: each skill from installed alone to installed among 1,020 others, 6 runs each, grouped by where it ends up. Kept being selected: json-canvas 100 to 100, grill-me 100 to 83, pptx 100 to 83, docx 83 to 67, xlsx 83 to 67. Sometimes: mcp-builder 100 to 50. Rarely or never: pdf 100 to 17, web-design-guidelines 100 to 17, webapp-testing 100 to 17, obsidian-markdown 83 to 17, caveman 17 to 17, animate 100 to 0, copywriting 100 to 0, diagnosing-bugs 100 to 0, frontend-design 100 to 0, security-and-hardening 100 to 0, seo-audit 100 to 0, tdd 100 to 0, vercel-react-best-practices 83 to 0, humanizer 50 to 0. Values in percent.](images/fig_dumbbell.png)

*Figure 9. Sonnet: each skill alone (hollow dot) and among 1,020 others (filled dot), 6 runs each, grouped by where it ends up. Each dot is 6 requests run once, so a difference of a run or two is not a ranking.*

`json-canvas` stayed at 6 of 6, `seo-audit` went from 6 of 6 to **0 of 6**. A skill held up if its description survived the cut and nothing else looked like it (`grill-me`, `json-canvas`, `pptx`), or if its name says it all (`xlsx`, `docx`). It vanished if the model believes it can do the job without help: write copy, find a bug, audit SEO. Observations over 20 skills, not a test.

## References

1. Code, data and methodology for this post: [galinaalperovich/closet-full-of-skills](https://github.com/galinaalperovich/closet-full-of-skills)
2. [Claude Code documentation: Skills](https://code.claude.com/docs/en/skills.md)
3. [Codex documentation: Build skills](https://learn.chatgpt.com/docs/build-skills)
4. [Agent Skills specification](https://agentskills.io/specification)
5. [anthropics/skills](https://github.com/anthropics/skills) · [sickn33/agentic-awesome-skills](https://github.com/sickn33/agentic-awesome-skills) · [mattpocock/skills](https://github.com/mattpocock/skills) · [obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills) · [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) · [davila7/claude-code-templates](https://github.com/davila7/claude-code-templates)
6. Trending skills used in Result 4: [Nutlope/hallmark](https://github.com/Nutlope/hallmark) · [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) · [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) · [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) · [Jakeschincariol/instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill)
7. MCP sources: [github/github-mcp-server](https://github.com/github/github-mcp-server) · [ChromeDevTools/chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp) · [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp) · [LiveMCPBench](https://github.com/icip-cas/LiveMCPBench) ([paper](https://arxiv.org/abs/2508.01780))
8. Kamradt. [Needle in a Haystack: pressure testing LLMs](https://github.com/gkamradt/LLMTest_NeedleInAHaystack) (2023)
9. Huang et al. [MetaTool Benchmark for Large Language Models: Deciding Whether to Use Tools and Which to Use](https://arxiv.org/abs/2310.03128) (ICLR 2024)
10. Kate et al. [LongFuncEval: Measuring the effectiveness of long context models for function calling](https://arxiv.org/abs/2505.10570) (2025)
11. Liu et al. [How Well Do Agentic Skills Work in the Wild: Benchmarking LLM Skill Usage in Realistic Settings](https://arxiv.org/abs/2604.04323) (2026)
12. Gan & Sun. [RAG-MCP: Mitigating Prompt Bloat in LLM Tool Selection via Retrieval-Augmented Generation](https://arxiv.org/abs/2505.03275) (2025)
13. Anthropic: [Tool search tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool) · [Advanced tool use](https://anthropic.com/engineering/advanced-tool-use)
14. Reports about skills: [claude-code#81081](https://github.com/anthropics/claude-code/issues/81081) · [#56710](https://github.com/anthropics/claude-code/issues/56710) · [#64606](https://github.com/anthropics/claude-code/issues/64606) · [#10768](https://github.com/anthropics/claude-code/issues/10768) · [codex#19679](https://github.com/openai/codex/issues/19679) · [r/ClaudeCode](https://www.reddit.com/r/ClaudeCode/comments/1qo0s2b/) · [r/claudeskills](https://www.reddit.com/r/claudeskills/comments/1w2a45r/) · [Jesse Vincent](https://blog.fsck.com/2025/12/17/claude-code-skills-not-triggering)
15. Reports about MCP tools: [claude-code#6915](https://github.com/anthropics/claude-code/issues/6915) · [#7328](https://github.com/anthropics/claude-code/issues/7328) · [#37793](https://github.com/anthropics/claude-code/issues/37793) · [#11364](https://github.com/anthropics/claude-code/issues/11364) · [Cursor forum 1](https://forum.cursor.com/t/tools-limited-to-40-total/67976) · [Cursor forum 2](https://forum.cursor.com/t/mcp-40-tools-way-to-less/79686) · [gemini-cli#21823](https://github.com/google-gemini/gemini-cli/issues/21823) · [r/mcp 1](https://www.reddit.com/r/mcp/comments/1xnmicj/) · [r/mcp 2](https://www.reddit.com/r/mcp/comments/1y0a4a2/)
16. [Scott Spence: How to make Claude Code skills activate reliably](https://scottspence.com/posts/how-to-make-claude-code-skills-activate-reliably) and [his later measurements](https://scottspence.com/posts/measuring-claude-code-skill-activation-with-sandboxed-evals) · [Serhii Romanov: How to test Claude Code skill triggering across models](https://towardsdatascience.com/a-session-start-hook-raised-claude-code-skill-firing-from-15-to-62/) · [Ivan Seleznov: 650 trials](https://medium.com/@ivan.seleznov1/why-claude-code-skills-dont-activate-and-how-to-fix-it-86f679409af1) · [Blake Crosley: The skills my agent could not see](https://blakecrosley.com/blog/skills-my-agent-could-not-see)
17. [ContextBolt: Too Many MCP Servers? What Each One Costs, Measured](https://contextbolt.com/blog/too-many-mcp-servers/)
18. [Uber Engineering: How Uber Evals 1 Million Agent Skill Invocations a Month](https://www.uber.com/us/en/blog/optimizing-ubers-agent-skills/) (November 2026)
19. [Claude: MCP servers can now ship skills, run tasks, and more](https://claude.com/resources/articles/skills-over-mcp-tasks-and-more) (2026)
20. Modarressi et al. [NoLiMa: Long-Context Evaluation Beyond Literal Matching](https://arxiv.org/abs/2502.05167) (ICML 2025)
21. Hong, Troynikov & Huber. [Context Rot: How Increasing Input Tokens Impacts LLM Performance](https://research.trychroma.com/context-rot) (Chroma, 2025)
22. Nakanishi. [Scalable-Softmax Is Superior for Attention](https://arxiv.org/abs/2501.19399) (2025)
