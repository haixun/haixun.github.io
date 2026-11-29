#!/usr/bin/env python3
"""Build the "AI app startups to build in 2027" pages.

    python3 build.py

Reads data/ideas.json (the ideas, their five scores and the reason for each rank),
data/claims.json (the verification ledger) and the HTML fragments in content/, and writes
index.html plus one page per deep dive.  Standard library only.  Edit the data and the
fragments, never the generated pages.

Scores are 1-5 on five criteria, in this order:
  catalyst   a dated 2027 forcing function that is law or contract, not a forecast
  payer      a buyer who already pays for this labour
  moat       data, integrations or regulatory position that compound
  open       how uncrowded the specific wedge is
  unbundled  how unlikely a platform or system of record is to ship it as a feature
"""
import html, json, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
esc = html.escape
IDEAS = json.loads((HERE / "data/ideas.json").read_text(encoding="utf-8"))
for it in IDEAS:
    it["set"] = 1
# The second set: areas outside the original fourteen, researched in the second round.  "orig" is 0 for these.
if (HERE / "data/ideas2.json").exists():
    for it in json.loads((HERE / "data/ideas2.json").read_text(encoding="utf-8")):
        it["set"] = 2
        it["orig"] = 0
        IDEAS.append(it)
NIDEAS = len(IDEAS)
ROUND2 = (HERE / "content/round2.html").read_text(encoding="utf-8") if (HERE / "content/round2.html").exists() else ""
CLAIMS = json.loads((HERE / "data/claims.json").read_text(encoding="utf-8"))
CRIT = [("catalyst", "Dated catalyst", "A 2027 forcing function that is law or contract, not a forecast"),
        ("payer", "Existing payer", "A buyer who already pays for this labour, so an outcome can be priced against it"),
        ("moat", "Moat", "Data, integrations or regulatory position that compound"),
        ("open", "Open wedge", "How uncrowded the specific wedge is"),
        ("unbundled", "Bundling-proof", "How unlikely a platform, lab or system of record is to ship it as a feature")]
REVISED = "29 November 2026"
DEEP = [  # (idea number, file, card title, one-line verdict)
    (4, "prior-auth-and-denials.html", "Healthcare prior-authorization and denial agent", ""),
    (9, "medicaid-renewals.html", "Medicaid renewals and benefits verification", ""),
    (2, "small-firm-legal.html", "Legal operations for small and mid-sized firms", ""),
    (15, "research-credit-documentation.html", "Research tax-credit documentation", ""),
    (19, "run-the-service-firm.html", "Running a small service firm with agents", ""),
    (32, "drug-safety-and-regulatory-writing.html", "Drug-safety and regulatory writing for pharma", ""),
    (10, "construction-and-trades.html", "Construction and trades agents", ""),
    (16, "commercial-property-tax-appeals.html", "Commercial property-tax appeals", ""),
    (24, "hardware-design.html", "Hardware design agents", ""),
    (30, "freight-and-customs.html", "Freight and customs operations", ""),
    (31, "financial-crime-casework.html", "Financial-crime casework for banks", ""),
    (3, "regulatory-change.html", "Regulatory-change compliance agent", ""),
    (21, "what-every-agent-pays-for.html", "The service every agent pays for", ""),
]
for i, (n, f, t, v) in enumerate(DEEP):
    meta = HERE / "content" / f.replace(".html", ".json")
    if meta.exists():
        DEEP[i] = (n, f, t, json.loads(meta.read_text(encoding="utf-8"))["verdict"])
DEEP_BY = {n: (f, t, v) for n, f, t, v in DEEP if (HERE / "content" / f).exists()}

ranked = sorted(IDEAS, key=lambda it: (-sum(it["scores"]), it["n"]))
for r, it in enumerate(ranked, 1):
    it["rank"] = r


def frag(name):
    return (HERE / "content" / name).read_text(encoding="utf-8")


NAV = [("index.html", "Overview"), ("ideas.html", "Startup ideas"), ("investors.html", "What investors fund"),
       ("what-every-agent-pays-for.html", "What agents pay for"), ("ideas.html#deep", "Deep dives")]


