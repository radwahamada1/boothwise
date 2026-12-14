"""Job fair toolkit: the parts of the Boothwise skill that must not be left to a model.

  init    create a run folder (extracts and redacts the CV)
  page    inventory a web page: text, image alts, links (to read exhibitor lists in full)
  jobs    read a company's public job board feed and record what is really listed
  verify  fetch every posting in run.json and decide its status
  check   validate run.json
  report  check, score, and build report.html, summary.md (the chat answer) and share.html
  share   rebuild share.html: a link that opens the plan in any browser, nothing installed (--full adds CV details)

An opening's status comes only from receipts.json, which only this script writes.
Standard library only; pypdf is used for PDF CVs when installed.
"""
import argparse
import datetime as dt
import html
import ipaddress
import json
import re
import socket
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

UA = "Mozilla/5.0 (compatible; boothwise/1.0)"
MAX_BYTES = 40_000_000
STALE_DAYS = 3
VIEWER = "https://radwahamada1.github.io/boothwise/view/"  # override with --viewer or BOOTHWISE_VIEWER
CLOSED = [
    "no longer accepting applications", "no longer available", "no longer open", "position has been filled",
    "job has expired", "this job is closed", "job is closed", "posting has closed", "applications are closed",
    "job you are looking for is no longer", "vacancy has expired", "position is closed", "job not found",
]
APPLY = re.compile(r"\b(apply|submit (your )?application|send (us )?your (cv|resume)|send cv|postuler|bewerben)\b|تقديم|قدم الآن")
CATEGORIES = ("target", "related", "internship")
ELIGIBLE = ("yes", "stretch", "no", "unclear")
RATINGS = {"skills": 4, "role": 3, "seniority": 3, "goals": 2}
FACTS = {"what": "What it does", "products": "Main products", "tech": "Technology", "ai_work": "AI work",
         "culture": "Culture and environment", "reputation": "Reputation", "location": "Location",
         "hiring_process": "Hiring process"}


class Fail(Exception):
    pass


def now():
    return dt.datetime.now().isoformat(timespec="seconds")


def squash(s):
    """Comparison form: case, spacing and punctuation vary between PDF text and the original."""
    return re.sub(r"[\W_]+", "", (s or "").casefold())


def load(path, default=None):
    if not path.exists():
        if default is not None:
            return default
        raise Fail(f"{path} does not exist. Run init first.")
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as e:
        raise Fail(f"{path.name} is not valid JSON: {e}")


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


# ---------- fetching ----------

def safe_url(url):
    p = urllib.parse.urlsplit(url)
    if p.scheme not in ("http", "https") or not p.hostname:
        raise Fail(f"not a web address: {url}")
    try:
        infos = socket.getaddrinfo(p.hostname, p.port or 443)
    except OSError:
        raise Fail(f"cannot find the server {p.hostname}")
    for i in infos:
        if not ipaddress.ip_address(i[4][0].split("%")[0]).is_global:
            raise Fail(f"refusing a private network address: {p.hostname}")
    return url


class SafeRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        safe_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def tls():
    """Windows' certificate store as seen by Python can hold expired roots; certifi's is current."""
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


OPENER = urllib.request.build_opener(SafeRedirect, urllib.request.HTTPSHandler(context=tls()))


