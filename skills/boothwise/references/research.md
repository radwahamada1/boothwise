# Researching one company

Identify the right company first: names repeat across countries. Match country and industry with the event's entry.

## Openings (most important)

Work down this list and log each step in `search_log`, including those that found nothing.

1. **Careers page.** Find it from the company's own site. Look at what its job links point to.
2. **Job board feed.** If they lead to one of these, read the feed. It is complete and confirms postings automatically:

   | Job links contain | `--ats` | `--slug` |
   |---|---|---|
   | `greenhouse.io/<x>` | greenhouse | x |
   | `jobs.lever.co/<x>` | lever | x |
   | `jobs.ashbyhq.com/<x>` | ashby | x |
   | `smartrecruiters.com/<x>` | smartrecruiters | x |
   | `apply.workable.com/<x>` | workable | x |
   | `<x>.recruitee.com` | recruitee | x |

   ```
   S jobs <folder> --company <id> --ats <ats> --slug <x> --source <careers page>
   ```
   `--source` must be the page on the company's own site that links to the board; otherwise nothing is recorded and `verify` checks each posting instead. Take the slug from that link. Never guess it: another company may own that name. Use `--match` for other job titles.
3. **Other systems** (Workday, SuccessFactors, Oracle, Taleo, Zoho): read in the built-in browser, filter by the user's country.
4. **Search**, for roles that appear elsewhere: `"<company>" "<role>" jobs <country>`. In Egypt and the region also try WUZZUF, Bayt, Forasna, Tanqeeb. Prefer the company's own link over an aggregator's.

Look for the target role, then its other names (AI Engineer: Machine Learning Engineer, LLM Engineer, GenAI Engineer, NLP Engineer, AI Developer, Data Scientist), then backend or Python roles with AI work, then internships and graduate programmes.

Set `eligible` by reading the posting:
- `no`: needs a country, work permit, degree or clearance the user lacks, or 3+ more years than they have. Also an internship open only to current students, once they have graduated.
- `stretch`: one or two clear gaps.
- `unclear`: the posting doesn't say.
- `yes`: meets the stated requirements.

## Facts

Company site first, then news, engineering blog, GitHub. For culture and reputation, use reviews, say how many and how old they are, and give both sides. Reviews are opinions: "reviewers say".

## Interview

- `reported`: only what candidates or the company published, with link and year. Never "they probably ask".
- `practice_hr`, `practice_technical`: 3-5 and 5-8 questions you write from the posting's requirements and the user's projects. At least two should go after the user's own projects ("why a custom loop rather than LangGraph?"), and one after a gap. Add a `hint`: what a good answer covers.

## Pitch

- `opener`: two or three sentences to say aloud, under 60 words, naming something specific this company does that you sourced. No flattery.
- `points`: 2-4, each linking one need of theirs to one thing in the CV.
- `ask`: 2-3 questions that show research and can't be answered from their site. If walk-in CVs or an opening is unconfirmed, ask that.

## Fit ratings (0-5)

- `skills`: overlap between CV and what they ask for
- `role`: how close their work is to the target role
- `seniority`: do they hire at the user's level
- `goals`: location, domain and growth against what the user wants

3 is average. Use the range: if everyone scores 4, the ranking is useless.