def sitenav(here):
    links = "".join(f'<a href="{h}"{" aria-current=page" if h == here else ""}>{esc(l)}</a>' for h, l in NAV)
    return f'<nav class="sitenav" aria-label="2027 research"><a class="brand" href="index.html">2027</a>{links}</nav>'


def shell(title, body, desc, script="", here=""):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
<meta name="color-scheme" content="light dark" />
<meta name="description" content="{esc(desc)}" />
<link rel="icon" href="data:," />
<title>{esc(title)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Serif:wght@500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet" />
<link rel="stylesheet" href="style.css" />
<link rel="stylesheet" href="extra.css" />
<link rel="stylesheet" href="hub.css" />
</head>
<body>
<div class="wrap">
{sitenav(here)}
{body}
<footer>Revised {REVISED}. Market figures are as published by their sources and are labelled where they are modelled, company-reported or could not be traced; private-company revenue and valuations are unaudited. Nothing here is investment advice. <a href="../">haixun.github.io</a></footer>
</div>
{script}
</body>
</html>
'''


def dots(v):
    return f'<span class="dots" aria-label="{v} of 5">' + "".join(f'<i class="{"on" if i < v else ""}"></i>' for i in range(5)) + "</span>"


def build_index():
    rows = "".join(
        f'<tr data-n="{it["n"]}" data-set="{it["set"]}"><td class="rank">{it["rank"]}</td><td><a href="#idea-{it["n"]}"><strong>{esc(it["title"])}</strong></a>'
        f'{" <a class=dd href=" + DEEP_BY[it["n"]][0] + ">deep dive</a>" if it["n"] in DEEP_BY else ""}'
        f'<div class="was">{("was #" + str(it["orig"])) if it["orig"] else "new in the second round"}</div></td>'
        + "".join(f'<td class="sc">{dots(v)}</td>' for v in it["scores"]) + f'<td class="tot">{sum(it["scores"])}</td></tr>' for it in ranked)
    sliders = "".join(
        f'<label class="wt" title="{esc(d)}"><span>{esc(l)}</span><input type="range" min="0" max="3" step="1" value="1" data-w="{i}" aria-label="Weight for {esc(l)}"><output>×1</output></label>'
        for i, (k, l, d) in enumerate(CRIT))
    crit_list = "".join(f"<li><strong>{esc(l)}.</strong> {esc(d)}.</li>" for k, l, d in CRIT)
    dd_cards = "".join(
        f'<a class="ddcard" href="{f}"><span class="ddk">Deep dive · idea ranked {next(i["rank"] for i in IDEAS if i["n"] == n)}</span><h3>{esc(t)}</h3><p>{v}</p><span class="ddgo">Read the deep dive →</span></a>'
        for n, (f, t, v) in DEEP_BY.items())
    counts = {}
    for c in CLAIMS:
        counts[c["s"]] = counts.get(c["s"], 0) + 1
    label = {"confirmed": "Confirmed", "corrected": "Corrected", "reported": "Reported only", "untraced": "Could not trace"}
    ledger, group = "", None
    for c in CLAIMS:
        if c["g"] != group:
            group = c["g"]
            ledger += f'<tr class="grp"><td colspan="3">{esc(group)}</td></tr>'
        src = f'<a href="{esc(c["u"])}" rel="noopener">{esc(re.sub(r"^https?://(www[.])?", "", c["u"]).split("/")[0])}</a> <span class="kind">{esc(c["k"])}</span>' if c["u"] else f'<span class="kind">{esc(c["k"])}</span>'
        ledger += (f'<tr data-s="{c["s"]}"><td>{esc(c["c"])}</td><td><span class="st {c["s"]}">{label[c["s"]]}</span></td>'
                   f'<td>{esc(c["n"])}<div class="src">{src}</div></td></tr>')
    lf = "".join(f'<button type="button" data-lf="{k}" aria-pressed="false">{v} ({counts.get(k, 0)})</button>' for k, v in label.items())
    top = ranked[0], ranked[1]
    body = f'''
  <header class="hero">
    <div class="dateline"><span>Revised · {REVISED}</span><span>Domain · AI applications</span><span>{NIDEAS} ideas, scored on five criteria</span></div>
    <h1>Forty-one AI agent startup ideas for 2027, scored. Thirteen were examined closely. One survived.</h1>
    <p class="lede">Fourteen original ideas and twenty-seven more from a wider search, scored on five criteria, with a deep dive on each of the ten highest scorers and on three others. <strong>Every deep dive lowered its idea's score.</strong> The table below now mixes ideas that have been tested with ideas that have not, and the untested ones look better for that reason alone.</p>

    <div class="thesis">
      <h2>The answer first</h2>
      <p><strong>The one idea that survived a close look is denial appeals for specialty medical practices, priced on what is recovered.</strong> Medicare Advantage plans overturn 80.7% of the prior-authorization denials that are appealed, and only 11.5% are appealed. Practices already pay a share of collections for billing work, and the federal rule that takes effect on 1 January 2027 automates authorization requests but not appeals.</p>
      <p><strong>Second is running a small service firm with agents,</strong> on much weaker evidence: one self-reported precedent in freight brokerage, and a financing route that narrowed in October 2026. After that, customs work done with or as a licensed broker is the most promising of the rest.</p>
      <p><strong>The other nine failed on the same three grounds.</strong> The opening was already filled (research-credit documentation, regulatory-change mapping, drug-safety writing, financial-crime casework, legal AI for small firms). The system of record took it (construction safety and phone agents, Medicaid verification). Or the law requires a licensed person, so the product is a firm and not an agent (commercial property-tax appeals, customs, legal).</p>
      <p><strong>And the service every agent will pay for is not trust, yet.</strong> Measured today it is model inference, a computer to run in, and information. Nothing requires an agent to be insured or bonded, identity and records are given away by the parties already in the transaction, and a rented human signature is the pattern regulators punish. <a href="what-every-agent-pays-for.html">The research behind that</a>.</p>
      <p><strong>What this says about the method.</strong> A scorecard built from one research pass rewards ideas nobody has checked. In thirteen deep dives the average idea lost three to four points out of twenty-five, and "no funded competitor found" repeatedly turned out to mean "did not look hard enough". Treat the ranking below the deep dives as a list of things to check, not a list of things to build.</p>
      <div class="confidence">
        <span class="conf"><b>{counts.get("confirmed", 0)} of {len(CLAIMS)}</b> load-bearing claims confirmed at source</span>
        <span class="conf"><b>{counts.get("corrected", 0)}</b> corrected in this revision</span>
        <span class="conf"><b>{counts.get("reported", 0) + counts.get("untraced", 0)}</b> rest on secondary reports or could not be traced</span>
        <span class="conf"><a href="#ledger">See the ledger</a></span>
      </div>
    </div>

    <div class="stats">
      <div class="stat"><div class="n">80.7%</div><div class="l">Of appealed Medicare Advantage prior-authorization denials overturned in 2024. Only 11.5% were appealed</div><div class="s">KFF, on CMS data</div></div>
      <div class="stat"><div class="n">2 Dec 2027</div><div class="l">EU AI Act high-risk obligations apply to standalone systems. Now adopted law</div><div class="s">Regulation (EU) 2026/1744</div></div>
      <div class="stat"><div class="n">$176.8B</div><div class="l">Enterprise AI spend, annualised run rate, Sep 2026. A modelled estimate, not measured spend</div><div class="s">Menlo Ventures, Nov 2026</div></div>
      <div class="stat"><div class="n">4</div><div class="l">Independent AI evaluation vendors absorbed by larger platforms since May 2025</div><div class="s">CoreWeave · Cisco · Dynatrace · CrowdStrike</div></div>
    </div>
  </header>

  <nav class="toc" aria-label="Sections">
    <a href="#ranked">Ranking</a><a href="#deep">Deep dives</a><a href="#round2">Second round</a><a href="#evidence">Market evidence</a><a href="#failures">Failures</a>
    <a href="#niches">Underserved niches</a><a href="#signals">Signals</a><a href="#ledger">Verification ledger</a><a href="#open">Open questions</a>
  </nav>

  <section id="ranked">
    <div class="sec-head"><h2>The ranking, and how it is scored</h2><span>Five criteria, 1 to 5 each, equal weights by default</span></div>
    <ul class="crit">{crit_list}</ul>
    <p class="small">The scores are judgements, made after the verification below, and each idea's card says why it sits where it does. Three ideas were then examined in depth and their scores revised; the rest keep scores made on thinner evidence, and the second-round areas were each researched once. Change the weights to see how much of the order depends on them.</p>
    <div class="weights" role="group" aria-label="Criterion weights">{sliders}<button type="button" id="wreset">Reset weights</button></div>
    <div class="filters" role="group" aria-label="Which ideas to show"><button type="button" data-set="0" aria-pressed="true">All {NIDEAS}</button><button type="button" data-set="1" aria-pressed="false">The original fourteen</button><button type="button" data-set="2" aria-pressed="false">Second round</button></div>
    <div class="tablewrap" style="margin-bottom:22px">
      <table id="rank">
        <thead><tr><th>#</th><th>Idea</th>{"".join(f"<th title='{esc(d)}'>{esc(l)}</th>" for k, l, d in CRIT)}<th>Score</th></tr></thead>
        <tbody>{rows}</tbody>
      </table>
    </div>
    <div class="card combine"><h3>How the ideas fit together</h3>
      <p>Three of the original fourteen are one piece of machinery seen from three sides: the control plane (was #1), owned small models (was #11) and cost routing (was #12). Sold alone, each is a feature that platforms now ship or acquire. Inside a vertical product they are what lets it guarantee an outcome: an appeal that cites the right chart note, a renewal packet that passes the state's checks. The useful reading of this list is therefore <strong>one engine and a choice of vertical</strong>, and the ranking is a ranking of verticals.</p></div>
    <div id="ideas"></div>
  </section>

  <section id="deep">
    <div class="sec-head"><h2>{len(DEEP_BY)} deep dives</h2><span>The ten highest scorers as of the second round, plus three others. All thirteen lost points</span></div>
    <div class="ddgrid">{dd_cards}</div>
  </section>

  {ROUND2}

  {frag("evidence.html")}
  {frag("failures.html")}
  {frag("niches.html")}

  <section id="signals">
    <div class="sec-head"><h2>Signals</h2><span>What is being asked for, and one thing that is not true</span></div>
    <div class="post">
      <div class="who"><span class="name">Y Combinator — Requests for Startups, Winter 2027</span></div>
      <p>Eleven categories, titles as published: <strong>Startups in a World of Abundant Space Access; The $15-an-Hour Expert; Robots Made in America; LLMs That Write Well; Plaid for Government Benefits; Wall Street for the Physical Buildout; Vertical Foundation Models; AI for City Hall; Data Center Supply Chain; AI for the Air-Gapped Economy; Own Your Intelligence.</strong></p>
      <p>The fuller picture of investor appetite, and how it lines up with this ranking, is on the <a href="investors.html">investors page</a>. Four requests map directly onto this list: <a class="maplink" href="#idea-9">Plaid for Government Benefits, AI for City Hall</a> <a class="maplink" href="#idea-14">The $15-an-Hour Expert</a> <a class="maplink" href="#idea-11">Own Your Intelligence, Air-Gapped Economy</a> <a class="maplink" href="#idea-5">Vertical Foundation Models</a>. A request is evidence of investor appetite, not of a market.</p>
    </div>
    <div class="debunked">
      <h3>Not true</h3>
      <p>Posts claiming Delaware passed a law letting AI agents run companies on their own are unsupported. They refer to a June 2026 draft proposal; no such legislation was introduced.</p>
    </div>
    <p class="small" style="margin-top:14px">The first version of this page carried a one-day scan of individual posts on LinkedIn and X. It has been removed: a single day of posts is weak evidence, and several of the claims in it could not be verified.</p>
  </section>

  <section id="ledger">
    <div class="sec-head"><h2>Verification ledger</h2><span>{len(CLAIMS)} claims the ranking leans on, checked on 28 and 29 November 2026</span></div>
    <p class="small">Each claim was checked against its original publisher where one could be found: the regulation, the company's own announcement or filing, or the analyst's own release. "Corrected" means the first version of this page stated it wrongly or too strongly. "Reported only" means no primary source was found.</p>
    <div class="filters" role="group" aria-label="Filter the ledger"><button type="button" data-lf="all" aria-pressed="true">All ({len(CLAIMS)})</button>{lf}</div>
    <div class="tablewrap"><table class="ledger"><thead><tr><th>Claim</th><th>Status</th><th>What the source says</th></tr></thead><tbody>{ledger}</tbody></table></div>
  </section>

  <section id="open">
    <div class="sec-head"><h2>Open questions</h2></div>
    <div class="card"><ul>
      <li><strong>The scores are one person's judgement</strong> applied after reading the evidence. The weights are adjustable above so the judgement can be tested, but no weighting makes a scoring exercise a substitute for talking to buyers.</li>
      <li><strong>Private revenue and valuations</strong> (Harvey, Legora, Sierra, OpenEvidence and others) are company statements or press reports, not audited figures.</li>
      <li><strong>Menlo Ventures' spend figures</strong> are its own model built on surveys of a few hundred executives, and Menlo is an investor in several companies it covers. Its 2025 baseline was restated between reports.</li>
      <li><strong>Sector funding totals</strong> for vertical AI ($158.3B and its breakdown) come from one secondary source and were not traced.</li>
      <li><strong>The failures table</strong> was only partly re-checked; rows marked † were not.</li>
      <li><strong>What is still moving:</strong> EU logging standards and final high-risk guidelines are unpublished; enforcement of the Medicaid work requirement may slip to mid-2027 state by state; the proposed rule extending prior-authorization APIs to drugs is not final.</li>
    </ul></div>
  </section>
'''
    js_ideas = json.dumps([{k: it[k] for k in ("n", "title", "sub", "what", "tags", "fields", "scores", "why", "orig", "set")} for it in IDEAS], ensure_ascii=False)
    script = '''<script>
var IDEAS = ''' + js_ideas + ''';
var DEEP = ''' + json.dumps({str(n): f for n, (f, t, v) in DEEP_BY.items()}) + ''';
var W = [1,1,1,1,1];
function total(it){var t=0;for(var i=0;i<5;i++)t+=it.scores[i]*W[i];return t;}
var SET=0;
function order(){return IDEAS.slice().sort(function(a,b){return total(b)-total(a)||a.n-b.n;});}
var host=document.getElementById("ideas"), cards={};
IDEAS.forEach(function(it){
  var el=document.createElement("article"); el.className="idea"; el.id="idea-"+it.n; el.setAttribute("data-set",it.set);
  var tags=it.tags.map(function(t,i){return '<span class="tag'+(i===0?' timing':'')+'">'+t+'</span>';}).join("");
  var fields=it.fields.map(function(f){return '<div class="field'+(f[2]?' risk':'')+'"><h4>'+f[0]+'</h4><p>'+f[1]+'</p></div>';}).join("");
  var dd=DEEP[it.n]?'<p class="ddline"><a href="'+DEEP[it.n]+'">Read the deep dive →</a></p>':'';
  el.innerHTML='<div class="idea-top"><div class="idea-num"></div><div class="idea-head"><h3>'+it.title+'</h3><div class="fit">'+it.sub+' · '+(it.orig?'was #'+it.orig+' in the first version':'new in the second round')+'</div></div></div>'
    +'<div class="idea-body"><p class="why"><strong>Why it ranks here.</strong> '+it.why+'</p><p class="what">'+it.what+'</p><div class="tags">'+tags+'</div>'+dd+'</div>'
    +'<details class="more"><summary>Who pays, why 2027, market, competition, moat &amp; risks</summary><div class="fields">'+fields+'</div></details>';
  cards[it.n]=el;
});
function render(){
  var o=order(), tb=document.querySelector("#rank tbody"), rows={};
  Array.prototype.forEach.call(tb.rows,function(r){rows[r.getAttribute("data-n")]=r;});
  o.forEach(function(it,i){
    var r=rows[it.n], show=(!SET||it.set===SET); r.cells[0].textContent=i+1; r.cells[r.cells.length-1].textContent=total(it); tb.appendChild(r);
    r.style.display=show?"":"none";
    cards[it.n].querySelector(".idea-num").textContent=i+1; cards[it.n].style.display=show?"":"none"; host.appendChild(cards[it.n]);
  });
}
var sl=document.querySelectorAll(".wt input");
Array.prototype.forEach.call(sl,function(s){s.addEventListener("input",function(){W[+s.getAttribute("data-w")]=+s.value;s.nextElementSibling.textContent="×"+s.value;render();});});
document.getElementById("wreset").addEventListener("click",function(){Array.prototype.forEach.call(sl,function(s){s.value=1;s.nextElementSibling.textContent="×1";});W=[1,1,1,1,1];render();});
render();
var sb=document.querySelectorAll("button[data-set]");
Array.prototype.forEach.call(sb,function(b){b.addEventListener("click",function(){
  Array.prototype.forEach.call(sb,function(x){x.setAttribute("aria-pressed","false");}); b.setAttribute("aria-pressed","true");
  SET=+b.getAttribute("data-set"); render();
});});
var lb=document.querySelectorAll("[data-lf]");
Array.prototype.forEach.call(lb,function(b){b.addEventListener("click",function(){
  Array.prototype.forEach.call(lb,function(x){x.setAttribute("aria-pressed","false");}); b.setAttribute("aria-pressed","true");
  var f=b.getAttribute("data-lf");
  Array.prototype.forEach.call(document.querySelectorAll(".ledger tbody tr"),function(r){
    if(r.className==="grp"){r.style.display=f==="all"?"":"none";return;}
    r.style.display=(f==="all"||r.getAttribute("data-s")===f)?"":"none";});
});});
</script>'''
    return shell("AI app startups to build in 2027", body, "Forty-one AI agent startup ideas for 2027, scored on five criteria after checking the evidence behind them, with thirteen deep dives.", script, "ideas.html")


def build_deep(n, f, t):
    it = next(i for i in IDEAS if i["n"] == n)
    body = f'''
  <header class="hero">
    <div class="dateline"><span><a href="ideas.html">← The ideas ranking</a></span><span>Deep dive · ranked {it["rank"]} of {NIDEAS}</span><span>{REVISED}</span></div>
    {frag(f)}
'''
    return shell(t + " · 2027 deep dive", body, "A founder-diligence deep dive: " + t + ".", "", f if f == "what-every-agent-pays-for.html" else "")


def build_investors():
    return shell("What investors want to fund in 2027", frag("investors.html"),
                 "What venture investors say they want to fund in 2027, the money behind it, the bar for raising, the exit market and the case for a correction.", "", "investors.html")


def build_hub():
    dd = "".join(
        f'<li><a href="{f}"><strong>{esc(t)}</strong></a><span>{next(i["rank"] for i in IDEAS if i["n"] == n)} of {NIDEAS} · {sum(next(i["scores"] for i in IDEAS if i["n"] == n))} points</span></li>'
        for n, (f, t, v) in sorted(DEEP_BY.items(), key=lambda kv: next(i["rank"] for i in IDEAS if i["n"] == kv[0])))
    top = "".join(f'<li><a href="ideas.html#idea-{it["n"]}">{esc(it["title"])}</a><span>{sum(it["scores"])}</span></li>' for it in ranked[:6])
    body = frag("hub.html").replace("{{DEEP}}", dd).replace("{{TOP}}", top).replace("{{NIDEAS}}", str(NIDEAS)).replace("{{NDEEP}}", str(len(DEEP_BY))).replace("{{REVISED}}", REVISED)
    return shell("2027: what to build, what gets funded, what agents pay for", body,
                 "Research for 2027: forty-one AI agent startup ideas scored and tested, what investors want to fund, and what every agent will pay for.", "", "index.html")


def main():
    out = {"index.html": build_hub(), "ideas.html": build_index(), "investors.html": build_investors()}
    for n, (f, t, v) in DEEP_BY.items():
        out[f] = build_deep(n, f, t)
    for name, text in out.items():
        (HERE / name).write_text(text, encoding="utf-8")
    print("built", sorted(out), "| order:", [(it["rank"], it["n"], sum(it["scores"])) for it in ranked])


if __name__ == "__main__":
    main()
