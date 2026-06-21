#!/usr/bin/env python3
"""Turn generated standalone pages into WordPress-ready content blocks.

- Scopes all CSS under .vvloc so it can't affect the Astra theme.
- Full-bleed wrapper so dark hero sections span the viewport (like vv2 home).
- Strips the page's own floating WhatsApp/mobile bar (site already has one).
- Points the breadcrumb 'Locations' at an existing page.
Outputs generated/wp/<slug>.html (self-contained preview) + _scoped.css.
"""
import os, re, json

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.join(HERE, "generated")
WP = os.path.join(GEN, "wp"); os.makedirs(WP, exist_ok=True)
PREFIX = ".vvloc"

def prefix_sel(sel):
    parts = []
    for s in sel.split(","):
        s = s.strip()
        if not s: continue
        if s == ":root": parts.append(s)
        elif s in ("html", "body"): parts.append(PREFIX)
        elif s == "*": parts.append(PREFIX + " *")
        else: parts.append(PREFIX + " " + s)
    return ",".join(parts)

def scope_css(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    out = []; i = 0; n = len(css)
    while i < n:
        while i < n and css[i] in " \n\t": i += 1
        if i >= n: break
        br = css.index("{", i)
        depth = 1; j = br + 1
        while j < n and depth > 0:
            depth += (css[j] == "{") - (css[j] == "}"); j += 1
        inner = css[br + 1:j - 1]
        head = css[i:br].strip()
        if head.startswith("@media"):
            out.append(head + "{" + scope_css(inner) + "}")
        else:
            out.append(prefix_sel(head) + "{" + inner.strip() + "}")
        i = j
    return "".join(out)

def body_of(htmlsrc):
    b = re.search(r"<body>(.*)</body>", htmlsrc, flags=re.S).group(1)
    b = re.sub(r'<a [^>]*class="fab".*?</a>', "", b, flags=re.S)   # drop floating WA (site has one)
    b = re.sub(r'<div class="mob">.*?</div>', "", b, flags=re.S)   # drop sticky mobile bar dup
    b = b.replace('href="/locations/"', 'href="/vastu-consultant-bangalore/"')
    return b.strip()

def main():
    css = open(os.path.join(HERE, "loc.css"), encoding="utf-8").read()
    scoped = scope_css(css) + PREFIX + "{margin-left:calc(-50vw + 50%);margin-right:calc(-50vw + 50%);width:100vw;overflow-x:hidden;box-sizing:border-box}"
    open(os.path.join(WP, "_scoped.css"), "w", encoding="utf-8").write(scoped)
    data = json.load(open(os.path.join(HERE, "loc-data.json"), encoding="utf-8"))
    print(f"scoped CSS: {len(scoped)} bytes")
    total = 0
    for d in data:
        slug = d["slug"]
        src = open(os.path.join(GEN, slug + ".html"), encoding="utf-8").read()
        body = body_of(src)
        wrapped = f'<div class="vvloc">{body}</div>'
        open(os.path.join(WP, slug + ".html"), "w", encoding="utf-8").write(f"<style>{scoped}</style>{wrapped}")
        total += len(body)
        print(f"  body {slug}: {len(body)} bytes")
    print(f"total body bytes: {total}")

if __name__ == "__main__":
    main()
