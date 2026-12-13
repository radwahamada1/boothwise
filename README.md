<p align="center"><img src="logo.svg" width="96" alt="Boothwise logo"></p>

<h1 align="center">Boothwise</h1>
<p align="center"><b>A free job fair planner for Claude.</b><br>Give it a fair's link and your CV. It tells you which booths to visit, which jobs are really open, and what to say at each one.</p>

<p align="center"><a href="demo/boothwise-demo.mp4"><img src="demo/cover.png" width="420" alt="Demo video: 46 companies, only 1 confirmed job open to a fresh grad"></a><br><sub>Click to watch the 36-second demo (with sound).</sub></p>

## What you get

- **Every exhibitor**, read from the fair's own pages, then the best matches for your CV and target role researched in depth.
- **Openings with a status you can trust.** A script fetches every posting and decides its status: *Confirmed open*, *Listed for this fair*, or *Not verified*. The AI is never allowed to call a job open.
- **CV matches that quote your CV word for word**, plus the gaps a recruiter will notice.
- **A route through the fair**: who to visit first, an opening line for each booth, interview questions, company facts with sources.
- **One page for your phone**, with a visited checklist and copy buttons. It works offline at the venue.

## Install

Boothwise is a [Claude Code](https://claude.com/claude-code) skill. It needs Python 3.10 or later; `pypdf` is used for PDF CVs if installed.

```bash
git clone https://github.com/radwahamada1/boothwise
cp -r boothwise/skills/boothwise ~/.claude/skills/
pip install pypdf   # optional, for PDF CVs
```

On Windows (PowerShell): `Copy-Item -Recurse boothwise\skills\boothwise $HOME\.claude\skills\`

## Use

```
/boothwise <fair link> [target role] [CV file]
```

For example: `/boothwise https://example.com/career-fair/exhibitors "AI engineer" cv.pdf`

## How it stays honest

| Rule | How it is enforced |
|---|---|
| Never invent a vacancy | `jobfair.py verify` fetches each posting and writes `receipts.json`; the report reads status only from there |
| Never invent facts about you | Every CV claim must appear verbatim in your CV, or the report refuses to build |
| Never invent company facts | Every fact carries the link it came from |
| "Not found" is not "not hiring" | Where it searched is logged and shown |
| Keep you private | Searches use company and role names only; it never applies, registers or uploads anything for you |

## Interactive demo

Open [`demo/index.html`](demo/index.html) in a browser for the playable version with sound, pause and a scrubber. The animation, the soundtrack (synthesised from scratch in `demo/src/synth.py`) and the recorder are in `demo/src/`.

The demo uses exhibitor names from a real run on the AmCham Egypt Career Expo 2026 and a made-up CV.

## License

MIT
