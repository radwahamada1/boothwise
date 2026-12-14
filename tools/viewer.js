"use strict";
// Boothwise shared-plan viewer. The plan arrives as compressed JSON after "#p1." in the address.
// It is shown with textContent only: nothing from the link is ever treated as HTML or code.
const STALE_DAYS = 3;
const STATUS = {confirmed: "Confirmed open", fair: "Listed for this fair", seen: "Seen in browser", unverified: "Not verified", closed: "Closed"};
const CAT = {target: "Target role", related: "Related role", internship: "Internship"};
const ELIG = {yes: "You qualify", stretch: "A stretch", no: "Not for you yet", unclear: "Level not stated"};
const BAND = {first: "Visit first", worth: "Worth a visit", time: "If you have time"};
const FACTS = {what: "What it does", products: "Main products", tech: "Technology", ai_work: "AI work", culture: "Culture and environment",
  reputation: "Reputation", location: "Location", hiring_process: "Hiring process"};
const S = x => (x === null || x === undefined) ? "" : String(x);
const A = x => Array.isArray(x) ? x : [];

function h(tag, props, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (k === "class") el.className = v; else el.setAttribute(k, v);
  }
  for (const k of kids.flat()) if (k !== null && k !== undefined && k !== false && k !== "") el.append(k instanceof Node ? k : S(k));
  return el;
}
function link(url, text) {
  url = S(url);
  if (!/^https?:\/\/[^\s]+$/i.test(url)) return document.createTextNode(S(text || url));
  let label = text;
  if (!label) { try { label = new URL(url).hostname; } catch (_) { label = url; } }
  return h("a", {href: url, target: "_blank", rel: "noopener noreferrer nofollow"}, S(label));
}
const srcs = x => h("span", {class: "src"}, A(x && x.sources).map(u => [link(u), " "]));
const ul = items => items.length ? h("ul", null, items.map(i => h("li", null, i))) : null;
function more(title, ...body) {
  body = body.flat().filter(Boolean);
  return body.length ? h("details", null, h("summary", null, title), h("div", {class: "in"}, body)) : null;
}
function status(o) {
  const st = STATUS[o.status] ? o.status : "unverified";
  const d = Date.parse(S(o.checked));
  if (["confirmed", "fair", "seen"].includes(st) && (!d || Date.now() - d >= STALE_DAYS * 864e5))
    return {st: "unverified", how: "last confirmed " + (S(o.checked) || "on an unknown date") + ", check again"};
  return {st, how: S(o.how)};
}
function opening(o, full) {
  const s = status(o);
  const meta = [CAT[o.category], o.location, ELIG[o.eligible]].filter(Boolean).join(" · ");
  const cv = full ? more("How your CV matches",
      A(o.matched).length ? [h("h5", null, "You match"), ul(A(o.matched).map(m => [S(m.requirement), h("div", {class: "sub"}, "CV: “" + S(m.cv_quote) + "”")]))] : null,
      A(o.gaps).length ? [h("h5", null, "Prepare for"), ul(A(o.gaps).map(S))] : null) : null;
  return h("div", {class: "job"}, h("span", {class: "chip " + s.st}, STATUS[s.st]), h("div", {class: "jt"}, link(o.url, o.title)),
    h("div", {class: "sub"}, meta), h("p", null, S(o.eligible_reason)), cv,
    h("div", {class: "sub how"}, "Check: " + s.how + (o.checked ? ", checked " + S(o.checked) : "")));
}
function qa(items) { return ul(A(items).map(x => [S(x && x.q !== undefined ? x.q : x), x && x.hint ? h("div", {class: "sub"}, S(x.hint)) : null])); }
function card(i, c, full) {
  const sc = c.score || {}, band = BAND[sc.band] ? sc.band : "time";
  const open = A(c.openings).filter(o => o.eligible !== "no" && status(o).st !== "closed");
  const rest = A(c.openings).filter(o => !open.includes(o));
  const wi = c.walk_in || {};
  const walk = wi.answer === "yes" || wi.answer === "no" ? [wi.answer === "yes" ? "Yes. " : "No. ", S(wi.text), " ", srcs(wi)] : "not stated. Ask at the booth.";
  const head = [c.booth ? "Booth " + S(c.booth) : "", S(c.industry)].filter(Boolean).join(" · ");
  const facts = h("dl", null, Object.entries(FACTS).map(([k, label]) => {
    const f = (c.facts || {})[k];
    return [h("dt", null, label), f ? h("dd", null, S(f.text), " ", srcs(f)) : h("dd", {class: "none"}, "Nothing reliable found")];
  }));
  const prep = [h("h5", null, "Likely to be tested"), ul(A(c.skills).map(S)), h("h5", null, "Reported by candidates"),
    ul(A(c.reported).map(r => [S(r.text), " ", srcs(r)])) || h("p", {class: "none"}, "No candidate reports found.")];
  if (full) prep.push(h("h5", null, "HR practice"), qa(c.practice_hr), h("h5", null, "Technical practice"), qa(c.practice_technical));
  return h("article", {class: "card", id: "c-" + i, "data-band": band},
    h("header", null, h("span", {class: "num"}, i), h("div", {class: "ttl"}, h("h3", null, S(c.name)), h("div", {class: "sub"}, head, c.careers ? [head ? " · " : "", link(c.careers, "Careers page")] : null)),
      h("span", {class: "band " + band}, BAND[band])),
    h("p", null, S(c.reason)),
    h("div", {class: "meter"}, h("div", {class: "track"}, h("i", {class: "f", style: "width:" + (+sc.fit || 0) + "%"}), h("i", {class: "h", style: "width:" + (+sc.hiring || 0) + "%"})),
      h("div", {class: "key"}, h("b", null, S(sc.total)), " of 100 ", h("span", null, h("i", {class: "dot f"}), "Fit " + S(sc.fit) + "/60"), h("span", null, h("i", {class: "dot h"}), "Hiring " + S(sc.hiring) + "/40"))),
    full && c.opener ? h("section", {class: "say"}, h("h4", null, "Open with"), h("p", null, S(c.opener))) : null,
    h("h4", null, "Roles to ask about"), open.length ? open.map(o => opening(o, full)) : h("p", {class: "none"}, "No matching open role was found. Ask what is coming up."),
    h("p", {class: "sub"}, "CVs at the booth: ", walk),
    h("div", {class: "mores"}, more("Roles to mention, not apply for", rest.map(o => opening(o, full))),
      more("What to ask", full ? ul(A(c.points).map(p => [S(p.say), h("div", {class: "sub"}, "CV: “" + S(p.cv_quote) + "”")])) : null, A(c.ask).length ? [h("h5", null, "Ask the recruiter"), ul(A(c.ask).map(S))] : null),
      more("Interview preparation", prep), more("About the company", facts)));
}
function render(p) {
  const ev = p.event || {}, cos = A(p.companies), full = !!p.full;
  document.title = S(ev.name) + " plan (shared)";
  const nums = A(cos).flatMap(c => A(c.openings)).filter(o => o.eligible !== "no");
  const n = nums.filter(o => status(o).st === "confirmed").length;
  const complete = {yes: "All exhibitors considered", no: "Exhibitor list incomplete"}[ev.list_complete] || "Exhibitor list may be incomplete";
  const route = h("ol", {class: "route"}, cos.map((c, i) => h("li", {class: S(c.score && c.score.band)},
    h("span", {class: "num"}, i + 1), h("div", null, h("a", {class: "go", href: "#", "data-to": "c-" + (i + 1)}, S(c.name)),
      h("div", {class: "sub"}, [BAND[c.score && c.score.band], c.booth ? "Booth " + S(c.booth) : "", S(c.score && c.score.why)].filter(Boolean).join(" · "))),
    h("span", {class: "pts"}, S(c.score && c.score.total)))));
  const ready = h("div", {class: "ready"},
    full && p.opener ? h("div", null, h("h2", null, "Introduction"), h("div", {class: "say"}, h("p", null, S(p.opener)))) : null,
    A(p.before).length ? h("div", null, h("h2", null, "Before the fair"), ul(A(p.before).map(S))) : null,
    full && A(p.gaps).length ? h("div", null, h("h2", null, "Gaps to be ready for"), ul(A(p.gaps).map(S))) : null);
  const others = A(p.others);
  const main = h("main", null,
    h("p", {class: "shared"}, "A shared Boothwise plan, researched " + (S(ev.researched_on) || "on an unknown date") + ". It is a snapshot: job statuses older than " + STALE_DAYS + " days show as not verified. Anyone can make a link like this, so trust it as much as you trust the person who sent it."),
    h("section", {class: "hero"}, h("span", {class: "slot"}), h("h1", null, S(ev.name)),
      h("p", {class: "when"}, [S(ev.dates), S(ev.venue)].filter(Boolean).join(" · "), h("br"), "Looking for: " + S(p.role)),
      h("ul", {class: "nums"}, h("li", {class: "hi"}, n + " open online, confirmed"), h("li", null, cos.length + " companies researched"), h("li", null, S(ev.total) + " listed"), h("li", null, complete))),
    h("div", {class: "notes"}, ul(A(ev.notes).map(x => [S(x.text), " ", srcs(x)])), h("p", {class: "sub"}, link(ev.url, "Event page"))),
    h("section", {class: "two"}, h("div", null, h("h2", null, "The route"), route), ready),
    h("section", null, h("h2", null, "Companies to visit"), h("div", {class: "cards"}, cos.map((c, i) => card(i + 1, c, full)))),
    others.length ? h("section", null, h("h2", null, "Other exhibitors"), h("ul", {class: "others"}, others.map(c =>
      h("li", null, c.website ? link(c.website, c.name) : h("b", null, S(c.name)), " ", h("span", {class: "sub"}, S(c.industry)),
        h("div", {class: "sub"}, S(c.why), c.careers ? [" · ", link(c.careers, "Careers")] : null))))) : null,
    h("section", null, h("h2", null, "How to read this"), h("p", {class: "sub"}, "Score is out of 100: up to 60 for fit (an AI's judgment of the CV against the company) and up to 40 for hiring (calculated from checked postings). Confirmed open: the posting was found live on the date shown. Listed for this fair: the organiser's page lists it. Not verified: ask before relying on it.")));
  document.getElementById("app").replaceChildren(main);
}
function fail(msg) {
  document.getElementById("app").replaceChildren(h("main", null, h("section", {class: "hero"}, h("span", {class: "slot"}), h("h1", null, "Boothwise shared plan"), h("p", {class: "when"}, msg))));
}
async function start() {
  const m = /^#p1\.([A-Za-z0-9_-]+)$/.exec(location.hash);
  if (!m) return fail(location.hash ? "This link is damaged or incomplete. Ask the sender to copy it again, or to send the report file." : "This page shows a job fair plan shared from Boothwise. Open the full link you were sent.");
  if (!("DecompressionStream" in window)) return fail("This browser is too old to open shared plans. Try a current version of Chrome, Edge, Firefox or Safari.");
  try {
    const b = atob(m[1].replace(/-/g, "+").replace(/_/g, "/"));
    const bytes = Uint8Array.from(b, c => c.charCodeAt(0));
    const text = await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("deflate-raw"))).text();
    const p = JSON.parse(text);
    if (!p || p.v !== 1 || typeof p.event !== "object" || !Array.isArray(p.companies)) throw new Error("bad shape");
    render(p);
  } catch (_) {
    fail("This link is damaged or incomplete. Ask the sender to copy it again, or to send the report file.");
  }
}
// Jump to a card without touching the address: the plan itself lives in the "#" part.
document.addEventListener("click", e => {
  const a = e.target.closest && e.target.closest("a.go");
  if (!a) return;
  e.preventDefault();
  const t = document.getElementById(a.dataset.to);
  if (t) t.scrollIntoView({behavior: "smooth", block: "start"});
});
addEventListener("hashchange", () => { if (/^#p1\./.test(location.hash)) start(); });
start();