def fetch(url, data=None):
    """Return (http status, final url, text). Network trouble raises Fail."""
    safe_url(url)
    url = urllib.parse.quote(url, safe="%/:=&?~#+!$,;'@()*[]")
    req = urllib.request.Request(url, data=data, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with OPENER.open(req, timeout=30) as r:
            raw = r.read(MAX_BYTES + 1)
            if len(raw) > MAX_BYTES:
                raise Fail("page is too large")
            return r.status, r.geturl(), raw.decode(r.headers.get_content_charset() or "utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, url, ""
    except Fail:
        raise
    except (OSError, ValueError, LookupError) as e:
        raise Fail(f"could not fetch: {e}")


class Page(HTMLParser):
    SKIP = {"script", "style", "noscript", "template", "svg"}

    def __init__(self, base=""):
        super().__init__(convert_charrefs=True)
        self.base, self.lines, self.links, self.alts, self.ld = base, [], [], [], []
        self.skip = 0
        self.in_ld = self.in_title = False
        self.title, self.a = "", None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in self.SKIP:
            self.skip += 1
            self.in_ld = tag == "script" and "ld+json" in (a.get("type") or "")
            if self.in_ld:
                self.ld.append("")
        elif tag == "title":
            self.in_title = True
        elif tag == "a" and a.get("href"):
            self.a = [urllib.parse.urljoin(self.base, a["href"]), []]
        elif tag == "img" and not self.skip:
            alt = (a.get("alt") or a.get("title") or "").strip()
            name = alt or urllib.parse.unquote((a.get("src") or "").rsplit("/", 1)[-1].split("?")[0])
            if name and not name.startswith("data:"):
                self.alts.append(name)
                if self.a:
                    self.a[1].append(f"[img {name}]")

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self.skip = max(0, self.skip - 1)
            self.in_ld = False
        elif tag == "title":
            self.in_title = False
        elif tag == "a" and self.a:
            self.links.append((self.a[0], " ".join(self.a[1]).strip()))
            self.a = None

    def handle_data(self, data):
        if self.in_ld:
            self.ld[-1] += data
        elif self.in_title and not self.skip:
            self.title += data
        elif not self.skip and data.strip():
            t = " ".join(data.split())
            self.lines.append(t)
            if self.a:
                self.a[1].append(t)

    @property
    def text(self):
        return "\n".join(self.lines)

    def postings(self):
        out = []

        def walk(x):
            if isinstance(x, list):
                for y in x:
                    walk(y)
            elif isinstance(x, dict):
                t = x.get("@type")
                if t == "JobPosting" or (isinstance(t, list) and "JobPosting" in t):
                    out.append(x)
                for y in x.values():
                    walk(y)
        for s in self.ld:
            try:
                walk(json.loads(s, strict=False))
            except ValueError:
                pass
        return out


def parse(text, base=""):
    p = Page(base)
    p.feed(text)
    p.close()
    return p


# ---------- init / page ----------

def cv_text(path):
    ext = path.suffix.lower()
    if ext == ".pdf":
        try:
            import pypdf
        except ImportError:
            raise Fail("pypdf is not installed for this Python. Install it (pip install pypdf), or read the CV yourself and pass a .txt.")
        text = "\n".join(p.extract_text() or "" for p in pypdf.PdfReader(str(path)).pages)
    elif ext == ".docx":
        xml = zipfile.ZipFile(path).read("word/document.xml").decode("utf-8")
        text = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"</w:p>|<w:br[^>]*/>", "\n", xml)))
    else:
        text = path.read_text(encoding="utf-8-sig")
    if len(text.strip()) < 200:
        raise Fail("almost no text came out of this CV (it may be a scan). Read it visually and pass a .txt instead.")
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "[email]", text)
    return re.sub(r"\+?\(?\d[\d ()-]{8,}\d", "[phone]", text)


def cmd_init(a):
    d = Path(a.dir)
    if (d / "run.json").exists():
        raise Fail(f"{d} already holds a run. Continue it, or choose another folder.")
    text = cv_text(Path(a.cv))
    d.mkdir(parents=True, exist_ok=True)
    (d / "evidence").mkdir(exist_ok=True)
    (d / "cv.txt").write_text(text, encoding="utf-8")
    save(d / "run.json", {
        "event": {"name": "", "url": a.url or "", "dates": "", "venue": "", "list_source": "",
                  "list_complete": "unknown", "listed_total": None, "notes": [], "researched_on": dt.date.today().isoformat()},
        "profile": {"target_role": a.role, "cv_file": str(Path(a.cv)), "summary": ""},
        "plan": {"opener": "", "before": [], "gaps": []},
        "companies": []})
    print(f"Created {d}. CV text: {len(text)} characters in cv.txt (email and phone removed).")


