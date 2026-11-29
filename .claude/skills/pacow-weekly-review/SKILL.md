---
name: pacow-weekly-review
description: Run Pacow Media's Monday funnel review and Wednesday media buying + scaling review for every client, exactly the way Ema runs them. Use when someone types "monday", "wednesday", "scale", "weekly review", "mix of monday and wednesday", or asks to review / scale / kill ads for the Pacow client roster. Read-only on Meta, sheets, pages and budgets; GHL reads allowed; Airtable writes only after Ema says go.
---

# Pacow weekly review (Monday + Wednesday)

This skill is the **how**. The **rules** live in `CLAUDE.md` at the repo root (roster, targets, gates, Lead checks, kill rules, output formats, Ema's decisions with dates). Claude loads `CLAUDE.md` automatically in this repo. If this skill and `CLAUDE.md` ever disagree, `CLAUDE.md` wins.

Read these before the first run:
- `references/setup.md`: one-time access and connector setup (do this first, or nothing works)
- `references/data-pull.md`: exact tool calls, file names and script commands
- `references/subagent-briefs.md`: copy-paste briefs for the Meta and GHL helper agents
- `references/decisions.md`: the decision rules on one page (kill, scale, signals, gates)
- `references/output.md`: what Monday and Wednesday output looks like, in order
- `references/pitfalls.md`: every mistake already made once, so you don't make it twice

## Golden rules (never break these)

1. **Read only.** Never change a Meta budget, status, ad, Google Sheet, landing page or GHL record. Reading GHL is always fine. Any GHL change, any Airtable write and anything live needs Ema's OK first. You give findings and steps; Ema (or the VA) makes the changes.
2. **Never send a partial review.** Wait until sheets, Meta AND GHL are all in. If one failed, say so at the top and don't judge ad sets on Meta numbers alone.
3. **Leads, CPL and bookings per ad come from GHL, never Meta.** Meta's lead count only goes in the tracking recap.
4. **Always 7-day AND 14-day**, side by side, windows ending **yesterday** (today's row is incomplete).
5. **Treat the sheet as accurate.** A 0 is a real 0 unless Ema says the sheet is behind.
6. **Every client in the roster, every run.** If Ema names a client, put it first but still cover everyone (unless she says "only"). Offboarded clients are never mentioned.
7. **Judge on sales, then cost per booked call. Never CPL alone, never CPM.**
8. **Writing style for anything Ema reads:** short bullets, answer first, no em dashes, no buzzwords (leverage, unlock, seamless, crucial ...), specific numbers, take a stance. Chat only, no artifacts for the review itself.
9. **Draft, never send.** Client recaps, Slack messages and emails are drafts for Ema.

## The run, step by step

Work out the dates first (Python, today = run day):
- `END` = yesterday. `S7` = END minus 6 days. `S14` = END minus 13 days.
- GHL date filters use each client's **own time zone** (table in `references/data-pull.md`).

### Step 1. Kick off the data pull (all in parallel)
1. **Sheets:** in the main session, call Google Drive `download_file_content` for every roster Sheet ID with `exportMimeType = application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`. Do them all in one parallel batch. Each result says "saved to <path>": write the paths down as `key=path`. That's expected, not an error.
2. **Meta:** start the Meta helper agent with the brief in `references/subagent-briefs.md` (background).
3. **GHL:** start the GHL helper agent with the brief in `references/subagent-briefs.md` (background).
Big Meta/GHL results flood the chat if you pull them yourself. Always use the helper agents.

### Step 2. Sheet numbers (while the agents run)
```
python3 scripts/scale_data.py --as-of <today> pcw=<path> pp=<path> c101=<path> nae=<path> uca=<path> ms=<path> ips=<path> cna=<path> tc=<path> gaja=<path> lna=<path> aa=<path>
python3 scripts/roi_backwards.py --as-of <today> <same key=path list>
python3 -I scripts/window.py <S7> <END> <S14> <same key=path list>
```
- `scale_data.py`: eligibility, targets, daily rows, T7/T14/T3, scorecards, ROI check and flag.
- `roi_backwards.py`: the ROI walk with "ROI x if fixed" per link.
- `window.py`: the exact 7d / 14d rolls for the Monday board.
- CPP is a webinar sheet: the scripts can't read it, read its tabs by hand (Google Sheets `get_values`).
- If a download failed: retry once; if "message too large", export as `application/zip` and run `python3 -I scripts/html2xlsx.py <saved path> <scratchpad>/<key>.json 2026`, then pass `<key>=<scratchpad>/<key>.json`.

### Step 3. Turn the agents' results into files
When each agent finishes, the Agent result gives an agent ID. Its transcript is at
`~/.claude/projects/<project folder>/<session id>/subagents/agent-<agentId>.jsonl` (use `ls -t` on that folder to find it).
```
python3 -I scripts/extract_calls.py <meta agent transcript> <scratch>/meta_calls.json
python3 -I scripts/split_calls.py <scratch>/meta_calls.json <scratch>/run --w7 <S7>:<END> --w14 <S14>:<END>
python3 -I scripts/extract_calls.py <ghl agent transcript> <scratch>/ghl_calls.json
python3 -I scripts/split_calls.py <scratch>/ghl_calls.json <scratch>/run --w7 <S7>:<END> --w14 <S14>:<END>
python3 -I scripts/ghl_compact.py <scratch>/run/ghl_raw <scratch>/run
```
You now have `meta_<key>_7d.json`, `meta_<key>_14d.json`, `meta_adsets.json`, `ghl_<key>.json`.

### Step 4. Real numbers per ad set and per ad (GHL)
For every client on GHL, both windows:
```
python3 -I scripts/ghl_by_adset.py --meta <scratch>/run/meta_<key>_7d.json --ghl <scratch>/run/ghl_<key>.json --from <S7> --to <END> [tags]
python3 -I scripts/ghl_by_adset.py --meta <scratch>/run/meta_<key>_14d.json --ghl <scratch>/run/ghl_<key>.json --from <S14> --to <END> [tags]
```
- Pacow: no tag flags (defaults fit Pacow).
- Other clients: `--tag 'b30=booked' --tag 'won=won|purchas|closed|new client|paid subscriber'`. Check the client's tag names in `ghl_<key>.json` first.
- Fix anything under UNMATCHED with `--map "<utm_content>=<meta ad name>"`.
- Clients with 2+ live campaigns: also run `scripts/campaign_split.py` (see `CLAUDE.md`, "Clients with 2+ campaigns").

### Step 5. Decide, client by client
For each client, in order of fastest money:
1. Tracking: Meta leads vs GHL (or sheet) leads, same dates. Within 15% = fine. First check what the Lead event should fire on.
2. Walk the ladder backwards from ROI (`roi_backwards.py` output), find the most-upstream broken number.
3. Lead-optimized campaigns: the 3 Lead checks. Everything else: the 4 gates. See `references/decisions.md`.
4. Kill table at ad level (Wednesday): cost per booked call after 2x its target in spend.
5. Ad bank directions for every live client (Wednesday).

### Step 6. Write the output
Follow `references/output.md` exactly (Monday order and Wednesday order are different). Always end with the To-do list (Group 1 / 2 / 3). Client recaps on Monday only, and never for Pacow, Gaja, LNA or AA.

### Step 7. Wednesday only: Airtable sync
Build the "Airtable changes" list per `docs/airtable_ad_board.md`. Show it to Ema. Write to Airtable only after she says "go".

### Step 8. Wrap up
- List what you couldn't check and who to ask.
- If Ema gives a new rule during the run, add it to `CLAUDE.md` in the right section with "(Ema, <date>)", commit and push to the working branch. Don't change the process on your own.

## "Mix of Monday + Wednesday"
Ema sometimes skips Monday. Then do one combined run: one data pull, the Monday board + tracking recap first, then the Wednesday per-client blocks (kill table, scale decision, ad set table, ad bank), then the Airtable changes list, then the To-do list. Client recaps only if she asks.

## When to stop and ask Ema
- A client's ads look off for 7+ days, or a new ad account is spending that isn't in the roster.
- Revenue moved in the sheet with no new clients (or numbers moved between months).
- The Lead event seems to fire on the wrong thing.
- Any decision that turns off a whole campaign, or changes a budget by more than 20%.
- Anything client-facing (check their offer first: Drive "01. Clients" → "00. Client Profiles (Claude)").
