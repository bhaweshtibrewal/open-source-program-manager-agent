# Changelog

All notable changes to Open Source Program Manager Agent are listed here. Versions follow semantic versioning.

## v0.6.2

**If you release from a folder with pictures, a list of origins or a changed licence in it, run `release_check.py` again: these five things passed without a word.**

- Fixed: a private term in the name of an image, a PDF, an archive or a file that is not text was never reported. The inside of such a file is still not read.
- Fixed: a home folder of a Mac with nothing behind the name, as in `"home": ".../jane"`, was not found. It is a finding now with or without a closing slash. On Linux such a place is named in a note, because it can also be a web address.
- Fixed: a licence file with a known text plus a ban on commercial use, the Commons Clause or the word confidential passed as that licence. It is a finding now, in each folder.
- Fixed: a provenance or allow file inside the folder was not scanned and nothing said so. A note names it now, as for the terms file.
- Fixed: licence files of vendored code named like `LICENSE-APACHE-2.0`, `LICENSE_1_0.txt` or `MIT-LICENSE.txt` were not listed.
- Fixed: a large file with the same private term on every line could keep the check busy for many minutes.

## v0.6.1

- The public text no longer names specific AI tools: it says any AI assistant or agent.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.6.0

- The tests run on Python 3.9 too, the Python that comes with a Mac.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.5.3

- The page has a new title: "Open Source Program Manager: see what your code gives away before you publish it". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.5.2

- Fixed: links were passed over without a word when they led nowhere on this computer or to a folder. Git publishes the text of a link, which can hold a home path or the name of a customer. `release_check.py` lists every link now and checks the place it leads to. It no longer opens the file behind a link.
- Fixed: one very long line of letters and digits stopped the check for many minutes.
- If you published a repo with links in it, run the check again.

## v0.5.1

- Fixed: the leak check read only files with a short list of endings. A private name in `app.tsx`, `main.go`, a notebook, a `.rst` file or `.env.local` was never seen and never mentioned. Every text file is read now.
- Fixed: a UTF-16 or old Windows text file was skipped without a word. It is read now. A file that is not text is a finding, and images, fonts and archives are listed as not read.
- Fixed: without `--terms`, or with `--terms` and no file name behind it, the run looked clean. It now says that private terms were not checked. An empty terms file stops the run.
- Fixed: a private term that wraps over a line, or that stands in a file name, was not found.
- Fixed: an address at `myexample.com` passed as `example.com`.
- Fixed: a provenance file without rows passed. A header in capitals and a column named `license` are read now.
- The run says how many files it read.

## v0.5.0

- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.4.0

- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.3.0

- Added `references/safe-to-download.md`: official sources, checksums, attestations, lookalike sites and file-level licences.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- `examples/`: the input files of the runs in the README, so you can repeat them.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `open-source-program-manager-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