def cmd_page(a):
    code, final, text = fetch(a.url)
    print(f"HTTP {code}  {final}")
    if code != 200:
        print("Page not readable this way. Read it in a browser, or ask the user for the list.")
        return
    p = parse(text, final)
    print(f"TITLE: {' '.join(p.title.split())}")
    print(f"{len(p.text)} text characters, {len(p.links)} links, {len(p.alts)} images")
    if len(p.text) < 600 or "__NEXT_DATA__" in text or "ng-app" in text:
        print("WARNING: probably rendered by JavaScript. This inventory may be missing companies: check it in the browser.")
    if a.grep:
        rx = re.compile(a.grep, re.I)
        p.lines = [x for x in p.lines if rx.search(x)]
        p.links = [x for x in p.links if rx.search(x[0] + " " + x[1])]
        p.alts = [x for x in p.alts if rx.search(x)]
    for name, items in (("TEXT", p.lines), ("IMAGES (exhibitor logos often name the company)", p.alts),
                        ("LINKS", [f"{t or '-'} -> {u}" for u, t in p.links])):
        items = list(dict.fromkeys(items))
        print(f"\n== {name} ({len(items)})")
        print("\n".join(items[:a.max]))
        if len(items) > a.max:
            print(f"... {len(items) - a.max} MORE NOT SHOWN. Rerun with --max {len(items)}")


# ---------- job boards ----------

def board(ats, slug):
    """Return [(title, url, location, posted)] from a public, unauthenticated feed."""
    s = urllib.parse.quote(slug, safe="")
    urls = {
        "greenhouse": f"https://boards-api.greenhouse.io/v1/boards/{s}/jobs",
        "lever": f"https://api.lever.co/v0/postings/{s}?mode=json",
        "ashby": f"https://api.ashbyhq.com/posting-api/job-board/{s}",
        "smartrecruiters": f"https://api.smartrecruiters.com/v1/companies/{s}/postings?limit=100",
        "workable": f"https://apply.workable.com/api/v1/widget/accounts/{s}",
        "recruitee": f"https://{s}.recruitee.com/api/offers/",
    }

    def get(url):
        code, _, text = fetch(url)
        if code != 200:
            raise Fail(f"{ats} has no public board called '{slug}' (HTTP {code}). This does NOT mean they are not hiring.")
        try:
            return json.loads(text)
        except ValueError:
            raise Fail(f"{ats} returned something that is not a job feed for '{slug}'.")

    j = get(urls[ats])
    if ats == "greenhouse":
        return [(x["title"], x["absolute_url"], (x.get("location") or {}).get("name", ""), x.get("updated_at", "")) for x in j["jobs"]]
    if ats == "lever":
        return [(x["text"], x["hostedUrl"], (x.get("categories") or {}).get("location", ""), "") for x in j]
    if ats == "ashby":
        out = []
        for x in j["jobs"]:
            if x.get("isListed", True):
                extra = [y.get("location", "") for y in x.get("secondaryLocations") or []]
                loc = "; ".join(filter(None, [x.get("location", ""), *extra, "remote" if x.get("isRemote") else ""]))
                out.append((x["title"], x["jobUrl"], loc, x.get("publishedAt", "")))
        return out
    if ats == "smartrecruiters":
        rows, n = list(j["content"]), j["totalFound"]
        while len(rows) < min(n, 2000):
            more = get(urls[ats] + f"&offset={len(rows)}")["content"]
            if not more:
                break
            rows += more
        return [(x["name"], f"https://jobs.smartrecruiters.com/{s}/{x['id']}",
                 ", ".join(filter(None, [(x.get("location") or {}).get("city"), (x.get("location") or {}).get("country")])),
                 x.get("releasedDate", "")) for x in rows]
    if ats == "workable":
        return [(x["title"], x.get("url") or x.get("shortlink"), ", ".join(filter(None, [x.get("city"), x.get("country")])),
                 x.get("published_on", "")) for x in j.get("jobs", [])]
    return [(x["title"], x["careers_url"], x.get("location", ""), x.get("published_at", "")) for x in j["offers"]]


BOARD_LINKS = {
    "greenhouse": r"greenhouse\.io/(?:v1/boards/|embed/job_board(?:/js)?\?for=)?%s", "lever": r"lever\.co/(?:v0/postings/)?%s",
    "ashby": r"ashbyhq\.com/(?:posting-api/job-board/)?%s", "smartrecruiters": r"smartrecruiters\.com/(?:v1/companies/)?%s",
    "workable": r"workable\.com/(?:api/v1/widget/accounts/)?%s", "recruitee": r"%s\.recruitee\.com"}


