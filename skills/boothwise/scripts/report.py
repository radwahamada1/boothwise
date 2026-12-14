"""Builds the self-contained report page. All text from the web is escaped here."""
import hashlib
import html
import re
import urllib.parse


def e(x):
    return html.escape(str(x if x is not None else ""), quote=True)


def link(url, text=None):
    if not re.match(r"https?://", str(url or "")):
        return e(text or url)
    return f'<a href="{e(url)}" target="_blank" rel="noopener noreferrer">{e(text or urllib.parse.urlsplit(url).hostname)}</a>'


def src(x):
    return f'<span class="src">{" ".join(link(u) for u in x.get("sources", []))}</span>'


def ul(items):
    items = list(items or [])
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>" if items else ""


def qa(items):
    out = []
    for x in items or []:
        x = x if isinstance(x, dict) else {"q": x}
        out.append(e(x.get("q")) + (f'<div class="sub">{e(x["hint"])}</div>' if x.get("hint") else ""))
    return ul(out)


STATUS = {"confirmed": "Confirmed open", "fair": "Listed for this fair", "seen": "Seen in browser", "unverified": "Not verified", "closed": "Closed"}
CAT = {"target": "Target role", "related": "Related role", "internship": "Internship"}
ELIG = {"yes": "You qualify", "stretch": "A stretch", "no": "Not for you yet", "unclear": "Level not stated"}
BAND = {"first": "Visit first", "worth": "Worth a visit", "time": "If you have time"}
NAME = "Boothwise"

# The mark: a visitor badge with a route across the fair floor.
MARK = ('<rect x="6" y="3" width="36" height="42" rx="9" fill="{badge}"/><rect x="18" y="8" width="12" height="4" rx="2" fill="{cut}"/>'
        '<path d="M15 36V27.5a4 4 0 0 1 4-4h10a4 4 0 0 0 4-4V19" fill="none" stroke="{line}" stroke-width="4" stroke-linecap="round"/>'
        '<circle cx="15" cy="36" r="4" fill="{line}"/><circle cx="33" cy="19" r="4.5" fill="{line}"/>')


def mark(badge, cut, line):
    return MARK.format(badge=badge, cut=cut, line=line)


