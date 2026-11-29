# What the output looks like

Ema works through it live (doing it herself or making VA tasks). Big blocks overwhelm her. So:
- One client at a time, in order of fastest money. One short top line with the order.
- Per client: one line of numbers + verdict, then **numbered steps she can do right now** (one action per step, exact ad / ad set / budget / number). Then the ad bank as its own short step.
- Page fixes = one step: "Page: separate task".
- After the checklist: **"Top 3 holding back ROI"** per client (ours or the client's), biggest first.
- Numbers written "7d / 14d". Specific. No em dashes. No buzzwords. No "what this means" paragraphs.
- Chat only.

## MONDAY, in this order
1. **The board** (one table, every live client): client · signal · leads/day 7d / 14d · 30-min booked 7d / 14d · cost per 30-min booking 7d / 14d (target) · ROI 3 months collected (🚩 rules) · the one fix this week.
2. **CAPI / tracking recap:** client · Meta leads 7d · sheet (or GHL) leads 7d · match % · last check · better / worse / same. Within 15% = ✅.
3. **Grouped action recap:** 🟢 Scale · ⬆️ Bump the budget · 🔴 Leads come in, nobody books · 🟡 Calls booked, people don't show or buy · 🔧 Page is broken · ⚪ No data · ⏳ Too new · Off (only if turned off in the last 7 days). Per client: **bold name**, one line of numbers, "Monday:" 1-2 actions, "Then:" next fix. Skip empty groups. End with **"Your Monday in order:"**.
4. **Deep block per live client** ("super specific, not surface level"):
   - Ladder with numbers at every step: spend → clicks → leads (GHL) → prequalified → booked → taken → clients → revenue, 7d and 14d, and where it breaks.
   - Per ad set and per ad (from `ghl_by_adset.py`): spend, real leads, CPL, bookings, cost per booking, sales, Meta ÷ GHL. Every ad named: keep / kill candidate (rule + spend vs kill line) / too early.
   - The ROI walk's top leaks with multipliers.
   - Numbered steps with exact ad set, ad name, budget and number, plus what to check after (which number, by when).
   - What we don't know yet and how to find out (who to ask, which tag or column).
5. **Client recaps** (drafts, never sent). Not for Pacow, Gaja, LNA or AA. Format in `CLAUDE.md` ("Client recaps"): Good news (2-3) · Bad news (2-3) in plain words · How to get ROI (1-2) · Action items (their side) · roadmap link line · course reminder only for GrowthOS / DWY clients.
6. **To-do list** (below).

## WEDNESDAY, per client
1. Tracking gate line (from Monday, or re-checked).
2. **Kill table**, ad level, 7 days: ad · spend · leads (GHL) · booked · cost per booking · sales · spend vs the 2x-CPB / 2-3x-CAC lines · KILL / keep / watch. Plus every ad "with issues" or rejected. Say which ads to turn off to bring CPL or cost per booking down, with numbers.
3. **Campaign split** for clients with 2+ live campaigns (`campaign_split.py`), one verdict line per campaign.
4. **Scale decision:** Lead campaigns = the 3 checks table (7d and 14d). Others = the 4 gates table. Always show the ROI line and the top leak's ROI ×.
5. **Ad set table:** ad set · budget · leads/day 7d · frequency · learning · last edit · action (new ad set / leave alone / bump / cut 20%).
6. **Ad bank** (never skipped).
7. **Airtable changes** list (write only after Ema says go).

End of Wednesday: **Recap table** (client · verdict · why · #1 ROI leak (×) · ROI flag), then the **To-do list**. No client recaps on Wednesday.

## Client block format (inside Monday deep blocks and Wednesday scaling)
```
### <Client> · Level <n> · <x> booked/day
ROI: <last month> collected <c>% / contracted <k>% · 3 months <c>% / <k>% <🚩 or ok>

| Metric (backwards from ROI) | Actual | Baseline | ROI × | Fix |
(rows from roi_backwards.py; Fix only on rows × 1.05+ or BROKEN; data gaps as one row)

Fix top 2-3 together: ROI <now> → <after>

| Gate | Result |  (or the 3 Lead checks table)

**✅ Scale: <next step>** or **❌ Don't scale: <gate that failed>**
```

## To-do list (end of EVERY run, both days)
```
Group 1: get to 10 leads a day (closest and fastest first)
1. <Client> · <x> leads/day · <cost per 30-min booking, or CPL / cost per registration if no bookings>

* <action>
* <action>

Group 2: already at 10+ leads a day → now ROI
<n>. <Client> · <x> leads/day · <CPL vs goal>

* <action>

Group 3: no data / off
<n>. <Client> (<paused / sheet blank since X>)

* <action>
```
- Numbering runs across the 3 groups. Short bullets, one action each, exact ad / ad set / budget.
- Page work = "Page test: opt-ins <now>% → <goal>%".
- If Ema pastes her last list: struck-through = done (drop), everything else still true comes back.