def board_linked(ats, slug, source):
    """The company's own page must link to this board: a slug alone could be another company's."""
    try:
        code, final, text = fetch(source)
    except Fail:
        return False
    text = final + " " + html.unescape(text).replace("\\/", "/")
    rx = (r"(?<![\w-])" if ats == "recruitee" else "") + BOARD_LINKS[ats] % re.escape(slug) + r"(?![\w-])"
    return code == 200 and bool(re.search(rx, text, re.I))


def cmd_jobs(a):
    d = Path(a.dir)
    run = load(d / "run.json")
    if a.company not in {c["id"] for c in run["companies"]}:
        raise Fail(f"no company with id '{a.company}' in run.json. Add it first.")
    rows = board(a.ats, a.slug)
    print(f"{a.ats}/{a.slug}: {len(rows)} listed")
    if len(rows) >= 2000:
        print("NOTE: only the first 2000 were read. Also search this company's careers page.")
    if not rows:
        print("An empty feed can also mean a wrong name. Check the careers page before saying there are no openings.")
        return
    rx = re.compile(a.match, re.I)
    hits = [r for r in rows if rx.search(r[0])]
    linked = board_linked(a.ats, a.slug, a.source)
    if not linked:
        print(f"NOT RECORDED: {a.source} could not be read or does not link to this board, so it may belong to another "
              "company. verify will check each posting page instead.")
    feed = load(d / "receipts.json", {})
    for title, url, loc, posted in hits if linked else []:
        feed[key(a.company, title, url)] = {"status": "confirmed", "how": f"listed on the {a.ats} job board linked from {a.source}",
                                            "board_source": a.source, "checked": now(), "location": loc}
    save(d / "receipts.json", feed)
    print(f"{len(hits)} titles match /{a.match}/. Copy title and url exactly into run.json:")
    for title, url, loc, posted in hits[:a.max]:
        print(json.dumps({"title": title, "url": url, "location": loc, "posted": (posted or "")[:10]}, ensure_ascii=False))
    if len(hits) > a.max:
        print(f"... {len(hits) - a.max} MORE NOT SHOWN. Narrow --match or raise --max.")


def key(company, title, url):
    return f"{company}|{squash(title)}|{url}"


# ---------- verify ----------

def names(c):
    """Ways a page might name the company."""
    out = [c["name"], *c.get("aliases", [])]
    host = urllib.parse.urlsplit(c.get("website") or "").hostname or ""
    label = re.sub(r"^www\.", "", host).split(".")[0]
    if len(label) >= 4:
        out.append(label)
    return [squash(x) for x in out if len(squash(x)) >= 2]


def listed_at_fair(event_url, company, title, url, code, final, text):
    """True when the organiser's own page for this company lists the title."""
    def host(u):
        return (urllib.parse.urlsplit(u).hostname or "").removeprefix("www.")
    if code != 200 or not event_url or not host(event_url) == host(url) == host(final):
        return False
    slug = squash(urllib.parse.unquote(urllib.parse.urlsplit(final).path.rsplit("/", 1)[-1]))
    if not any(n in slug for n in names(company)):
        return False
    # The whole line, or the line up to a comma ("Data: 1-2 Years, 3-5 Years"). A shortened title must not pass.
    def flat(x):
        return " ".join(x.lower().split()).lstrip("*-•· ")
    t = flat(title)
    return len(squash(t)) >= 2 and any(flat(x) == t or flat(x).startswith(t + ",") for x in parse(text, final).lines)


SPLIT = re.compile(r"\s[-–—]\s|[|·•(),]|\s(?:at|@|in)\s", re.I)


