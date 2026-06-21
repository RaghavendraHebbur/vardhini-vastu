#!/usr/bin/env python3
"""Page quality + conversion evaluator (the 'val_bpb' for our SEO pages).

Scores every generated page against an objective rubric and reports PASS/FAIL
per gate. Inspired by the generate->evaluate->iterate loop in karpathy/autoresearch:
only pages that clear every gate are allowed to ship.
"""
import json, os, re, html, itertools
from difflib import SequenceMatcher

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.join(HERE, "generated")
DATA = {d["slug"]: d for d in json.load(open(os.path.join(HERE, "loc-data.json"), encoding="utf-8"))}
PHONE = "+91 97391 05574"

def vis(h):  # visible text from html
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h)).strip()

def entities(d):
    ent = {d["area"]} | set(d.get("sub_areas", [])) | set(d.get("landmarks", []))
    ent |= {n for _, n in d.get("nearby", [])}
    ent |= {"Raghavendra Hebbur", "VIDS", "Lecher Antenna", "Geo Master", "Bangalore", "Google"}
    for z in d.get("zones", []):
        ent.add(z["name"].split(" (")[0])
    return ent

def score(slug, raw):
    d = DATA.get(slug, {})
    text = vis(raw); low = text.lower()
    wc = len(text.split())
    title = (re.search(r"<title>(.*?)</title>", raw) or [None, ""])[1]
    meta = (re.search(r'name="description" content="(.*?)"', raw) or [None, ""])[1]
    ent_hits = sum(1 for e in entities(d) if e.lower() in low)
    gates = {
        "words>=1500":        wc >= 1500,
        "AEO answer":         'class="answer"' in raw and '<b>yes' in raw.lower(),
        "FAQ>=5":             raw.count('class="fq"') >= 5,
        "entities>=15":       ent_hits >= 15,
        "int.links>=5":       raw.count('href="/') >= 5,
        "NAP exact":          PHONE in raw and "10+" in raw and "₹15,000" in raw,
        "title 45-65":        45 <= len(title) <= 65,
        "meta 140-170":       140 <= len(meta) <= 170,
        "case metric":        raw.count('case-res') >= 1,
        "social proof":       'class="reviews"' in raw and "248" in raw,
        "authority(E-E-A-T)": 'class="author"' in raw,
        "scarcity nudge":     'class="nudge"' in raw,
        "lead magnet":        'class="magnet"' in raw,
        "value anchor":       'class="anchor"' in raw,
        "WhatsApp CTA":       "wa.me" in raw,
    }
    return wc, ent_hits, gates

def unique_text(d):
    """Concatenate only the UNIQUE authored fields (not shared template chrome),
    so similarity reflects real content overlap at scale."""
    parts = [d.get("answer", ""), d.get("p1", ""), d.get("p2", ""),
             d.get("p3", ""), d.get("intro_extra", "")]
    parts += [z.get("name", "") + " " + z.get("text", "") for z in d.get("zones", [])]
    parts += d.get("tips", [])
    for c in (d.get("case", {}), d.get("case2", {})):
        parts += [c.get("title", ""), c.get("problem", ""), c.get("analysis", ""), c.get("remedy", "")]
    parts.append(d.get("testimonial", {}).get("quote", ""))
    parts += [f.get("q", "") + " " + f.get("a", "") for f in d.get("faqs", [])]
    return re.sub(r"\s+", " ", " ".join(parts)).strip().lower()


def main():
    files = sorted(f for f in os.listdir(GEN) if f.endswith(".html"))
    # uniqueness: body-only (authored fields from loc-data.json), compared corpus-wide
    texts = {slug: unique_text(d) for slug, d in DATA.items()}
    uniq = {}
    for a in texts:
        worst = max((SequenceMatcher(None, texts[a], texts[b]).ratio() for b in texts if b != a), default=0)
        uniq[a] = worst

    print(f"{'PAGE':<34}{'WORDS':>6}{'ENT':>5}{'UNIQ':>6}  GATES        VERDICT")
    print("-" * 78)
    all_pass = True
    for f in files:
        slug = f[:-5]
        raw = open(os.path.join(GEN, f), encoding="utf-8").read()
        wc, ent, gates = score(slug, raw)
        gates["uniqueness<0.70"] = uniq[slug] < 0.70
        passed = sum(1 for v in gates.values() if v); total = len(gates)
        ok = passed == total
        all_pass &= ok
        fails = [k for k, v in gates.items() if not v]
        verdict = "PASS" if ok else "FAIL: " + ", ".join(fails)
        print(f"{slug:<34}{wc:>6}{ent:>5}{uniq[slug]:>6.2f}  {passed}/{total:<10}{verdict}")
    print("-" * 78)
    print("BATCH:", "ALL PASS - ready to publish" if all_pass else "some pages need work (see FAIL reasons)")

if __name__ == "__main__":
    main()
