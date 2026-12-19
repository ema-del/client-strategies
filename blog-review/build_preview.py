#!/usr/bin/env python3
"""Build the website preview page (blog index + every post) from out/*.json. Also writes out/blog-index.html (GHL paste-ready /blog grid)."""
import json, glob, html, re, pathlib
here = pathlib.Path(__file__).parent
posts = [json.loads(open(f).read()) for f in sorted(glob.glob(str(here/"out"/"*.json")))]
order = ["increase-sales-call-show-rate","facebook-ads-for-education-businesses","facebook-ads-parents-vs-students","facebook-ad-creative-formats","how-much-budget-for-facebook-ads"]
posts.sort(key=lambda p: order.index(p["slug"]) if p["slug"] in order else 99)
def mins(p): return max(1, round(p["words"]/220))
cards = "".join(
 f'<a class="pmbi-card" href="/blog/{html.escape(p["slug"])}/" data-slug="{html.escape(p["slug"])}"><span class="pmbi-tag">Guide</span><h2 class="pmbi-title">{html.escape(p["title"])}</h2><p class="pmbi-desc">{html.escape(p["metaDescription"])}</p><span class="pmbi-more">{mins(p)} min read &rarr;</span></a>'
 for p in posts)
css = """<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
.pmbi{--ink:#14171f;--text:#2b2f3a;--mute:#666d7c;--line:#e3e6ec;--soft:#f4f6fa;--accent:#1f5eff;font-family:'Inter',-apple-system,'Segoe UI',Roboto,sans-serif;color:var(--text);-webkit-font-smoothing:antialiased}
.pmbi *{box-sizing:border-box}
.pmbi__wrap{max-width:1080px;margin:0 auto;padding:56px 20px 72px}
.pmbi__h1{font-size:44px;line-height:1.1;font-weight:800;color:var(--ink);margin:0 0 12px;letter-spacing:-.02em}
.pmbi__sub{font-size:18px;line-height:1.6;color:var(--mute);margin:0 0 40px;max-width:640px}
.pmbi__grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:22px}
.pmbi a.pmbi-card{display:flex;flex-direction:column;gap:10px;background:#fff;border:1px solid var(--line);border-radius:16px;padding:26px;text-decoration:none;color:inherit;transition:transform .15s,box-shadow .15s,border-color .15s}
.pmbi a.pmbi-card:hover{transform:translateY(-3px);box-shadow:0 10px 28px rgba(20,23,31,.09);border-color:#cfd6e4}
.pmbi-tag{font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--accent)}
.pmbi-title{font-size:21px;line-height:1.3;font-weight:800;color:var(--ink);margin:0}
.pmbi-desc{font-size:15px;line-height:1.6;color:var(--mute);margin:0;flex:1}
.pmbi-more{font-size:14px;font-weight:700;color:var(--accent)}
@media(max-width:768px){.pmbi__wrap{padding:36px 18px 48px}.pmbi__h1{font-size:32px}}
</style>"""
index = css + f'<section class="pmbi"><div class="pmbi__wrap"><h1 class="pmbi__h1">The Pacow Media Blog</h1><p class="pmbi__sub">Practical guides on Meta ads, funnels and booked calls for education brands, coaches and agencies.</p><div class="pmbi__grid">{cards}</div></div></section>'
(here/"out"/"blog-index.html").write_text(index)
data = {p["slug"]: {"title": p["title"], "html": p["html"], "seo": p["seoTitle"], "meta": p["metaDescription"], "mins": mins(p), "words": p["words"]} for p in posts}
blob = json.dumps(data).replace("<", "\\u003c")
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Blog Preview: how the posts will look on the website</title>
<meta name="claude:search" content="Website preview of the Pacow Media blog. Shows the /blog card grid and five full blog posts as they would look on the site. Click a card to open a post, use the back link to return. Also called a blog mockup or content preview.">
<style>
body{{margin:0;background:#fff;font-family:system-ui,sans-serif}}
.pv-bar{{position:sticky;top:0;z-index:5;background:#14171f;color:#fff;display:flex;gap:14px;align-items:center;padding:10px 20px;font-size:13px;flex-wrap:wrap}}
.pv-bar b{{font-weight:700}}
.pv-bar a,.pv-bar button{{color:#fff;background:#262b38;border:0;border-radius:8px;padding:6px 12px;font:inherit;cursor:pointer;text-decoration:none}}
.pv-bar .pv-url{{margin-left:auto;font-family:ui-monospace,monospace;color:#9fb0d0}}
.pv-nav{{display:flex;align-items:center;gap:22px;padding:16px 24px;border-bottom:1px solid #e3e6ec;font:600 15px 'Inter',system-ui,sans-serif;color:#14171f}}
.pv-nav .logo{{font-weight:800;font-size:18px;margin-right:auto}}
.pv-nav span{{color:#666d7c;font-weight:500}}
.pv-nav .cta{{background:#1f5eff;color:#fff;padding:9px 16px;border-radius:9px}}
.pv-foot{{background:#14171f;color:#9aa3b5;text-align:center;padding:28px;font:13px system-ui,sans-serif}}
.pv-note{{max-width:720px;margin:0 auto;padding:0 20px}}
.pv-back{{display:inline-block;margin:22px 0 0;color:#1f5eff;font:600 14px system-ui,sans-serif;cursor:pointer;background:none;border:0;padding:0}}
@media(max-width:700px){{.pv-nav span{{display:none}}}}
</style></head>
<body>
<div class="pv-bar"><b>Preview only</b><span>Not live. This is how the blog will look on the website.</span><button id="pv-home">Blog index</button><span class="pv-url" id="pv-url">/blog</span></div>
<div class="pv-nav"><span class="logo" style="color:#14171f">Pacow Media</span><span>Home</span><span>Blog</span><span>Free training</span><a class="cta" style="text-decoration:none">Watch the free training</a></div>
<main id="pv-main"></main>
<div class="pv-foot">Your site footer goes here.</div>
<script type="application/json" id="pv-data">{blob}</script>
<script type="application/json" id="pv-index">{json.dumps(index).replace("<","\\u003c")}</script>
<script>
(function(){{
  var D=JSON.parse(document.getElementById('pv-data').textContent);
  var IDX=JSON.parse(document.getElementById('pv-index').textContent);
  var main=document.getElementById('pv-main'),url=document.getElementById('pv-url');
  function home(){{
    main.innerHTML=IDX; url.textContent='/blog'; window.scrollTo(0,0);
    if(location.hash)history.replaceState(null,'',location.pathname+location.search);
    main.querySelectorAll('a.pmbi-card').forEach(function(a){{a.addEventListener('click',function(e){{e.preventDefault();open(a.getAttribute('data-slug'))}})}});
  }}
  function open(slug){{
    var p=D[slug]; if(!p){{home();return}}
    main.innerHTML='<div class="pv-note"><button class="pv-back" id="pv-back">&larr; All articles</button></div>'+p.html;
    url.textContent='/blog/'+slug+'/   ·   '+p.seo+'   ·   '+p.words.toLocaleString()+' words';
    document.getElementById('pv-back').addEventListener('click',home);
    main.querySelectorAll('a').forEach(function(a){{a.addEventListener('click',function(e){{e.preventDefault()}})}});
    window.scrollTo(0,0); history.replaceState(null,'','#'+slug);
  }}
  document.getElementById('pv-home').addEventListener('click',home);
  var h=(location.hash||'').slice(1); if(h&&D[h])open(h); else home();
  addEventListener('hashchange',function(){{var s=(location.hash||'').slice(1); if(s&&D[s])open(s); else if(!s)home()}});
}})();
</script></body></html>"""
(here/"preview"/"index.html").write_text(page)
print(len(page)//1024,"KB", len(posts),"posts")
