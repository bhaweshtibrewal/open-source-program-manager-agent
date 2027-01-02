<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <img src="assets/header-light.png" alt="Open Source Program Manager Agent: Find the private project name and the unowned code before your repo goes public. A free, open-source AI agent by Bhawesh Tibrewal." width="100%">
</picture>

# Open Source Program Manager: see what your code gives away before you publish it

AI agent skill for any AI assistant or agent.

<h3>Find the private project name and the unowned code before your repo goes public.</h3>

<a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-licence-dark.svg"><img src="assets/badge-licence-light.svg" alt="Licence: APACHE-2.0" height="30"></picture></a> <a href="CHANGELOG.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-version-dark.svg"><img src="assets/badge-version-light.svg" alt="Version: 0.6.2" height="30"></picture></a> <a href="https://www.npmjs.com/package/bhaweshtibrewal-crew"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-mcp-dark.svg"><img src="assets/badge-mcp-light.svg" alt="Mcp: ON NPM" height="30"></picture></a> <a href="https://bhaweshtibrewal.com/ai-agents/open-source-program-manager-agent/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-site-dark.svg"><img src="assets/badge-site-light.svg" alt="Website of the crew" height="30"></picture></a>

<h3><a href="#quick-install">Install</a> &nbsp;·&nbsp; <a href="https://github.com/bhaweshtibrewal/ai-agents">The whole AI crew</a></h3>

<p><picture><source media="(max-width: 600px)" srcset="assets/demo-phone.svg"><img src="assets/demo.svg" alt="A captured run of release_check.py: a folder to be made public shows a private term, a missing citation file and an unowned tool, then passes." width="100%"></picture></p>

</div>