def judge(company, title, code, final, text):
    """Decide a posting's status from what the server returned."""
    if code in (404, 410):
        return "closed", f"the posting page is gone (HTTP {code})"
    if code != 200:
        return "unverified", f"the site did not let the page be read (HTTP {code})"
    if "taleo.net/careersection" in final:  # drawn by script, from data held in the page
        page = squash(urllib.parse.unquote(html.unescape(text)))
        named = re.search(r'property="og:title" content="([^"]*)"', text)
        if not named or squash(urllib.parse.unquote(html.unescape(named[1]))) != squash(title):
            return "unverified", "the career site did not return this job: it may have closed"
        if not any(n in page + squash(final) for n in names(company)):
            return "unverified", "the page does not name this company"
        return "confirmed", "posting found on the company's own career site"
    p = parse(text, final)
    body, flat = p.text.casefold(), squash(p.text)
    for x in CLOSED:
        if x in body:
            return "closed", f"the page says: {x}"
    want = squash(title)
    posts = [x for x in p.postings() if squash(str(x.get("title", ""))) == want]
    for x in posts:
        until = str(x.get("validThrough") or "")[:10]
        if re.fullmatch(r"\d{4}-\d\d-\d\d", until) and until < dt.date.today().isoformat():
            return "closed", f"the posting expired on {until}"
    # The title must stand alone (a heading, or "Title - Place"), not sit inside a sentence or a longer title.
    if not posts and not any(want == squash(s) for x in [*p.lines, " ".join(p.title.split())] for s in [x, *SPLIT.split(x)]):
        return "unverified", "the page loaded but does not show this job title"
    where = flat + squash(p.title) + squash(final) + squash(json.dumps(posts, ensure_ascii=False))
    if not any(n in where for n in names(company)):
        return "unverified", "the page does not name this company"
    if not posts and not APPLY.search(body):
        return "unverified", "the title appears, but nothing on the page shows you can apply"
    return "confirmed", "posting page fetched, title and company found"


def cmd_verify(a):
    d = Path(a.dir)
    run, receipts = load(d / "run.json"), load(d / "receipts.json", {})
    for c in run["companies"]:
        for o in c.get("openings", []):
            k = key(c["id"], o["title"], o["url"])
            old = receipts.get(k)
            if old and "job board" in old["how"] and not stale(old):
                print(f"{old['status']:<11} {c['name']}: {o['title']} ({old['how']})")
                continue
            try:
                got = fetch(o["url"])
                if listed_at_fair(run["event"].get("url"), c, o["title"], o["url"], *got):
                    status, why = "fair", "listed for this company on the event's own site"
                else:
                    status, why = judge(c, o["title"], *got)
            except Fail as e:
                status, why = "unverified", str(e)
            f = d / "evidence" / Path(o.get("evidence_file") or "-").name
            if status == "unverified" and f.is_file():
                page = "".join(f"<p>{html.escape(x)}</p>" for x in f.read_text(encoding="utf-8", errors="replace").splitlines())
                s2, w2 = judge(c, o["title"], 200, o["url"], page)
                # The agent saved this text, so it can never count as confirmed.
                if s2 != "unverified":
                    status = "seen" if s2 == "confirmed" else s2
                    why = "the AI agent read the page in a browser; the script could not check it"
            receipts[k] = {"status": status, "how": why, "checked": now()}
            print(f"{status:<11} {c['name']}: {o['title']} ({why})")
    save(d / "receipts.json", receipts)


def stale(r):
    return (dt.datetime.now() - dt.datetime.fromisoformat(r["checked"])).days >= STALE_DAYS


def status_of(c, o, receipts):
    r = receipts.get(key(c["id"], o["title"], o["url"]))
    if not r:
        return {"status": "unverified", "how": "not checked"}
    if r["status"] in ("confirmed", "seen", "fair") and stale(r):
        return {"status": "unverified", "how": f"last confirmed {r['checked'][:10]}, check again"}
    return r


# ---------- check ----------

def is_url(u):
    return isinstance(u, str) and re.match(r"https?://[^\s]+\.[^\s]+", u)


