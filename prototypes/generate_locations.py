#!/usr/bin/env python3
"""Programmatic location-page generator for Vardhini Vastu (prototype).

Reads loc-data.json + builds one self-contained vv2 HTML page per locality
into generated/, then runs a uniqueness guard (pairwise text similarity).

Optional per-area depth fields (gold-standard pages use them):
  intro_extra : str   - extra property-types paragraph
  zones       : [{name,text}]  - zone-by-zone Vastu section
  tips        : [str] - "Vastu tips for <area>" numbered list
  case2       : {tag,title,problem,analysis,remedy,big,lbl} - 2nd case study
"""
import json, os, re, html, itertools
from difflib import SequenceMatcher

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "generated")
os.makedirs(OUT, exist_ok=True)
PHONE = "+91 97391 05574"
WA = "https://wa.me/919739105574"

def case_card(c):
    return (f'<div class="case"><div class="case-top"><span class="tag">{html.escape(c["tag"])}</span>'
            f'<h3>{html.escape(c["title"])}</h3></div><div class="case-grid">'
            f'<div class="case-cell"><div class="k">Problem</div><div class="v">{html.escape(c["problem"])}</div></div>'
            f'<div class="case-cell"><div class="k">Analysis</div><div class="v">{html.escape(c["analysis"])}</div></div>'
            f'<div class="case-cell"><div class="k">Remedy</div><div class="v">{html.escape(c["remedy"])}</div></div></div>'
            f'<div class="case-res"><span class="big">{html.escape(c["big"])}</span>'
            f'<span class="lbl">{html.escape(c["lbl"])}</span></div></div>')