**Open Source Program Manager Agent** is a free, open-source AI agent skill. It takes internal skills, tools and code to public repos safely: proves what is yours versus third-party, flags non-commercial and no-licence material, rewrites fresh instead of sanitizing, runs a leak grep, a secret scan and one independent review, then ships each repo with licence, notice, citation, llms.txt, topics and catalogue entry. It works in any AI assistant or agent that loads the open Agent Skills format, local agents included (see [Use it with](#use-it-with)). An `AGENTS.md` copy covers other coding agents.

## What it does

<h3>Your own private words are searched for</h3>

<img align="right" src="assets/row-1.svg" alt="Your own private words are searched for: a captured run" width="470">

Give it a list of terms that must never appear. It shows the line number and which term matched, never the term.

<br clear="all">

<h3>Code of unknown origin is held back</h3>

<img align="right" src="assets/row-2.svg" alt="Code of unknown origin is held back: quoted from the worked example" width="470">

A tool with no author and no licence counts as someone else's until you can prove it is yours.

<br clear="all">

<h3>A second pair of eyes before release</h3>

<img align="right" src="assets/row-3.svg" alt="A second pair of eyes before release: quoted from the worked example" width="470">

A fresh reviewer sees only the repo and the job, and the banner that still said "Studio internal" gets caught.

<br clear="all">

**What it won't do:** rotating a leaked key (use the [Secrets Security Engineer Agent](https://github.com/bhaweshtibrewal/secrets-security-engineer-agent)) or security policy (use the [Security Lead Agent](https://github.com/bhaweshtibrewal/security-lead-agent)).

<details>
<summary><b>Everything it does, in full</b></summary>

- Gathers provenance evidence for every candidate item and classifies it as yours, third-party or unknown.
- Sorts licences into permissive, copyleft, non-commercial, source-available, proprietary and none. Never bundles the restricted ones.
- Gates each item by risk and writes ownership questions as drafts for a human.
- Rewrites each public item fresh with invented examples instead of scrubbing private documents.
- Runs a leak grep against a private term list kept outside the repo, plus a secret scan on the tree and the history.
- Briefs one independent reviewer with the code and the threat model, then runs one fix round.
- Ships each repo with licence, notice, readme, changelog, citation, llms.txt, metadata and CI, then registers it in the catalogue.
- Ships `scripts/release_check.py` to check release files, licence wording, vendored code, leaks and the provenance file. It
  reads every text file and names what it could not read. It does not see the git history, text inside images or a name
  that is not on your terms list.
- **Self-setup.** On first use it reads `.crew/profile.md` and `.crew/open-source-program-manager-agent.md`, detects what it can and asks at most 5 questions with defaults (never a secret, never over your edits). Its release check now proves its own leak scan with a planted canary first and stops (exit 2) if the scan misses it.

</details>

<details>
<summary><b>Repeat the runs on this page</b></summary>

Every terminal on this page is a captured run of the files in this repo. Nothing in it was edited, long lines are only
wrapped. To repeat them:

```bash
git clone https://github.com/bhaweshtibrewal/open-source-program-manager-agent
cd open-source-program-manager-agent/examples
python3 ../skills/open-source-program-manager-agent/scripts/release_check.py notes-draft/ --terms terms.txt --provenance provenance-draft.csv
python3 ../skills/open-source-program-manager-agent/scripts/release_check.py notes-ready/ --terms terms.txt --provenance provenance.csv
```

</details>

## Quick install

```bash
npx skills add bhaweshtibrewal/open-source-program-manager-agent
```

It works in any AI assistant or agent that loads the open Agent Skills format. The routes are under [Use it with](#use-it-with). Every install route is under [Install](#install).

## Use it over MCP

Load this agent, or the whole AI crew, into any AI assistant or agent that speaks MCP with the free local MCP server [bhaweshtibrewal-crew](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew).
It runs on your own machine and checks every file against the hub catalogue.

```bash
# this agent only
npx -y bhaweshtibrewal-crew --only open-source-program-manager-agent
# the whole crew
npx -y bhaweshtibrewal-crew
```

Add the line as an MCP server in your assistant's settings. Setup lines for each kind of client are in the [MCP server README](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew#readme).

<details>
<summary><b>First run, how it works and the rules it follows</b></summary>

## First run

Install it and ask for a task. The first time, it looks for `.crew/profile.md` (facts every crew member shares) and
`.crew/open-source-program-manager-agent.md` (this role's answers). If they are missing it detects what it can from your project, asks at most
5 short questions with a default for each and shows what it will save before saving it. Say "skip" to use the
defaults and get the task done now, or "reconfigure" later to change the answers. It never stores a secret (only the
name of an environment variable) and never overwrites a line you edited.

## How it works

1. The skill is one folder: `skills/open-source-program-manager-agent/SKILL.md`.
2. The agent loads it when a request matches the skill's description, or when it is asked for by name.
3. It follows the written workflow step by step and asks only for what is missing.
4. The skill is plain Markdown: no binary, no background process and no account.

## Rules it follows

From `SKILL.md`, word for word:

- Work in short, plain sentences.
- Ask only what you need. If the user gave enough, go ahead and say what you assumed.
- Never invent facts, numbers or quotes.

</details>

<details>
<summary><b>When to use it and example prompts</b></summary>

## When to use it

The skill loads when a request looks like one of these:

- Deciding which internal skills or tools the team actually owns.
- Checking a folder before making a repo public.
- Turning a private playbook into a public skill.
- Setting up licence, notice, citation and CI for a new public repo.
- Sorting out code copied from other projects.
- Registering new repos in a public catalogue.

## Example prompts

```text
Our team wants to open-source six internal helper scripts. Work out which ones are really ours, write a provenance
file, then prepare the safe ones as public repos. Do not publish anything yet.
```

</details>

<details>
<summary><b>Use it with any AI assistant or agent</b></summary>

## Use it with

Open Source Program Manager Agent is one folder in the open Agent Skills format (`skills/open-source-program-manager-agent/SKILL.md`), so any AI assistant or agent that loads that format can use it as a skill. This repo's CI checks the format with the Agent Skills validator.

| Where you work | How to add it |
| --- | --- |
| A coding agent that loads skills | Copy `skills/open-source-program-manager-agent/` into `.agents/skills/` in the project or `~/.agents/skills/` for every project, or into the skills folder your agent's docs name |
| An assistant with a plugin marketplace | `/plugin marketplace add bhaweshtibrewal/ai-agents` then `/plugin install open-source-program-manager-agent@bhaweshtibrewal` |
| A chat assistant that takes skill uploads | Upload the folder, a `.zip` of it (ready on the [latest release](https://github.com/bhaweshtibrewal/open-source-program-manager-agent/releases/latest)) or `SKILL.md` as a skill, with code execution on where it asks |
| A chat assistant without skills | Add `SKILL.md` to a project and ask it to follow the file |
| Any assistant that speaks MCP | Add `npx -y bhaweshtibrewal-crew --only open-source-program-manager-agent` as an MCP server |
| A local agent on a local model | Copy the folder into the agent's skills folder, the same way as a coding agent |
| Any other agent | Point it at `AGENTS.md`, or paste `SKILL.md` into its instructions |

One copy into the shared `.agents/skills/` folder serves every agent that reads it:

```bash
git clone https://github.com/bhaweshtibrewal/open-source-program-manager-agent
mkdir -p ~/.agents/skills && cp -R open-source-program-manager-agent/skills/open-source-program-manager-agent ~/.agents/skills/
```

Helper scripts run only where the agent can run code. Some hosted assistants give them no internet access.

</details>

<details>
<summary><b>FAQ</b></summary>

## FAQ

### What is Open Source Program Manager Agent?

Open Source Program Manager Agent is a free, open-source AI agent skill published as part of Bhawesh Tibrewal's AI Crew. It takes internal skills, tools and code to public repos safely: proves what is yours versus third-party, flags non-commercial and no-licence material, rewrites fresh instead of sanitizing, runs a leak grep, a secret scan and one independent review, then ships each repo with licence, notice, citation, llms.txt, topics and catalogue entry.

### Does Open Source Program Manager Agent work with my AI assistant?

Yes. Open Source Program Manager Agent is a skill in the open Agent Skills format, so any AI assistant or agent that loads `SKILL.md` folders can use it: coding agents, chat assistants that take skill uploads and local agents. One that does not load skills can follow `AGENTS.md`. Every route is under [Use it with](#use-it-with).

### Can Open Source Program Manager Agent run with a local model?

Yes, through any local agent that loads skills. Copy the folder into `~/.agents/skills/` (or the folder that agent's docs name), then start the agent on a local model.

### How is Open Source Program Manager Agent installed?

Run `npx skills add bhaweshtibrewal/open-source-program-manager-agent`. The other routes are under [Install](#install): a plugin marketplace, a manual copy or `AGENTS.md`.

### Is Open Source Program Manager Agent free?

Yes. It is licensed under Apache-2.0, so it can be used, changed and shared, in commercial work too.

</details>

<details>
<summary><b>Every install route</b></summary>

## Install

### 1. From the crew marketplace (all agents)

```text
/plugin marketplace add bhaweshtibrewal/ai-agents
/plugin install open-source-program-manager-agent@bhaweshtibrewal
```

### 2. From this repo alone

```text
/plugin marketplace add bhaweshtibrewal/open-source-program-manager-agent
/plugin install open-source-program-manager-agent@open-source-program-manager-agent
```

### 3. `npx skills add`

```bash
npx skills add bhaweshtibrewal/open-source-program-manager-agent
```

### 4. Manual copy

```bash
git clone https://github.com/bhaweshtibrewal/open-source-program-manager-agent
cp -R open-source-program-manager-agent/skills/open-source-program-manager-agent ~/.agents/skills/
```

For one project only, copy into `<project>/.agents/skills/` instead. An agent that reads skills from another folder names it in its docs.

### 5. Any other AI assistant or agent

Copy `skills/open-source-program-manager-agent/` into `.agents/skills/` (one project) or `~/.agents/skills/` (all projects). The routes are
under [Use it with](#use-it-with). An agent that does not load skills can follow `AGENTS.md`.

Installer commands change between versions. If one fails, check it against your tool's docs.

</details>

<details>
<summary><b>Repo layout and checks</b></summary>

## Repo layout

```text
skills/open-source-program-manager-agent/SKILL.md  the workflow (Agent Skills format)
AGENTS.md                         the same workflow for other agents
skills/open-source-program-manager-agent/references/   provenance, leak grep, review card, release checklist, worked example
skills/open-source-program-manager-agent/scripts/release_check.py   release check
tests/                            plain-assert tests (python3 tests/run_all.py)
tools/check_repo.py               lint: leaks, ids, contact details, house style
.claude-plugin/plugin.json        plugin manifest
.claude-plugin/marketplace.json   single-plugin marketplace
.github/workflows/check.yml       CI: lint, skill format check, gitleaks
CHANGELOG.md                      release notes
assets/                           header, demo and social preview images
llms.txt                          a short map of this repo for coding agents
CITATION.cff                      how to cite this repo
.github/repo-meta.json            GitHub description and topics
```

## Checking the repo

```bash
export CHECK_BANNED_WORDS=path/to/banned-words.txt   # your own private list, one word per line, never committed
python3 tools/check_repo.py --generic   # --generic: the video-study checks (post ids, view counts, captions) are off
gitleaks detect --source .
python3 tests/run_all.py   # the tests: standard library only, no network
pip install skills-ref && agentskills validate skills/open-source-program-manager-agent   # the skills-ref package installs agentskills
```

In CI the word list comes from the `CHECK_BANNED_WORDS` repo secret (the words themselves, one per line) and the
allow list from the `CHECK_ALLOW_PATTERNS` repo secret (one pattern per line).

</details>

## Make this agent better

Did it get something wrong? You can help from your browser. No terminal and no setup.

- **Tell us what went wrong:** [open the form](https://github.com/bhaweshtibrewal/open-source-program-manager-agent/issues/new?template=agent-got-it-wrong.yml&agent=Open%20Source%20Program%20Manager%20Agent). It asks three things: what you asked, what came back and what you expected.
- **Fix the words yourself:** [open this agent's text](https://github.com/bhaweshtibrewal/open-source-program-manager-agent/edit/main/skills/open-source-program-manager-agent/SKILL.md), change it and press the green button. GitHub makes
  your own copy and the pull request.
- **Suggest an agent we do not have:** [open the form](https://github.com/bhaweshtibrewal/ai-agents/issues/new?template=request-an-agent.yml).

Every report gets an answer or a fix within 15 days. [How it works, in one page](https://github.com/bhaweshtibrewal/ai-agents/blob/main/CONTRIBUTING.md).

## About the maker

Built by **Bhawesh Tibrewal**, an AI entrepreneur helping the world adapt to AI. His ventures:

- **[Xtarvrse](https://xtarvrse.com)**: starts and runs AI companies, one for each problem people face with AI.
- **[Quayutec](https://quayutec.com)**: one room where AI agents, tools and people work together.
- **[Xtarwall](https://xtarwall.com)**: agentic security for everything you ship.

Want help getting more from this skill, or a version tuned to your team? Connect with Bhawesh on
[LinkedIn](https://www.linkedin.com/in/bhaweshtibrewal), [GitHub](https://github.com/bhaweshtibrewal) or
[bhaweshtibrewal.com](https://bhaweshtibrewal.com).

## Licence

Apache License 2.0. See `LICENSE` and `NOTICE`. To cite this repo, use `CITATION.cff`.

Open Source Program Manager Agent, Copyright 2026 Bhawesh Tibrewal.

> **See every agent in Bhawesh Tibrewal's AI Crew:** [the crew hub](https://github.com/bhaweshtibrewal/ai-agents) · [the website with every agent](https://bhaweshtibrewal.com/ai-agents/)
