<p align="center"><img src="logo.svg" width="96" alt="Boothwise logo"></p>

<h1 align="center">Boothwise</h1>

<p align="center"><b>A free job fair planner for any AI agent.</b><br>
Give it a job fair's link and your CV. It tells you which booths to visit, which jobs are really open, and what to say at each one.</p>

<p align="center">
<a href="#install">Install</a> &middot;
<a href="#how-to-use-it">Use</a> &middot;
<a href="#how-it-works">How it works</a> &middot;
<a href="#what-you-get">Output</a> &middot;
<a href="#demo">Demo</a>
</p>

<p align="center"><a href="demo/boothwise-demo.mp4"><img src="docs/preview.gif" width="480" alt="Boothwise demo preview"></a><br>
<sub>Preview of the demo. <a href="demo/boothwise-demo.mp4">Watch the full 60-second video with sound.</a></sub></p>

---

## Example: IEF25 company guide

Going to ITIDA's IEF25? Read the [IEF25 company guide for tech developers](https://radwahamada1.github.io/boothwise/guide/), a free page for any tech track. It profiles each tech employer at the fair (what they do, which roles are posted and whether they're confirmed open, and what to ask at the booth), followed by a prep checklist, a pitch template, short practice questions and follow-up steps. No install needed.

## The problem

A big job fair can have 40 or more companies, and you have one afternoon. Most exhibitor pages say "we are hiring" without saying for what, job boards are full of postings that closed months ago, and AI assistants will happily tell you a company is hiring when it is not. Walking up to a recruiter and asking about a job that does not exist costs you credibility.

Boothwise reads the whole fair for you, checks every job it mentions, and hands you a short route with an opening line for each booth. Anything it cannot confirm is labelled as such.

## Features

- **Reads every exhibitor** from the fair's own pages, including each company's exhibitor page, where many list the roles they are bringing.
- **Picks the companies that fit you**, from your CV and target role, and researches the best ones in depth (8 to 10 by default, fewer when the fair is today or tomorrow).
- **Checks every job with code, not with the AI.** A script fetches each posting and decides its status. The AI can propose a job; only the script can call it open.
- **Quotes your CV word for word** for every match it claims, and names the gaps a recruiter will notice.
- **Sources every company fact** with the link it was read from.
- **Plans your route**: who to visit first, an opening line for each booth, likely interview questions, and what to prepare.
- **One page for your phone** with a visited checklist, copy buttons and search. It is a single HTML file, so it works offline at the venue.
- **Private by design**: searches use company and role names only, never your name, contact details or CV text. It never applies, registers or uploads anything for you.

## Screenshots

These frames are from the demo video. The demo uses real exhibitor names and public company facts from the AmCham Egypt Career Expo 2026, and a made-up CV.

| | |
|---|---|
| <img src="docs/screenshots/01-hook.png" width="400" alt="The question"> | <img src="docs/screenshots/02-paste-link.png" width="400" alt="Start"> |
| **The question.** 46 exhibitors, and only one confirmed job a fresh graduate could apply for. | **Start.** Paste the fair's link into your AI agent and add your CV. |
| <img src="docs/screenshots/03-pick-companies.png" width="400" alt="Every exhibitor"> | <img src="docs/screenshots/04-open-roles.png" width="400" alt="Open roles"> |
| **Every exhibitor.** It reads every exhibitor page and picks the companies that fit you. | **Open roles.** It searches careers pages, job boards, the fair's pages and job sites, and says whether you qualify for each role. |
| <img src="docs/screenshots/05-verify-jobs.png" width="400" alt="Verification"> | <img src="docs/screenshots/06-company-research.png" width="400" alt="Company research"> |
| **Verification.** A script checks every job: confirmed open, listed for this fair, or not verified. | **Company research.** What the company does, its AI work, technology, location and hiring process, each with its source. Gaps are labelled. |
| <img src="docs/screenshots/07-cv-match.png" width="400" alt="CV match"> | <img src="docs/screenshots/08-interview-prep.png" width="400" alt="Interview prep"> |
| **CV match.** Each claim quotes your CV word for word. The score splits into fit and hiring evidence. | **Interview prep.** Skills likely to be tested, HR and technical practice questions with what a good answer covers, and questions to ask the recruiter. |
| <img src="docs/screenshots/09-route.png" width="400" alt="Route"> | <img src="docs/screenshots/10-phone-page.png" width="400" alt="Phone page"> |
| **Route.** A visiting order, an opening line to copy for each booth, and a visited checklist. | **Phone page.** Event dates and venue, a before-you-go checklist, the route and a search of all exhibitors, in one file that works offline. |

## Install