def problems(run, cv):
    errs, flat, ids = [], squash(cv), set()

    def sourced(x, where):
        if not isinstance(x, dict) or not str(x.get("text", "")).strip():
            errs.append(f"{where}: needs text. If nothing was found, leave the item out.")
        elif not x.get("sources") or not all(is_url(u) for u in x["sources"]):
            errs.append(f"{where}: needs at least one real source link in 'sources'.")

    def quoted(q, where):
        if len(squash(q)) < 8 or squash(q) not in flat:
            errs.append(f"{where}: cv_quote is not in the CV: {q!r}")

    if not run["event"].get("name"):
        errs.append("event.name is empty")
    if run["event"].get("list_complete") not in ("yes", "no", "unknown"):
        errs.append("event.list_complete must be yes, no or unknown")
    for i, x in enumerate(run["event"].get("notes", [])):
        sourced(x, f"event.notes[{i}]")
    if not run["companies"]:
        errs.append("no companies")
    for c in run["companies"]:
        w = c.get("id") or c.get("name") or "company with no id"
        if not c.get("id") or not c.get("name"):
            errs.append(f"{w}: needs id and name")
            continue
        if c["id"] in ids:
            errs.append(f"{w}: duplicate id")
        ids.add(c["id"])
        for f in ("website", "careers_url"):
            if c.get(f) and not is_url(c[f]):
                errs.append(f"{w}.{f}: not a web link")
        if c.get("tier") not in ("deep", "listed"):
            errs.append(f"{w}.tier must be deep or listed")
        if c.get("tier") != "deep":
            if not c.get("why"):
                errs.append(f"{w}: say in 'why' why it was not researched further")
            continue
        fit = c.get("fit") or {}
        for r in RATINGS:
            v = fit.get(r)
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= 5:
                errs.append(f"{w}.fit.{r} must be a number from 0 to 5")
        if not fit.get("reason"):
            errs.append(f"{w}.fit.reason is empty")
        for k, x in (c.get("facts") or {}).items():
            if k not in FACTS:
                errs.append(f"{w}.facts.{k}: unknown. Use: {', '.join(FACTS)}")
            else:
                sourced(x, f"{w}.facts.{k}")
        wi = c.get("walk_in") or {}
        if wi.get("answer", "not_stated") not in ("yes", "no", "not_stated"):
            errs.append(f"{w}.walk_in.answer must be yes, no or not_stated")
        elif wi.get("answer") in ("yes", "no"):
            sourced(wi, f"{w}.walk_in")
        if not c.get("search_log"):
            errs.append(f"{w}.search_log is empty: list where you looked for openings")
        for i, o in enumerate(c.get("openings", [])):
            ow = f"{w}.openings[{i}]"
            if not o.get("title") or not is_url(o.get("url")):
                errs.append(f"{ow}: needs title and url")
                o.setdefault("title", "?"), o.setdefault("url", "?")
            if "status" in o:
                errs.append(f"{ow}: remove 'status'. Only the verify command decides it.")
            if o.get("category") not in CATEGORIES:
                errs.append(f"{ow}.category must be one of {CATEGORIES}")
            if o.get("eligible") not in ELIGIBLE or not o.get("eligible_reason"):
                errs.append(f"{ow}: needs eligible {ELIGIBLE} and eligible_reason")
            for m in o.get("matched", []):
                quoted(m.get("cv_quote", ""), f"{ow}.matched")
        iv = c.get("interview") or {}
        for i, x in enumerate(iv.get("reported", [])):
            sourced(x, f"{w}.interview.reported[{i}]")
        for f in ("practice_hr", "practice_technical"):
            if not iv.get(f):
                errs.append(f"{w}.interview.{f} is empty")
        pitch = c.get("pitch") or {}
        if not pitch.get("opener") or not pitch.get("points"):
            errs.append(f"{w}.pitch needs opener and points")
        for x in pitch.get("points", []):
            quoted(x.get("cv_quote", ""), f"{w}.pitch.points")
    return errs


def cmd_check(a):
    d = Path(a.dir)
    run = load(d / "run.json")
    errs = problems(run, (d / "cv.txt").read_text(encoding="utf-8"))
    if errs:
        raise Fail(f"{len(errs)} problems:\n- " + "\n- ".join(errs))
    total = run["event"].get("listed_total")
    if total and total != len(run["companies"]):
        print(f"NOTE: the event lists {total} companies but run.json has {len(run['companies'])}.")
    print("OK")


# ---------- score ----------

def score(c, receipts):
    fit = sum(c["fit"][r] * w for r, w in RATINGS.items())  # 0-60
    hiring, why, confirmed = 0, "no open role found", False
    for o in c.get("openings", []):
        st = status_of(c, o, receipts)["status"]
        if st == "closed" or o["eligible"] == "no":
            continue
        base = {"confirmed": {"target": 40, "related": 28, "internship": 28},
                "fair": {"target": 36, "related": 26, "internship": 26},
                "seen": {"target": 26, "related": 18, "internship": 18},
                "unverified": {"target": 12, "related": 8, "internship": 8}}[st][o["category"]]
        if o["eligible"] != "yes":
            base *= 0.6
        confirmed = confirmed or st in ("confirmed", "fair")
        if base > hiring:
            hiring, why = base, f"{o['category']} role, " + {"seen": "seen in browser", "fair": "listed for this fair"}.get(st, st)
    if (c.get("walk_in") or {}).get("answer") == "yes":
        hiring, why = min(40, hiring + 8), why + " + takes CVs at the fair"
    total = round(fit + hiring)
    band = "first" if total >= 70 and fit >= 36 and confirmed else "worth" if total >= 50 else "time"
    return {"total": total, "fit": round(fit), "hiring": round(hiring), "why": why, "band": band}


