#!/usr/bin/env python3
"""Build review-app post JSON from a posts/*.txt source using blog-template.html styles.
Usage: build_post.py posts/x.txt out/x.json [--date 2026-12-19]
Source format: header lines (key: value), then '===', then body.
Body: blank-line paragraphs, '## H2', '### FAQ question', '- ' lists, '> ' callout, '| ' table rows (first = header).
"""
import sys, re, json, html, time, datetime, pathlib

CTA = "https://lp.pacowmedia.com/freetraining"
BANNED = ["delve","leverage","unlock","seamless","elevate","empower","streamline","game-changer","game changer","crucial","robust","transformative"]

def inline(t):
    t = html.escape(t, quote=False)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)

def esc_attr(t): return html.escape(t, quote=True)

def parse(path):
    head, body = pathlib.Path(path).read_text().split("\n===\n", 1)
    meta = {}
    for l in head.splitlines():
        k, v = l.split(":", 1); meta[k.strip()] = v.strip()
    return meta, body.strip().splitlines()

def render_body(lines, slug):
    out, i, faq = [], 0, False
    para = []
    def flush():
        nonlocal para
        if para:
            cls = "pmb-post__faq-a" if faq else "pmb-post__p"
            out.append(f'<p class="{cls}">{inline(" ".join(para))}</p>'); para = []
    while i < len(lines):
        l = lines[i]
        if not l.strip(): flush(); i += 1; continue
        if l.startswith("## "):
            flush(); t = l[3:].strip(); faq = t.lower().startswith("frequently")
            out.append(f'<h2 class="pmb-post__h2">{inline(t)}</h2>'); i += 1; continue
        if l.startswith("### "):
            flush(); out.append(f'<h3 class="pmb-post__faq-q">{inline(l[4:].strip())}</h3>'); i += 1; continue
        if l.startswith("- ") or re.match(r"^\d+\. ", l):
            flush(); ordered = not l.startswith("- ")
            items = []
            while i < len(lines) and (lines[i].startswith("- ") or re.match(r"^\d+\. ", lines[i])):
                items.append(re.sub(r"^(- |\d+\. )", "", lines[i])); i += 1
            tag = "ol" if ordered else "ul"
            out.append(f'<{tag} class="pmb-post__list">' + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>"); continue
        if l.startswith("> "):
            flush(); out.append(f'<div class="pmb-post__callout"><p>{inline(l[2:])}</p></div>'); i += 1; continue
        if l.startswith("|"):
            flush(); rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split(" | ")]); i += 1
            th = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
            tb = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
            out.append(f'<div class="pmb-post__table-wrap"><table class="pmb-post__table"><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>'); continue
        para.append(l.strip()); i += 1
    flush()
    return out

def build(path, date):
    meta, lines = parse(path)
    slug = meta["slug"]
    parts = render_body(lines, slug)
    # split: everything before FAQ h2 vs FAQ
    idx = next(k for k, p in enumerate(parts) if "Frequently asked" in p)
    main, faq = parts[:idx], parts[idx:]
    text = re.sub(r"<[^>]+>", " ", " ".join(parts)); words = len(text.split())
    mins = max(1, round(words / 220))
    style = re.search(r"<style>.*?</style>", pathlib.Path(__file__).with_name("blog-template.html").read_text(), re.S).group(0)
    d = datetime.date.fromisoformat(date); pretty = d.strftime("%b %-d, %Y")
    cta = f"{CTA}?utm_source=blog&utm_medium=post&utm_campaign={slug}"
    cta_a = f"{CTA}?utm_source=blog&utm_medium=author&utm_campaign={slug}"
    ld = json.dumps({"@context":"https://schema.org","@type":"Article","headline":meta["h1"],"datePublished":date,"dateModified":date,
        "author":{"@type":"Organization","name":"Pacow Media"},"description":meta["meta"]}).replace("<","\\u003c")
    h = [style, '<article class="pmb-post"><div class="pmb-post__wrap">',
         f'<span class="pmb-post__tag">{inline(meta["category"])}</span>',
         f'<h1 class="pmb-post__h1">{inline(meta["h1"])}</h1>',
         f'<p class="pmb-post__by">By Pacow Media · Updated {pretty} · {mins} min read</p>',
         f'<div class="pmb-post__short"><span class="pmb-post__short-label">Short answer</span><p>{inline(meta["short"])}</p></div>']
    h += main
    h.append(f'<div class="pmb-post__cta"><h2 class="pmb-post__cta-h">{inline(meta["cta_h"])}</h2><p class="pmb-post__cta-p">{inline(meta["cta_p"])}</p><a class="pmb-post__btn" href="{cta}">Watch the free training</a></div>')
    h += faq
    h.append(f'<div class="pmb-post__author"><p><strong>Pacow Media</strong>We build Meta ads and booking funnels for education brands, coaches and agencies, and we have run ads for over 45 businesses. <a href="{cta_a}">Watch the free training</a></p></div>')
    h.append('<p class="pmb-post__fine">Results mentioned come from our client work and are not a promise of your results. Your results depend on your offer, market, ad spend and sales process.</p>')
    h.append('</div></article>')
    h.append(f'<script type="application/ld+json">{ld}</script>')
    doc_html = "\n".join(h)
    # checks
    problems = []
    plain = text + " " + " ".join(meta.values())
    if "—" in doc_html or "–" in plain: problems.append("dash")
    for b in BANNED:
        if re.search(r"\b"+re.escape(b), plain, re.I): problems.append("banned:"+b)
    for pat in [r"\bnot [^.]{1,60}, but\b", r"\bisn't [^.]{1,60}, it's\b", r"\bit's not [^.]{1,60}, it's\b", r"\bnot just\b", r"let's dive", r"great question"]:
        for m in re.finditer(pat, plain, re.I): problems.append("pattern:"+m.group(0)[:60])
    links = re.findall(r'href="([^"]+)"', doc_html)
    bad = [u for u in links if not u.startswith(CTA)]
    if bad: problems.append(f"non-CTA links: {bad}")
    if re.search(r"\{\{", doc_html): problems.append("placeholder left")
    doc = {"title": meta["h1"], "slug": slug, "week": "Week of Dec 22, 2026", "status": "draft", "version": 1,
           "createdAt": int(time.time()*1000), "html": doc_html, "metaDescription": meta["meta"], "seoTitle": meta["seo_title"],
           "sources": [s.strip() for s in meta["sources"].split("|")], "feedback": [], "words": words}
    return doc, problems

if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    date = sys.argv[sys.argv.index("--date")+1] if "--date" in sys.argv else datetime.date.today().isoformat()
    doc, problems = build(src, date)
    pathlib.Path(dst).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(dst).write_text(json.dumps(doc))
    print(src, doc["words"], "words", "OK" if not problems else problems)