Boothwise is an [Agent Skill](https://agentskills.io): a folder with a `SKILL.md` file of instructions and a few Python scripts. Any AI agent that can run shell commands and read the web can use it.

You need:

- An AI agent with a shell and web access (see the table below)
- Python 3.10 or later
- `pypdf`, only if your CV is a PDF (a `.txt` or `.md` CV works without it)

### Quick install

```bash
git clone https://github.com/radwahamada1/boothwise
cd boothwise
python3 install.py
```

On Windows, use `py install.py`. By default this installs for Claude Code and into the shared `~/.agents/skills` folder, which Codex, Gemini CLI, GitHub Copilot and other agents read. To pick agents:

```bash
python3 install.py --agent codex gemini cursor   # or: --agent all
python3 install.py --project path/to/your/project
python3 install.py --list                        # show where each agent looks
```

Run it again at any time to update. Then restart your agent.

### Supported agents

| Agent | How it finds Boothwise | Start it with |
|---|---|---|
| Claude Code | `~/.claude/skills/boothwise` | `/boothwise <fair link>` |
| OpenAI Codex CLI | `~/.agents/skills/boothwise` (older versions: `~/.codex/skills`) | `$boothwise` or just ask |
| Gemini CLI | `~/.agents/skills/boothwise` or `~/.gemini/skills/boothwise` | Just ask |
| GitHub Copilot (VS Code, CLI) | `~/.copilot/skills`, or `.agents/skills` in a project | Just ask |
| Cursor | `~/.cursor/skills`, or `.agents/skills` in a project | Just ask |
| Any other agent with a shell | Open this repository; it reads [`AGENTS.md`](AGENTS.md) | "Follow skills/boothwise/SKILL.md to plan my visit to ..." |

Skill folders change between agent versions. If yours does not pick Boothwise up, check its documentation for where it reads skills, or point it at `skills/boothwise/SKILL.md` directly.

**Agents without a shell** (chat-only assistants) cannot run the verification script, so they cannot use Boothwise as designed. That is on purpose: without the script, nothing stops the AI from calling a job open.

### Manual install

Copy the `skills/boothwise` folder into your agent's skills folder:

```bash
mkdir -p ~/.agents/skills && cp -r skills/boothwise ~/.agents/skills/
```

## How to use it

Ask your agent in plain words:

```
Plan my visit to https://example.com/career-fair-2026/exhibitors.
I'm looking for AI engineer roles. My CV is ~/Documents/cv.pdf
```

In Claude Code you can also type the command:

```
/boothwise <fair link> [target role] [CV file]
```

You can paste an exhibitor list instead of a link: "Here is the list for Saturday's career fair, which booths should I visit?"

If you leave out the CV, Boothwise uses the one from your last run, or asks for it. A LinkedIn profile cannot be read by link: export it with "Save to PDF" and pass that file.

A run takes a few minutes and saves its progress after each company, so it can resume if interrupted.

## What you get

Every run ends with the same three things, whichever AI agent you use.

**In the chat**, a structured summary. The script writes it (`summary.md`) and the agent pastes it unchanged, so every user gets the same sections in the same order:

| Section | What it contains |
|---|---|
| Header | Event dates and venue, the role you are looking for, how many companies were listed and researched |
| Visit these first | The top 3 companies, each with its score, the reason, and its best opening with status |
| The rest of your route | The other researched companies in order, with scores |
| Openings checked | A table of every opening: company, role (linked), verified status, and whether you qualify |
| Before the fair | A checklist of to-dos, plus the event's own notes with sources |
| What could not be confirmed | Unverified openings, companies with no posting found, missing interview reports, an incomplete exhibitor list |
| Introduce yourself | A short opening line to say at the booths |
| Gaps to be ready for | Skills several companies ask for that your CV does not show |

If something is urgent, such as the fair being today, the agent says so in a sentence or two before the summary.

**A report page** (`report.html`) with:

| Section | What it contains |
|---|---|
| Headline | How many companies, how many openings are confirmed online, how many roles exhibitors named for the fair |
| Route | Companies in visiting order, each with a score, the reasons, and an opening line with a Copy button |
| Company cards | Openings with status and link, company facts with sources, interview questions, talking points |
| How your CV matches | Each requirement next to the line of your CV that meets it, plus the gaps |
| Other exhibitors | Every remaining company with a one-line note, searchable |
| Checklist | A visited box on each company, saved on your phone, with a progress bar |

**A share link** (in `share.html`) that opens the plan in any browser, so you can send it to a friend, a mentor or a career adviser who doesn't have Boothwise:

- **Nothing is uploaded.** The plan is compressed into the link itself, after the `#`. Browsers never send that part to a server, so the [viewer page](https://radwahamada1.github.io/boothwise/view/) only ever receives an empty request.
- **No CV details by default.** The shared plan has the route, scores, checked openings, company research and the event details, but leaves out your CV quotes, skill gaps, practice questions and opening lines. Ask your agent for the full version (`jobfair.py share <folder> --full`) if you want to include them.
- **A snapshot.** Job statuses older than 3 days show as "Not verified" when the link is opened.
- **Anyone with the link can read it**, so send it only to people you choose. Links are a few thousand characters long; email, WhatsApp and most chat apps keep them whole.

**A run folder** with everything the report was built from:

| File | Purpose |
|---|---|
| `run.json` | Companies, openings, facts and sources gathered during research |
| `receipts.json` | Job statuses, written only by the verification script |
| `cv.txt` | The text of your CV, with contact details removed |
| `evidence/` | Exact page text saved from the browser, for jobs that could only be seen there |
| `report.html` | The final page |
| `summary.md` | The chat summary, in the fixed format |
| `share.html` | The share link, with a Copy button |

## How it works

```
fair link --> read every exhibitor --> shortlist --> research --> verify --> check --> report
                (script + browser)     (AI)          (AI, web)    (script)   (script)   (script)
```

The rule throughout: **the AI proposes, the code decides.** Steps that need judgement (who fits, what to say) are done by the AI agent. Steps where a mistake would mislead you are done by `scripts/jobfair.py`, which uses only the Python standard library.

### Job statuses

| Status | Meaning | How it is decided |
|---|---|---|
| Confirmed open | The posting is live | The script fetched the posting page and found the exact title and the company, or found it on the company's public job board feed (Greenhouse, Lever, Ashby, SmartRecruiters, Workable, Recruitee) |
| Listed for this fair | The company named this role for the fair | The exact title appears as its own line on the company's exhibitor page |
| Seen in browser | Visible only in a browser | The page text was saved exactly as read; never shown as confirmed |
| Not verified | Could not be checked | Page blocked, title missing, company not named, or no way to apply |
| Closed | No longer open | Page gone, marked closed, or past its closing date |

### Scoring

Each researched company gets a score out of 100:

- **Fit, up to 60**: how well your CV meets what the company is asking for, based on quoted CV lines
- **Hiring evidence, up to 40**: the strongest job status found for a role that matches you, reduced when the role is a stretch or unclear

The score only orders the route. The reasons and sources are always shown next to it.

### Checks before the report is built

`jobfair.py check` refuses to build the report if:

- a CV quote does not appear in your CV word for word
- a company fact, event note or interview report has no source link
- a link is not a real web address, or a company was left out without a reason

Job statuses are never read from `run.json`: the report takes them only from `receipts.json`, which only `verify` writes.

### Script commands

```
jobfair.py init <folder> --cv <file> --role "<role>" [--url <link>]   create a run folder, extract and redact the CV
jobfair.py page <url> [--grep <text>]                                 list a page's text, image alt text and links
jobfair.py jobs <folder> --company <name> --ats <board> --slug <id> --source <url>
                                                                      read a company's public job board feed
jobfair.py verify <folder>                                            fetch every posting and decide its status
jobfair.py check <folder>                                             validate run.json
jobfair.py report <folder>                                            check, score, and build report.html, summary.md and share.html
jobfair.py share <folder> [--full] [--viewer <url>]                   rebuild share.html (--full adds CV details)
```

## Limitations

- **Some sites block automated reading.** LinkedIn and Glassdoor usually do. Boothwise does not work around blocks; it uses other sources and marks what it could not read.
- **"Not found" is not "not hiring".** A company with no posting online may still take CVs at its booth. The report shows where it searched.
- **Booth numbers and floor plans** are only included when the fair publishes them.
- **Interview questions** come from public interview reports when available. When none can be read, the report says the questions are suggestions.
- **Exhibitor lists** that are images only need a screenshot read, which is slower and can miss names. The report says if the list may be incomplete.

## Privacy

- Your CV stays on your computer. Contact details are removed from `cv.txt`.
- Web searches contain company and role names only.
- Boothwise never applies, registers, sends messages or uploads files for you.
- The report contains lines from your CV, so think before sharing it publicly. The share link leaves those out unless you ask for them.
- The share viewer page has a strict content policy: it loads nothing from the web, sends nothing anywhere, and shows link contents as plain text only.

## Demo

- **Video**: [`demo/boothwise-demo.mp4`](demo/boothwise-demo.mp4), 1080 x 1080, 60 seconds, with sound
- **Interactive version**: download [`demo/index.html`](demo/index.html) and [`demo/boothwise-sound.mp3`](demo/boothwise-sound.mp3) into one folder and open the page. It has play, pause, mute and a scrubber.
- **Sources**: [`demo/src/`](demo/src) has the animation (`v3.src.html`), the recorder (`rec.mjs`, which drives a headless browser frame by frame), and the soundtrack generator (`synth.py`). The music and sound effects are synthesised from scratch, with no samples.

## Project structure

```
boothwise/
|-- skills/boothwise/          the skill (an Agent Skills folder)
|   |-- SKILL.md               instructions the agent follows
|   |-- references/
|   |   |-- format.md          the run.json format
|   |   `-- research.md        how to research each company
|   `-- scripts/
|       |-- jobfair.py         init, page, jobs, verify, check, report
|       `-- report.py          builds the report page
|-- demo/                      video, interactive demo and their sources
|-- docs/                      screenshots, preview, and view/ (the share-link viewer, on GitHub Pages)
|-- tools/                     sources for docs/view (viewer.js, build_viewer.py) and docs/guide (guide.src.html, build_guide.py)
|-- AGENTS.md                  instructions for agents that open this repository
|-- install.py                 installer for Claude Code, Codex, Gemini CLI, Copilot, Cursor
|-- logo.svg
`-- LICENSE
```

## Contributing

Issues and pull requests are welcome, especially:

- job board formats the verifier does not read yet
- fair websites whose exhibitor lists it misses
- translations of the report page

Please include the fair or job link that shows the problem.

## License

[MIT](LICENSE)