# ---------- main ----------

def scored(d):
    run, receipts = load(d / "run.json"), load(d / "receipts.json", {})
    errs = problems(run, (d / "cv.txt").read_text(encoding="utf-8"))
    if errs:
        raise Fail(f"not building a report with {len(errs)} problems:\n- " + "\n- ".join(errs))
    deep = [c for c in run["companies"] if c["tier"] == "deep"]
    for c in deep:
        c["score"] = score(c, receipts)
        for o in c.get("openings", []):
            o["check"] = status_of(c, o, receipts)
    order = {"first": 0, "worth": 1, "time": 2}
    deep.sort(key=lambda c: (order[c["score"]["band"]], -c["score"]["total"], c["name"]))
    return run, deep, [c for c in run["companies"] if c["tier"] != "deep"]


def cmd_report(a):
    import report
    d = Path(a.dir)
    run, deep, listed = scored(d)
    out = d / "report.html"
    out.write_text(report.build(run, deep, listed, FACTS), encoding="utf-8")
    share = write_share(d, run, deep, listed, None, False)
    sm = d / "summary.md"
    sm.write_text(report.summary(run, deep, listed, out.resolve(), share.resolve()), encoding="utf-8")
    print(out)
    print(sm)
    print(share)
    for i, c in enumerate(deep, 1):
        s = c["score"]
        print(f"{i}. {c['name']}: {s['total']} (fit {s['fit']}/60, hiring {s['hiring']}/40, {s['why']})")


def write_share(d, run, deep, listed, viewer, full):
    import os
    import report
    viewer = viewer or os.environ.get("BOOTHWISE_VIEWER") or VIEWER
    if not re.match(r"https://[^\s#]+/$", viewer):
        raise Fail("the viewer must be an https address ending in /")
    data = report.share_data(run, deep, listed, full=full)
    link = report.share_link(data, viewer)
    out = d / "share.html"
    out.write_text(report.share_page(link, data), encoding="utf-8")
    return out


def cmd_share(a):
    d = Path(a.dir)
    out = write_share(d, *scored(d), a.viewer, a.full)
    print(out)
    print(f"{'Full plan, with CV details' if a.full else 'No CV details'}. "
          "Give the user share.html; never copy the link into chat yourself.")


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init")
    p.add_argument("dir"), p.add_argument("--cv", required=True), p.add_argument("--role", required=True), p.add_argument("--url")
    p = sub.add_parser("page")
    p.add_argument("url"), p.add_argument("--grep"), p.add_argument("--max", type=int, default=300)
    p = sub.add_parser("jobs")
    p.add_argument("dir"), p.add_argument("--company", required=True)
    p.add_argument("--ats", required=True, choices=["greenhouse", "lever", "ashby", "smartrecruiters", "workable", "recruitee"])
    p.add_argument("--slug", required=True)
    p.add_argument("--source", required=True, help="company page that links to this job board")
    p.add_argument("--match", default=r"\b(AI|ML|LLM|NLP|data|machine|deep|learning|intern\w*|trainee|graduate|junior|python|software|backend)\b")
    p.add_argument("--max", type=int, default=60)
    p = sub.add_parser("share")
    p.add_argument("dir"), p.add_argument("--full", action="store_true", help="also include CV quotes, gaps and practice questions")
    p.add_argument("--viewer", help="address of your own copy of the viewer page")
    for n in ("verify", "check", "report"):
        sub.add_parser(n).add_argument("dir")
    a = ap.parse_args()
    try:
        globals()["cmd_" + a.cmd](a)
    except Fail as e:
        sys.exit(f"ERROR: {e}")


if __name__ == "__main__":
    main()
