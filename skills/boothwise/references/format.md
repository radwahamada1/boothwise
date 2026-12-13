# run.json

`init` creates the file. `event.list_complete`: yes, no or unknown. `event.listed_total`: how many companies the event lists. `event.notes`: sourced items about registration, CVs, on-site interviews. `plan.opener`: a 30-second introduction; `plan.before`: to-dos; `plan.gaps`: skills several companies want that the CV lacks.

A company that isn't researched:
```json
{"id": "acme", "name": "Acme", "tier": "listed", "industry": "Construction", "website": "https://…", "careers_url": "https://…", "why": "Construction; no software roles"}
```

A researched one. Leave out any fact you didn't find:
```json
{
  "id": "acme", "name": "Acme", "aliases": ["Acme Egypt"], "tier": "deep",
  "booth": "", "industry": "Fintech", "website": "https://…", "careers_url": "https://…",
  "fit": {"skills": 4, "role": 3, "seniority": 4, "goals": 3, "reason": "One or two sentences"},
  "facts": {
    "what":     {"text": "…", "sources": ["https://…"]},
    "products": {}, "tech": {}, "ai_work": {}, "culture": {}, "reputation": {}, "location": {}, "hiring_process": {}
  },
  "walk_in": {"answer": "not_stated"},
  "search_log": ["Careers page: 12 roles, 2 match", "WUZZUF: none"],
  "openings": [{
    "title": "exactly as posted", "url": "the posting itself, not a search page", "location": "",
    "category": "target | related | internship",
    "eligible": "yes | stretch | no | unclear", "eligible_reason": "…",
    "matched": [{"requirement": "RAG", "cv_quote": "copied from cv.txt"}],
    "gaps": ["Kubernetes"],
    "evidence_file": "only if read in the browser"
  }],
  "interview": {
    "skills": ["…"],
    "reported": [{"text": "…", "sources": ["https://…"]}],
    "practice_hr": [{"q": "…", "hint": "…"}],
    "practice_technical": [{"q": "…", "hint": "…"}]
  },
  "pitch": {
    "opener": "…",
    "points": [{"say": "…", "cv_quote": "copied from cv.txt"}],
    "ask": ["…"]
  }
}
```

`walk_in` with yes or no needs `text` and `sources`.

Scoring: fit (60) = skills×4 + role×3 + seniority×3 + goals×2. Hiring (40) = the best opening: confirmed target 40, confirmed related or internship 28, listed for this fair 36 or 26, seen in browser 26 or 18, unverified 12 or 8, times 0.6 when stretch or unclear; not-eligible and closed ones count nothing; plus 8 if CVs are taken at the fair. "Visit first" needs 70+, fit of at least 36, and an eligible opening that is confirmed or listed for this fair.
