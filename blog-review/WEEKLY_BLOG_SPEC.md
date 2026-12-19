# Weekly blog job (Pacow)

Runs every week. Output: ONE new draft in the review app. Never publish anywhere. Ema approves in the app, then a VA pastes the HTML into a GHL funnel page code element.

## Where things are
- Source transcripts: Google Drive folder "Blog Source Transcripts" (id `1_29ZUaVtkhVmKMxRMeESVBDfYDySL0CW`), under "10. TO BE ASSIGNED".
- Index: Google Doc "Transcript Index (Doc)" (id `1emFJcnaz1t2Jq6BDaYRNDNQKmoaTsJOTsmpvlg6jSwM`). One line per video: `title | source | link | date | doc link | status | used in blog`.
- Review app: artifact slug `e83dd07d-369b-4f07-98bd-2443c11edd72` (database collection `posts`, one doc per post).
- Template: `blog-review/blog-template.html` (class prefix `pmb-`, paste-ready for one GHL code element).
- CTA, always: https://lp.pacowmedia.com/freetraining (the template adds utm_source=blog and utm_campaign=<slug>).

## Every run, in this order
1. **Revisions first.** Read all `posts` docs (db_list on the artifact). For any post with status `changes`: read its unresolved `feedback` items, rewrite the HTML to fix each one, then write back: `html`, `version` + 1, `status: "draft"`, `changeNote` (one plain sentence on what changed), and mark those feedback items `resolved: true`. Then stop. Do not write a new post this week until the revision is done. (If there is no revision, continue.)
2. **Skip if backlog.** If 2 or more posts are still `draft`, write nothing new. Say so in the run summary.
3. **Pick the topic.** Read the index doc. Choose a video whose "used in blog" is blank. Prefer: (a) topics with a clear searchable question (how to, why, X for Y), (b) videos with numbers and stories, (c) mix sources over time (Ema coaching, Skool modules, Viktorija YouTube). Group 2 to 3 related transcripts if one is thin. Never reuse a topic already in `posts`.
4. **Read the transcripts** from the Drive docs. Use only what is in them for claims, numbers and stories. Never invent results, clients or numbers. If a number is unclear, leave it out.
5. **Write the post** (rules below). Write the body as `blog-review/posts/<slug>.txt` (format in `build_post.py`), run `python3 blog-review/build_post.py posts/<slug>.txt out/<slug>.json` (it applies the template and checks dashes, banned words and links; fix anything it flags), then write the JSON to the app database with `db_write_files`: `posts/<slug>` with fields:
   `title, slug, week` (e.g. "Week of Dec 22, 2026"), `status: "draft"`, `version: 1`, `createdAt` (ms), `html`, `metaDescription` (under 155 chars), `seoTitle` (under 60 chars), `sources` (list of video titles), `feedback: []`.
6. **Mark the sources used**: update the index doc lines, "used in blog" = the post slug.
7. **Run summary** (3 bullets): topic chosen and why, sources used, anything Ema must check (names, numbers, claims).

## Post rules
- Format: follow the template and Matt Shiver's structure: category tag, claim-style H1, byline, "Short answer" box, 2 to 3 intro paragraphs, 8 to 12 H2 sections (each H2 is a full claim sentence), mid-page CTA box, 4 to 6 FAQ, author box, disclaimer. Aim for 2,000 to 3,000 words.
- Open the intro with a specific line about the reader's situation, not a definition.
- 1 to 2 sentence paragraphs. Bold run-in labels in lists. A table or callout only when it helps.
- Links: NO links anywhere in a post except the free training CTA (https://lp.pacowmedia.com/freetraining). No internal links to other posts, no external links, no "see our other guide" references (Ema, 2026-12-19). `build_post.py` fails the build if any other link appears.
- Voice: first person, plain, confident, specific numbers, takes a stance.
- Ema's writing rules, always:
  - No em dashes. Use commas, periods or parentheses.
  - No "this isn't X, it's Y" or "not X, but Y" sentences. Say what it is.
  - Banned words: delve, leverage, unlock, seamless, elevate, empower, streamline, game-changer, crucial, robust, transformative.
  - No "Great question", "I hope this helps", "Let's dive in".
  - Use contractions.
- Privacy (Loom coaching sessions are with real clients): never name a client, business, or private detail from a coaching session, and never quote them. Use the lesson, not the person ("one coaching client"). Numbers only if they can't identify anyone. Viktorija's public YouTube clients named in her own videos may be named only as she names them.
- Offers: pull from the transcripts. Never promise results the transcripts don't support. Add a one-line income/results disclaimer in the footer block.
- Author: ask Ema in the run summary if `{{AUTHOR_NAME}}`, bio or photo are missing. Never guess a name or bio.
- Output must be one self-contained block: no `<head>`, `<body>`, `<html>`, no external CSS or JS. Fix any leftover `{{PLACEHOLDER}}` before saving. Keep the JSON-LD valid.

## Hard limits
- Read-only on Meta, GHL, sheets and client data. This job only reads Drive docs, writes to the review app database, and updates the "used in blog" column of the index doc.
- Never send, post or publish to GHL.