FAVICON = "data:image/svg+xml," + urllib.parse.quote(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">' + mark("#2836d9", "#ffffff", "#d8f24a") + "</svg>")
LOGO = ('<svg class="mark" viewBox="0 0 48 48" aria-hidden="true">' + mark("var(--brand)", "var(--bg)", "var(--lime)") + "</svg>")


def opening(o):
    ck = o["check"]
    meta = " · ".join(e(x) for x in (CAT[o["category"]], o.get("location"), ELIG[o["eligible"]]) if x)
    checked = f', checked {e(ck["checked"][:10])}' if ck.get("checked") else ""
    matched = ul(f'{e(m.get("requirement"))}<div class="sub">Your CV: “{e(m["cv_quote"])}”</div>' for m in o.get("matched", []))
    gaps = ul(e(g) for g in o.get("gaps", []))
    return (f'<div class="job"><span class="chip {ck["status"]}">{STATUS[ck["status"]]}</span><div class="jt">{link(o["url"], o["title"])}</div>'
            f'<div class="sub">{meta}</div><p>{e(o["eligible_reason"])}</p>'
            + more("How your CV matches", (f"<h5>You match</h5>{matched}" if matched else "") + (f"<h5>Prepare for</h5>{gaps}" if gaps else ""))
            + f'<div class="sub how">Check: {e(ck["how"])}{checked}</div></div>')


def more(title, body):
    return f"<details><summary>{title}</summary><div class='in'>{body}</div></details>" if body else ""


def card(i, c, facts):
    s, pid = c["score"], e(c["id"])
    wi = c.get("walk_in") or {}
    walk = {"yes": "Yes. ", "no": "No. "}.get(wi.get("answer"))
    walk = walk + e(wi["text"]) + " " + src(wi) if walk else "not stated. Ask at the booth."
    mine = "".join(opening(o) for o in c.get("openings", []) if o["eligible"] != "no" and o["check"]["status"] != "closed")
    rest = "".join(opening(o) for o in c.get("openings", []) if o["eligible"] == "no" or o["check"]["status"] == "closed")
    mine = mine or '<p class="none">No matching role open to you was found. Ask what is coming up.</p>'
    info = "".join(f"<dt>{label}</dt><dd>{e(c['facts'][k]['text'])} {src(c['facts'][k])}</dd>" if k in (c.get("facts") or {})
                   else f'<dt>{label}</dt><dd class="none">Nothing reliable found</dd>' for k, label in facts.items())
    iv, pitch = c.get("interview") or {}, c["pitch"]
    reported = ul(e(x["text"]) + " " + src(x) for x in iv.get("reported", [])) or '<p class="none">No candidate reports found.</p>'
    points = ul(f'{e(x["say"])}<div class="sub">From your CV: “{e(x["cv_quote"])}”</div>' for x in pitch["points"])
    head = [e(x) for x in (f"Booth {c['booth']}" if c.get("booth") else "", c.get("industry")) if x]
    if c.get("careers_url"):
        head.append(link(c["careers_url"], "Careers page"))
    prep = (f'<h5>Likely to be tested</h5>{ul(e(x) for x in iv.get("skills", []))}<h5>Reported by candidates</h5>{reported}'
            f'<h5>HR practice <i>(written for you, not from the company)</i></h5>{qa(iv.get("practice_hr"))}'
            f'<h5>Technical practice <i>(written for you, not from the company)</i></h5>{qa(iv.get("practice_technical"))}')
    return f'''<article class="card" id="c-{pid}" data-band="{s["band"]}">
<header><span class="num">{i}</span><div class="ttl"><h3>{e(c["name"])}</h3><div class="sub">{" · ".join(head)}</div></div><span class="band {s["band"]}">{BAND[s["band"]]}</span></header>
<p>{e(c["fit"]["reason"])}</p>
<div class="meter" role="img" aria-label="Score {s["total"]} of 100: fit {s["fit"]} of 60, hiring {s["hiring"]} of 40"><div class="track"><i class="f" style="width:{s["fit"]}%"></i><i class="h" style="width:{s["hiring"]}%"></i></div><div class="key"><b>{s["total"]}</b> of 100 <span><i class="dot f"></i>Fit {s["fit"]}/60</span><span><i class="dot h"></i>Hiring {s["hiring"]}/40</span></div></div>
<section class="say"><h4>Open with</h4><p id="p-{pid}">{e(pitch["opener"])}</p><button class="copy" data-c="p-{pid}">Copy</button></section>
<h4>Roles to ask about</h4>{mine}
<p class="sub">CVs at the booth: {walk}</p>
<div class="mores">{more("Roles to mention, not apply for", rest)}{more("Why you fit, and what to ask", points + "<h5>Ask the recruiter</h5>" + ul(e(x) for x in pitch.get("ask", [])))}{more("Interview preparation", prep)}{more("About the company", f"<dl>{info}</dl>")}{more("Where openings were searched", ul(e(x) for x in c["search_log"]))}</div>
<footer><label class="chk"><input type="checkbox" data-k="v-{pid}" data-v="{pid}"> Visited</label><textarea data-k="n-{pid}" rows="1" aria-label="Notes for {e(c["name"])}" placeholder="Who you met, next step"></textarea></footer>
</article>'''


CSS = '''
:root{color-scheme:light dark;--bg:light-dark(#fff,#111214);--soft:light-dark(#f1f2f0,#1b1d20);--card:light-dark(#fff,#17191c);--ink:light-dark(#15171a,#eef0ee);--mute:light-dark(#595e63,#a3a9ad);--line:light-dark(#dcdfdb,#30343a);
--brand:light-dark(#2836d9,#4552f0);--link:light-dark(#2836d9,#a3acff);--lime:#d8f24a;--ok:light-dark(#12613a,#86dba8);--okb:light-dark(#dcf3e4,#15372a);--fair:light-dark(#2836d9,#b9c0ff);--fairb:light-dark(#e6e8ff,#262c66);--warn:light-dark(#754b00,#f0c777);--warnb:light-dark(#fbeccb,#3b2e14);--bad:light-dark(#98281f,#f5a69e);--badb:light-dark(#fbe1de,#432422)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}[hidden]{display:none!important}html{scroll-behavior:smooth;scroll-padding-top:76px}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Segoe UI Variable Text","Segoe UI",system-ui,-apple-system,Roboto,sans-serif;overflow-wrap:anywhere}
h1,h2,h3,.logo,.num,.key b{font-family:"Segoe UI Variable Display","Segoe UI",system-ui,-apple-system,Roboto,sans-serif;letter-spacing:-.015em}
h1{font-size:clamp(2rem,6vw,3.1rem);line-height:1.06;margin:0;font-weight:700;text-wrap:balance}h2{font-size:1.5rem;line-height:1.2;margin:0 0 14px}h3{margin:0;font-size:1.35rem;line-height:1.2}h4{margin:20px 0 6px;font-size:1rem}h5{margin:14px 0 2px;font-size:.95rem}h5 i{font-weight:400;font-style:normal;color:var(--mute)}
p{margin:8px 0}a{color:var(--link);text-underline-offset:3px}ul,ol{margin:4px 0;padding-left:20px}li{margin:5px 0}
.sub,.src,.none{color:var(--mute);font-size:.9rem}.src a{margin-right:6px}:focus-visible{outline:3px solid var(--link);outline-offset:2px}
.top{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line)}.top div.row{max-width:1120px;margin:auto;padding:10px 16px;display:flex;align-items:center;justify-content:space-between;gap:12px}
.logo{display:flex;align-items:center;gap:8px;white-space:nowrap;flex:none;font-weight:700;font-size:1.2rem;color:var(--ink);text-decoration:none}.mark{width:36px;height:36px;flex:none}.prog{font-size:.9rem;color:var(--mute);display:flex;align-items:center;gap:10px}.prog progress{width:84px;height:8px;border:0;border-radius:4px;overflow:hidden;background:var(--line);accent-color:var(--brand)}progress::-webkit-progress-bar{background:var(--line)}progress::-webkit-progress-value{background:var(--brand)}
main{max-width:1120px;margin:auto;padding:20px 16px 72px}main>section{margin-top:48px}
.hero{background:#2836d9;color:#fff;border-radius:24px;padding:22px 24px 28px;position:relative;margin-top:0!important}.slot{display:block;width:76px;height:12px;border-radius:6px;background:var(--bg);margin:0 auto 24px}.hero a{color:#fff}.when{margin:12px 0 0;font-size:1.05rem;max-width:62ch}
.nums{display:flex;flex-wrap:wrap;gap:8px 12px;margin:22px 0 0;padding:0;list-style:none}.nums li{margin:0;padding:6px 14px;border-radius:99px;border:1px solid #ffffff73}.nums li.hi{background:var(--lime);color:#15171a;border-color:var(--lime);font-weight:600}
.notes{margin-top:16px;color:var(--mute)}
.route{list-style:none;margin:0;padding:0}.route li{margin:0;position:relative;display:grid;grid-template-columns:44px 1fr auto;gap:12px;padding:10px 0;align-items:start}.route li:not(:last-child)::before{content:"";position:absolute;left:20px;top:50px;bottom:-12px;width:4px;background:var(--line)}
.num{display:grid;place-items:center;width:44px;height:44px;border-radius:50%;background:var(--brand);color:#fff;font-weight:700;font-size:1.15rem;flex:none;position:relative}.route a.go{font-weight:700;font-size:1.1rem;color:inherit;text-decoration:none;display:block}.route a.go:hover{text-decoration:underline}.route .first .num{background:var(--lime);color:#15171a}.route li.done .num{background:var(--okb);color:var(--ok)}.route li.done a.go{text-decoration:line-through;color:var(--mute)}
.pts{font-weight:700;font-variant-numeric:tabular-nums;padding-top:2px}
.two{display:grid;gap:40px}.ready{display:grid;gap:20px}.say{background:var(--soft);border-radius:14px;padding:14px 16px;margin:14px 0}.say h4{margin:0}.say p{font-size:1.05rem}.todo{list-style:none;padding:0}.todo li{margin:0}.todo label,.chk{display:flex;gap:12px;align-items:flex-start;min-height:44px;padding:9px 0;cursor:pointer}input[type=checkbox]{width:22px;height:22px;flex:none;margin:1px 0 0;accent-color:var(--brand)}.todo input:checked+span{text-decoration:line-through;color:var(--mute)}
button{font:inherit;font-weight:600;min-height:44px;padding:8px 16px;border:1px solid var(--line);border-radius:99px;background:var(--bg);color:inherit;cursor:pointer}button:hover{border-color:var(--link)}button[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}.bar{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 18px}
.cards{display:grid;gap:20px;align-items:start}.card{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:20px}.card>header{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin-bottom:12px}.ttl{flex:1 1 150px}.band{font-size:.9rem;font-weight:600;border-radius:99px;padding:4px 12px;background:var(--soft)}.band.first{background:var(--lime);color:#15171a}
.track{display:flex;gap:2px;height:8px;border-radius:4px;background:var(--soft);overflow:hidden}.track .f,.dot.f{background:var(--brand)}.track .h,.dot.h{background:light-dark(#8aa000,#d8f24a)}.meter{margin:14px 0}.key{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 12px;font-size:.9rem;color:var(--mute);margin-top:6px}.key b{font-size:1.25rem;color:var(--ink);margin-right:-6px}.dot{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:5px}
.job{border-top:1px solid var(--line);padding:12px 0}.job p{margin:4px 0}.jt{font-weight:600;margin-top:6px}.how{margin-top:6px}.job details{border:0}.job summary{font-weight:400;color:var(--link);justify-content:flex-start;min-height:44px;padding:9px 0}.in>.job:first-child{border:0;padding-top:0}.chip{display:inline-block;border-radius:99px;padding:2px 11px;font-size:.875rem;font-weight:600}.confirmed{color:var(--ok);background:var(--okb)}.chip.fair{color:var(--fair);background:var(--fairb)}.seen,.unverified{color:var(--warn);background:var(--warnb)}.closed{color:var(--bad);background:var(--badb)}
.mores{margin-top:14px}details{border-top:1px solid var(--line)}summary{cursor:pointer;min-height:48px;padding:12px 0;font-weight:600;display:flex;justify-content:space-between;gap:12px;list-style:none}summary::-webkit-details-marker{display:none}summary::after{content:"";width:9px;height:9px;border:solid var(--mute);border-width:0 2px 2px 0;transform:rotate(45deg);margin:6px 5px 0 0;flex:none}details[open]>summary::after{transform:rotate(-135deg);margin-top:11px}.in{padding-bottom:16px}
dl{margin:0}dt{font-weight:600;margin-top:10px}dd{margin:0}.card>footer{display:flex;gap:16px;align-items:center;border-top:1px solid var(--line);padding-top:14px}.chk{flex:none;font-weight:600}textarea,input[type=search]{flex:1;font:inherit;width:100%;min-height:44px;background:var(--soft);color:inherit;border:1px solid transparent;border-radius:12px;padding:9px 13px;field-sizing:content}input[type=search]{max-width:420px;field-sizing:fixed}
.others{list-style:none;padding:0;margin:14px 0 0}.others li{margin:0;padding:11px 0;border-top:1px solid var(--line)}.others a{font-weight:600}
@media(min-width:900px){.two{grid-template-columns:1.25fr 1fr;gap:64px}.hero{padding:24px 44px 40px}.cards{grid-template-columns:1fr 1fr}.card{padding:24px}.others{columns:2;column-gap:40px}.others li{break-inside:avoid}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
@media print{.top,.bar,.card>footer,.copy,input[type=search]{display:none!important}.cards,.two{display:block}.card{margin-bottom:16px}.hero{background:none;color:#000;padding:0}.hero a{color:#000}}
'''

JS = '''
const K=document.body.dataset.run,$=(s,r=document)=>[...r.querySelectorAll(s)];
function prog(){const v=$("[data-v]");const d=v.filter(x=>x.checked);v.forEach(x=>document.getElementById("r-"+x.dataset.v).classList.toggle("done",x.checked));
const p=document.querySelector(".prog");p.querySelector("span").textContent=d.length+" of "+v.length+" visited";const b=p.querySelector("progress");b.max=v.length||1;b.value=d.length}
$("[data-k]").forEach(el=>{const k=K+el.dataset.k,c=el.type==="checkbox";
try{const v=localStorage.getItem(k);if(v!==null){c?el.checked=v==="1":el.value=v}}catch(_){}
el.addEventListener(c?"change":"input",()=>{try{localStorage.setItem(k,c?(el.checked?"1":"0"):el.value)}catch(_){}prog()})});prog();
$(".bar button").forEach(b=>b.onclick=()=>{$(".bar button").forEach(x=>x.setAttribute("aria-pressed",x===b));
$(".card").forEach(a=>a.hidden=b.dataset.f!=="all"&&a.dataset.band!==b.dataset.f)});
$(".route a.go").forEach(a=>a.addEventListener("click",()=>document.querySelector(".bar [data-f=all]").click()));
$(".copy").forEach(b=>b.onclick=async()=>{const t=document.getElementById(b.dataset.c);let ok=false;try{await navigator.clipboard.writeText(t.textContent);ok=true}catch(_){const r=document.createRange();r.selectNodeContents(t);const s=getSelection();s.removeAllRanges();s.addRange(r);try{ok=document.execCommand("copy")}catch(_){}}b.textContent=ok?"Copied":"Selected";setTimeout(()=>b.textContent="Copy",1600)});
const q=document.querySelector("input[type=search]");if(q)q.oninput=()=>$(".others li").forEach(l=>l.hidden=!l.textContent.toLowerCase().includes(q.value.toLowerCase()));
addEventListener("beforeprint",()=>$("details").forEach(d=>d.open=true));
'''


def build(run, deep, listed, facts):
    ev, plan = run["event"], run.get("plan") or {}
    roles = [o for c in deep for o in c.get("openings", []) if o["eligible"] != "no"]
    n = sum(o["check"]["status"] == "confirmed" for o in roles)
    nf = sum(o["check"]["status"] == "fair" for o in roles)
    complete = {"yes": f"All {len(run['companies'])} exhibitors considered",
                "no": "Exhibitor list incomplete: some could not be read"}.get(ev.get("list_complete"), "Exhibitor list may be incomplete")
    route = "".join(f'<li id="r-{e(c["id"])}" class="{c["score"]["band"]}"><span class="num">{i}</span><div><a class="go" href="#c-{e(c["id"])}">{e(c["name"])}</a>'
                    f'<div class="sub">{e(" · ".join(x for x in (BAND[c["score"]["band"]], "Booth " + str(c["booth"]) if c.get("booth") else "", c["score"]["why"]) if x))}</div></div>'
                    f'<span class="pts">{c["score"]["total"]}</span></li>' for i, c in enumerate(deep, 1))
    others = "".join(f'<li>{link(c["website"], c["name"]) if c.get("website") else "<b>" + e(c["name"]) + "</b>"} <span class="sub">{e(c.get("industry"))}</span>'
                     f'<div class="sub">{e(c["why"])}{" · " + link(c["careers_url"], "Careers") if c.get("careers_url") else ""}</div></li>' for c in listed)
    before = "".join(f'<li><label><input type="checkbox" data-k="b-{hashlib.sha1(str(x).encode()).hexdigest()[:8]}"><span>{e(x)}</span></label></li>' for x in plan.get("before", []))
    gaps = ul(e(x) for x in plan.get("gaps", []))
    notes = ul(e(x["text"]) + " " + src(x) for x in ev.get("notes", []))
    rid = "jf-" + hashlib.sha1((ev["name"] + ev.get("url", "")).encode()).hexdigest()[:8] + "-"
    when = "<br>".join(e(x) for x in (ev.get("dates"), ev.get("venue")) if x)
    nums = (f'<li class="hi">{n} open online, confirmed</li>' + (f'<li>{nf} roles or fields named by exhibitors</li>' if nf else "")
            + f"<li>{len(deep)} companies researched</li><li>{complete}</li>")
    bands = {c["score"]["band"] for c in deep}
    ready = ((f'<div><h2>Introduce yourself</h2><div class="say"><p id="p-me">{e(plan["opener"])}</p><button class="copy" data-c="p-me">Copy</button></div></div>' if plan.get("opener") else "")
             + (f'<div><h2>Before you go in</h2><ul class="todo">{before}</ul></div>' if before else "")
             + (f"<div><h2>Gaps to be ready for</h2>{gaps}</div>" if gaps else ""))
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(ev["name"])} plan</title><link rel="icon" href="{FAVICON}"><style>{CSS}</style></head><body data-run="{rid}" id="top">
<div class="top"><div class="row"><a class="logo" href="#top">{LOGO}{NAME}</a><div class="prog" aria-live="polite"><span></span><progress value="0" max="1" aria-label="Companies visited"></progress></div></div></div>
<main><section class="hero"><span class="slot"></span><h1>{e(ev["name"])}</h1><p class="when">{when}<br>Looking for: {e(run["profile"]["target_role"])}</p><ul class="nums">{nums}</ul></section>
<div class="notes">{notes}<p class="sub">{link(ev.get("url"), "Event page")} · researched {e(ev.get("researched_on"))}</p></div>
<section class="two"><div><h2>Your route</h2><ol class="route">{route}</ol></div><div class="ready">{ready}</div></section>
<section><h2>Companies to visit</h2><div class="bar"><button data-f="all" aria-pressed="true">All</button>{"".join(f'<button data-f="{k}" aria-pressed="false">{v}</button>' for k, v in BAND.items() if k in bands)}</div>
<div class="cards">{"".join(card(i, c, facts) for i, c in enumerate(deep, 1))}</div></section>
{f"<section><h2>Other exhibitors</h2><input type='search' placeholder='Find a company' aria-label='Find a company'><ul class='others'>{others}</ul></section>" if others else ""}
<section><h2>How to read this</h2><p class="sub">The route is ordered by priority, not by where booths stand. Score is out of 100: up to 60 for fit (the AI's judgment of your CV against the company) and up to 40 for hiring (calculated from checked postings).</p>
<p class="sub"><b>Confirmed open:</b> the posting itself was found live on the date shown. <b>Listed for this fair:</b> the organiser's page for that company lists it; some companies list fields rather than exact jobs, so ask. <b>Seen in browser:</b> the AI agent read it but the script could not check it. <b>Not verified:</b> ask before relying on it.</p></section>
</main><script>{JS}</script></body></html>'''


# ---------- chat summary ----------
# The same structure for every run and every agent. The agent pastes it as its answer.

def md(x):
    """Plain text for Markdown: one line, no table or link syntax from web text."""
    return re.sub(r"\s+", " ", str(x if x is not None else "")).replace("|", "/").replace("[", "(").replace("]", ")").strip()


def mlink(url, text):
    return f"[{md(text)}]({url})" if re.match(r"https?://", str(url or "")) and " " not in str(url) else md(text)


def summary(run, deep, listed, report_path, share_path=None):
    ev, plan, prof = run["event"], run.get("plan") or {}, run["profile"]
    out = [f"# {md(ev['name'])}: your Boothwise plan", ""]
    meta = [x for x in (ev.get("dates"), ev.get("venue")) if x]
    if meta:
        out.append(f"**When and where:** {md(' · '.join(meta))}  ")
    out.append(f"**Looking for:** {md(prof.get('target_role'))}  ")
    total = ev.get("listed_total") or len(run["companies"])
    complete = {"yes": "full list", "no": "list incomplete"}.get(ev.get("list_complete"), "list may still grow")
    out += [f"**Companies:** {total} listed ({complete}), {len(deep)} researched", ""]

    out += ["## Visit these first", ""]
    for i, c in enumerate(deep[:3], 1):
        s = c["score"]
        best = next((o for o in c.get("openings", []) if o["eligible"] != "no"), None)
        role = f" Best lead: {mlink(best['url'], best['title'])} ({STATUS[best['check']['status']]}, {ELIG[best['eligible']]})." if best else " No open role found: ask at the booth."
        out.append(f"{i}. **{md(c['name'])}**, {s['total']}/100, {BAND[s['band']]}. {md((c.get('fit') or {}).get('reason'))}{role}")
    out.append("")

    if len(deep) > 3:
        out += ["## The rest of your route", ""]
        out += [f"{i}. {md(c['name'])}: {c['score']['total']}/100, {BAND[c['score']['band']]}" for i, c in enumerate(deep[3:], 4)]
        out.append("")

    rows = [(c, o) for c in deep for o in c.get("openings", [])]
    out += ["## Openings checked", ""]
    if rows:
        out += ["| Company | Role | Status | For you |", "|---|---|---|---|"]
        order = {"confirmed": 0, "fair": 1, "seen": 2, "unverified": 3, "closed": 4}
        for c, o in sorted(rows, key=lambda r: (order[r[1]["check"]["status"]], r[1]["eligible"] == "no")):
            out.append(f"| {md(c['name'])} | {mlink(o['url'], o['title'])} | {STATUS[o['check']['status']]} | {ELIG[o['eligible']]} |")
    else:
        out.append("No openings were found for the researched companies.")
    out.append("")

    todo = list(plan.get("before") or [])
    if todo or ev.get("notes"):
        out += ["## Before the fair", ""]
        out += [f"- [ ] {md(x)}" for x in todo]
        out += [f"- {md(n['text'])} ({', '.join(mlink(u, 'source') for u in n.get('sources', []))})" for n in ev.get("notes", [])]
        out.append("")

    gaps = []
    unv = [(c, o) for c, o in rows if o["check"]["status"] in ("unverified", "seen") and o["eligible"] != "no"]
    gaps += [f"{md(c['name'])}: {md(o['title'])} is {STATUS[o['check']['status']].lower()} ({md(o['check'].get('how', ''))}). Ask before relying on it." for c, o in unv]
    none = [c for c in deep if not c.get("openings")]
    if none:
        gaps.append("No posting found for: " + ", ".join(md(c["name"]) for c in none) + ". Not found is not the same as not hiring.")
    if not any((c.get("interview") or {}).get("reported") for c in deep):
        gaps.append("No published interview reports were found; practice questions are written from the postings.")
    if ev.get("list_complete") != "yes":
        gaps.append("The exhibitor list may not be complete.")
    out += ["## What could not be confirmed", ""] + [f"- {g}" for g in gaps] + [""]

    if plan.get("opener"):
        out += ["## Introduce yourself", "", f"> {md(plan['opener'])}", ""]
    if plan.get("gaps"):
        out += ["## Gaps to be ready for", ""] + [f"- {md(g)}" for g in plan["gaps"]] + [""]

    out += ["---", f"Full plan, with company research, interview prep and a visited checklist: `{report_path}`. "
            "It is one file that works offline: copy it to your phone."]
    if share_path:
        out += ["", f"To share the plan, open `{share_path}` and copy its link. Anyone can open it in a browser, with nothing "
                "installed. It leaves out your CV quotes and gaps; anyone with the link can read the rest."]
    return "\n".join(out) + "\n"


# ---------- share link ----------
# The plan travels as compressed JSON after the "#" of a link to a static viewer page.
# Browsers never send the part after "#" to a server, so nothing is uploaded.

def _src(x):
    return [u for u in (x or {}).get("sources", []) if re.match(r"https?://", str(u))]


def share_data(run, deep, listed, full=False):
    """Plain data for the viewer. Without full, nothing taken from the CV is included."""
    ev, plan = run["event"], run.get("plan") or {}
    out = {"v": 1, "event": {"name": ev.get("name"), "dates": ev.get("dates"), "venue": ev.get("venue"), "url": ev.get("url"),
                             "researched_on": ev.get("researched_on"), "list_complete": ev.get("list_complete"),
                             "total": ev.get("listed_total") or len(run["companies"]),
                             "notes": [{"text": n["text"], "sources": _src(n)} for n in ev.get("notes", [])]},
           "role": run["profile"].get("target_role"), "full": bool(full),
           "before": list(plan.get("before") or []), "companies": [], "others": []}
    if full:
        out["opener"], out["gaps"] = plan.get("opener"), list(plan.get("gaps") or [])
    for c in deep:
        iv, pitch, wi = c.get("interview") or {}, c.get("pitch") or {}, c.get("walk_in") or {}
        x = {"name": c["name"], "industry": c.get("industry"), "booth": c.get("booth"), "careers": c.get("careers_url"),
             "score": c["score"], "reason": c["fit"]["reason"], "ask": list(pitch.get("ask") or []),
             "walk_in": {"answer": wi.get("answer", "not_stated"), "text": wi.get("text"), "sources": _src(wi)},
             "facts": {k: {"text": v["text"], "sources": _src(v)} for k, v in (c.get("facts") or {}).items()},
             "skills": list(iv.get("skills") or []),
             "reported": [{"text": r["text"], "sources": _src(r)} for r in iv.get("reported", [])],
             "openings": []}
        for o in c.get("openings", []):
            y = {"title": o["title"], "url": o["url"], "category": o["category"], "location": o.get("location"),
                 "eligible": o["eligible"], "eligible_reason": o["eligible_reason"],
                 "status": o["check"]["status"], "how": o["check"].get("how"), "checked": (o["check"].get("checked") or "")[:10]}
            if full:
                y["matched"], y["gaps"] = o.get("matched", []), o.get("gaps", [])
            x["openings"].append(y)
        if full:
            x["opener"], x["points"] = pitch.get("opener"), pitch.get("points", [])
            x["practice_hr"], x["practice_technical"] = iv.get("practice_hr", []), iv.get("practice_technical", [])
        out["companies"].append(x)
    out["others"] = [{"name": c["name"], "industry": c.get("industry"), "website": c.get("website"), "why": c.get("why"),
                      "careers": c.get("careers_url")} for c in listed]
    return out


def share_link(data, viewer):
    import base64
    import json
    import zlib
    z = zlib.compressobj(9, zlib.DEFLATED, -15)
    raw = z.compress(json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")) + z.flush()
    return viewer + "#p1." + base64.urlsafe_b64encode(raw).decode().rstrip("=")


def share_page(link, data):
    """A local page holding the link, so nobody has to copy 20,000 characters by hand."""
    what = ("the full plan, including lines from your CV and your skill gaps" if data["full"] else
            "the route, companies, checked openings and research, but no lines quoted from your CV and none of your skill gaps")
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Share: {e(data["event"]["name"])}</title><link rel="icon" href="{FAVICON}"><style>{CSS}
.box{{max-width:640px;margin:40px auto;padding:0 16px}}textarea{{width:100%;min-height:120px;font:12px/1.4 ui-monospace,monospace;field-sizing:fixed}}.row{{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}}a.btn{{display:inline-flex;align-items:center;min-height:44px;padding:8px 16px;border-radius:99px;background:var(--brand);color:#fff;font-weight:600;text-decoration:none}}</style></head>
<body><div class="box"><a class="logo" href="#">{LOGO}{NAME}</a><h1 style="font-size:2rem;margin-top:24px">Share your plan</h1>
<p>Anyone with this link can open the plan for <b>{e(data["event"]["name"])}</b> in a browser. They don't need Boothwise or an account.</p>
<p class="sub">It contains {what}. The plan is stored inside the link itself, after the #, so it is not uploaded anywhere. Anyone who has the link can read it, so send it only to people you choose.</p>
<div class="row"><a class="btn" href="{e(link)}" target="_blank" rel="noopener">Open the shared plan</a><button id="c">Copy link</button></div>
<textarea id="l" readonly aria-label="Share link">{e(link)}</textarea>
<p class="sub">{len(link):,} characters long. Email, WhatsApp and most chat apps keep links this long; if one cuts it, send the report file instead.</p></div>
<script>document.getElementById("c").onclick=async e=>{{const t=document.getElementById("l");try{{await navigator.clipboard.writeText(t.value)}}catch(_){{t.select();document.execCommand("copy")}}e.target.textContent="Copied"}}</script></body></html>'''