def page_html(d):
    area = d["area"]; parent = d["parent"]
    chips = "".join(f'<span class="chip">{html.escape(c)}</span>' for c in d["sub_areas"] + d["landmarks"])
    nearby = "".join(f'<li><b>→</b> <a href="/{s}/">{html.escape(n)}</a></li>' for s, n in d["nearby"])
    faqs = "".join(
        f'<details class="fq"{" open" if i == 0 else ""} itemscope itemprop="mainEntity" itemtype="https://schema.org/Question">'
        f'<summary itemprop="name">{html.escape(f["q"])} <span class="pl">+</span></summary>'
        f'<div class="a" itemscope itemprop="acceptedAnswer" itemtype="https://schema.org/Answer">'
        f'<span itemprop="text">{html.escape(f["a"])}</span></div></details>'
        for i, f in enumerate(d["faqs"]))
    t = d["testimonial"]

    intro_extra = f'<p>{html.escape(d["intro_extra"])}</p>' if d.get("intro_extra") else ""
    p3 = f'<h3>How a {area} consultation works</h3><p>{html.escape(d["p3"])}</p>' if d.get("p3") else ""

    reviews_html = ('<div class="reviews"><span class="rs">★★★★★</span>'
                    '<span class="rt"><b>Rated 5.0</b> from 248 verified Google reviews · '
                    '3,200+ consultations</span></div>')
    author_html = (f'<section class="sf"><div class="w"><span class="eye">Your consultant</span>'
                   f'<div class="author"><div class="ph">RH</div><div>'
                   f'<h4>Raghavendra Hebbur</h4>'
                   f'<div class="role">Lead Vastu Consultant · Creator of VIDS™</div>'
                   f'<p>Raghavendra personally conducts every {area} consultation — scientific, '
                   f'instrument-led Vastu using a Lecher Antenna. 10+ years, 3,200+ consultations '
                   f'and 620+ properties analysed across India.</p>'
                   f'<div class="cred"><span>Certified Geo Master</span><span>Lecher Antenna</span>'
                   f'<span>VIDS™ Methodology</span><span>10+ Years</span></div>'
                   f'</div></div></div></section>')
    anchor_html = (f'<div class="anchor">Redoing a wrongly-placed kitchen or main door after '
                   f'construction can cost <b>₹2–5 lakh</b>. A ₹15,000 {area} consultation helps you '
                   f'get it right the first time — before you build or move in.</div>'
                   f'<div class="nudge"><span class="ic">⏳</span><div>Raghavendra personally visits '
                   f'every site, so on-site slots in <b>{area}</b> are limited and often fill within '
                   f'48 hours. <b>Message on WhatsApp to lock your slot.</b></div></div>')
    magnet_html = (f'<section class="sw"><div class="w"><div class="magnet"><div>'
                   f'<h4>Free: ask one Vastu question on WhatsApp</h4>'
                   f'<p>No charge, no obligation — get a quick expert answer about your {area} '
                   f'home or office.</p></div>'
                   f'<a href="{WA}" class="bwa">\U0001F4AC Ask Free on WhatsApp</a></div></div></section>')

    zones_sec = ""
    if d.get("zones"):
        zc = "".join(f'<div class="zc"><h4><span>›</span> {html.escape(z["name"])}</h4>'
                     f'<p>{html.escape(z["text"])}</p></div>' for z in d["zones"])
        zones_sec = (f'<section class="sf"><div class="w"><span class="eye">Room by room</span>'
                     f'<h2 class="h2">Zone-by-zone Vastu for <em>{area}</em> homes</h2>'
                     f'<p class="lead">How we diagnose and correct each part of a typical {area} property — '
                     f'every remedy below is zero-demolition.</p><div class="zg">{zc}</div></div></section>')

    tips_sec = ""
    if d.get("tips"):
        ti = "".join(f'<li>{html.escape(x)}</li>' for x in d["tips"])
        tips_sec = (f'<section><div class="w"><span class="eye">Quick wins</span>'
                    f'<h2 class="h2">Vastu tips for <em>{area}</em> homes</h2>'
                    f'<ol class="tips">{ti}</ol></div></section>')

    cases = case_card(d["case"]) + (case_card(d["case2"]) if d.get("case2") else "")
    cases_wrap = f'<div class="cases2">{cases}</div>' if d.get("case2") else cases

    title = f"Vastu Consultant in {area}, {parent} | Vardhini Vastu"
    meta = (f"Scientific Vastu consultant in {area}, {parent}. Zero-demolition VIDS™ "
            f"consultation by Raghavendra Hebbur. Apartments from ₹15,000. Written report in 48h.")
    answer = html.escape(d["answer"]).replace("Yes —", "<b>Yes —", 1).replace(". Raghavendra", "</b>. Raghavendra", 1)
    return f"""<!DOCTYPE html>
<html lang="en"><head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(meta)}">
<link rel="canonical" href="https://vardhinivastu.in/{d['slug']}/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../loc.css">
</head><body>
<nav class="crumb" aria-label="Breadcrumb"><div class="w"><a href="/">Home</a><span>›</span><a href="/locations/">Locations</a><span>›</span><a href="/vastu-consultant-bangalore/">{parent}</a><span>›</span><b>{area}</b></div></nav>
<section class="hero"><div class="w hero-in">
  <div class="badge"><i></i> VIDS™ Scientific Methodology · Lecher Antenna Verified</div>
  <h1>Vastu Consultant in <em>{area}</em>, {parent}</h1>
  <p>Scientific, zero-demolition Vastu for {area} homes, apartments &amp; offices — instrument-verified by Raghavendra Hebbur. Written report in 48 hours.</p>
  <div class="acts"><a href="{WA}" class="bp">\U0001F4F1 Book Consultation</a><a href="tel:+919739105574" class="bg">\U0001F4DE {PHONE}</a></div>
  <div class="stats">
    <div><div class="stat-n">3,200+</div><div class="stat-l">Consultations</div></div>
    <div><div class="stat-n">10+</div><div class="stat-l">Years Experience</div></div>
    <div><div class="stat-n">620+</div><div class="stat-l">Properties</div></div>
    <div><div class="stat-n">⭐ 5.0</div><div class="stat-l">248 Reviews</div></div>
  </div>
  {reviews_html}
</div></section>
<div class="trust"><div class="w tr">
  <span class="ti"><b>✓</b> Zero Demolition</span><span class="ti"><b>✓</b> 16-Zone VIDS™ Analysis</span>
  <span class="ti"><b>✓</b> Lecher Antenna Scan</span><span class="ti"><b>✓</b> Written Report in 48h</span><span class="ti"><b>✓</b> 10+ Years</span>
</div></div>
<section><div class="w">
  <span class="eye">Vastu in {area}</span>
  <h2 class="h2">Trusted Vastu consultant serving <em>{area}</em></h2>
  <div class="answer"><p>{answer}</p></div>
</div></section>
{author_html}
<section class="sf"><div class="w">
  <span class="eye">What we cover in {area}</span><h2 class="h2">Services &amp; transparent fees</h2>
  <div class="pg">
    <div class="pc feat"><h4>\U0001F3EC Apartment / Flat</h4><div class="note">2–4 BHK builder flats &amp; row houses</div><div class="price">₹15,000</div></div>
    <div class="pc"><h4>\U0001F3E1 Villa / Independent House</h4><div class="note">Full-property 16-zone analysis</div><div class="price">₹25,000</div></div>
    <div class="pc"><h4>\U0001F310 Online Consultation</h4><div class="note">Floor-plan based + written report</div><div class="price">₹5,000</div></div>
  </div>
  {anchor_html}
</div></section>
<section><div class="w two">
  <div class="prose">
    <span class="eye">Why local matters</span>
    <h2 class="h2">Vastu challenges specific to <em>{area}</em></h2>
    <p>{html.escape(d['p1'])}</p>
    {intro_extra}
    <h3>Common cases we see here</h3>
    <p>{html.escape(d['p2'])}</p>
    {p3}
    <h3>Areas &amp; landmarks we cover</h3>
    <div class="chips">{chips}</div>
  </div>
  <aside class="aside"><h4>Nearby areas we serve</h4><ul>{nearby}</ul></aside>
</div></section>
{zones_sec}
{tips_sec}
<section class="sw"><div class="w">
  <span class="eye">Proof from {area}</span><h2 class="h2">Recent results nearby</h2>
  {cases_wrap}
</div></section>
<section class="sf"><div class="w">
  <span class="eye">What {area} clients say</span><h2 class="h2">Reviewed 5.0 ★ on Google</h2>
  <div class="test"><div class="stars">★★★★★</div>
    <p>"{html.escape(t['quote'])}"</p>
    <div class="who"><span class="av">{html.escape(t['initials'])}</span><div><b>{html.escape(t['name'])}</b><span>{html.escape(t['loc'])}</span></div></div>
  </div>
</div></section>
<section><div class="w">
  <span class="eye">FAQ</span><h2 class="h2">Common questions — Vastu in <em>{area}</em></h2>
  <div class="faq">{faqs}</div>
</div></section>
<section class="sf"><div class="w">
  <span class="eye">Explore more</span><h2 class="h2" style="margin-bottom:24px">Related pages</h2>
  <div class="links">
    <a class="link" href="/services/">All Services</a><a class="link" href="/vastu-consultation-fees/">Consultation Fees</a>
    <a class="link" href="/vastu-consultant-bangalore/">Vastu Consultant Bangalore</a><a class="link" href="/commercial-vastu/">Commercial Vastu</a>
    <a class="link" href="/online-vastu-consultation/">Online Consultation</a><a class="link" href="/lecher-antenna-geopathic-stress/">Lecher Antenna</a>
  </div>
</div></section>
{magnet_html}
<section class="cta"><div class="w">
  <h2>Book your <em>{area}</em> Vastu consultation</h2>
  <p>Scientific, zero-demolition guidance from Raghavendra Hebbur — written report in 48 hours.</p>
  <div class="cc"><a href="{WA}" class="bwa">\U0001F4F1 WhatsApp {PHONE}</a><a href="tel:+919739105574" class="bg">\U0001F4DE Call Now</a></div>
</div></section>
<a href="{WA}" class="fab" aria-label="WhatsApp">\U0001F4AC</a>
<div class="mob"><a href="tel:+919739105574" class="c">\U0001F4DE Call</a><a href="{WA}" class="b">\U0001F4F1 Book Consultation</a></div>
</body></html>"""

def visible_text(h):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h)).strip().lower()

def main():
    data = json.load(open(os.path.join(HERE, "loc-data.json"), encoding="utf-8"))
    texts = {}
    print("GENERATED PAGES:")
    for d in data:
        h = page_html(d)
        open(os.path.join(OUT, d["slug"] + ".html"), "w", encoding="utf-8").write(h)
        wc = len(visible_text(h).split())
        texts[d["slug"]] = visible_text(h)
        depth = "gold" if d.get("zones") else "base"
        ok = "OK" if wc >= 1500 else ("ok" if wc >= 600 else "THIN")
        print(f"  {wc:>5}w  [{depth:>4}] {ok:>4}  {d['slug']}")
    print("\nUNIQUENESS GUARD (pairwise similarity, lower = more unique):")
    worst = 0.0
    for a, b in itertools.combinations(texts, 2):
        r = SequenceMatcher(None, texts[a], texts[b]).ratio()
        worst = max(worst, r)
    print(f"  worst-case similarity: {worst:.2f}  ({'PASS' if worst <= 0.7 else 'FAIL'} threshold 0.70)")

if __name__ == "__main__":
    main()
