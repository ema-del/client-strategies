# Decision rules on one page

Short version of `CLAUDE.md`. When in doubt, `CLAUDE.md` wins. Then the Skool playbook. Never generic advice.

## Targets (template, same on most sheets, all in USD even for non-USD accounts)
- CPL under $15, max $45. **Prequalified-Lead clients (Pacow): about $50 per prequalified lead is good.**
- Cost per 30-min booked: under $150, max $300.
- Cost per 60-min booked: under $250, max $500 (Pacow judges on the 60-min call, €250).
- Cost per new client: under $1,000, max $2,000.
- Collected ROI over 200%, contracted ROI over 400%.
- DM funnels (PP, Class101): cost per booked call under $200, max $250, cutoff $500. Cost per message under $15, cutoff $30-40.
- Blank target → client's BEST MONTH from `scale_data.py` → generic fallback.
- Note the template targets once per run.

## Order of judging
1. Sales. 2. Cost per booked call. 3. Only if leads don't book: CPL. Never CPM (directional only), never cost per qualified call.

## Signals (Monday board, on the 7-day roll)
- 🟢 cost per 30-min booking at/under target AND bookings coming in.
- 🟡 bookings but over target, OR under 10 leads/day, OR too new.
- 🔴 0 bookings, clicks with no leads, or cost per booking over 1.3x max.
- Say if 14d disagrees (improving / getting worse).

## Kill rule (ad level, Wednesday only)
1. Judge on cost per booked call once the ad has spent **2x the cost-per-booked target** ($150 target → $300; Pacow €250 → €500).
2. Over target at that spend → **KILL**.
3. In target → keep until **2-3x the CAC target** ($3k-4k) before killing for no sales.
4. CPL only matters if leads aren't booking. Then a fresh ad with high CPL and 0 bookings can go early.
5. DM funnels: kill at 2-3x the cost-per-call KPI with no qualified call. Don't touch for the first 3 days.
6. Before killing a whole campaign: walk its ladder side by side with the alternative. If the leak is after the opt-in (survey, show-up, close, tracking), fix that first.
7. Always say what you checked (GHL bookings per ad, Meta spend per ad, ad set CPL) and flag missing booking tags (GHL can undercount vs the sheet).

## Lead-optimized campaigns: 3 checks (instead of the 4 gates)
How to tell: ad set `optimization_goal` / `promoted_object.custom_event_type` = LEAD. Names are a hint, not proof.
| Check | Window | Pass |
|---|---|---|
| 1. 10+ leads/day | 7d and 14d | both ≥ 10 |
| 2. Booked + taken | 7d and 14d | both > 0 |
| 3. Closes | last 30 days | > 0 |
- Check 1 fails, CPL under max → ⬆️ +20% budget on the existing ad set, then fix what 2/3 say.
- Check 1 fails, CPL at/over max → no bump, fix CPL (page or ads, whichever the ROI walk ranks higher).
- Check 2 or 3 fails → ❌ don't scale, fix that step.
- All pass → ✅ scale with a NEW ad set (new pain/angle/format/audience). Never touch the original winning ad set.
- B2B prequalified Lead ad set: +20% every 2-3 days while CPM, frequency and cost per result stay flat, up to about €500/day, then a new ad set.

## Everything else: 4 gates (stop at the first NO)
1. Money back: collected 200%+ and contracted 400%+ over the last 3 full months (lag can pass, say so).
2. Can they close: show-up and close rate at target on 5+ calls taken.
3. Cheap calls: cost per booked at/under target on 7d AND 14d (3+ bookings each), 3-day not 50%+ above normal.
4. Ready in Meta: out of learning, no budget change in 2-3 days, not a refresh case.

## Scaling levels (booked calls per day, 7d)
- Level 1 (under 3/day): 1 campaign, 1 ad set, 5 ads. +20% every 2-3 days only when out of learning AND at target. Refresh when cost per booking is 50%+ above normal over 3 days: add 2-3 new ads from the winning pain, new formats.
- Level 2 (3-10/day): add a testing ad set at $100-200/day with 3-5 new ads. Promote a test ad after 2-3 calls at/under target. ABO.
- Level 3 (10+/day): several ABO ad sets, 1-3 winners each.

## Other rules that come up every week
- **Budget down:** numbers go south → cut 20%. Never back to the starting budget in one go.
- **Frequency over 1.5 on cold** → new ad set, not more budget. (A long-running winner at 7-day ~1.5 / 30-day ~2 is normal.)
- **New ads go into a new ad set** at about $50-100/day. Never into a winning ad set (they starve). Exception: a declining long-running winner can get ~3 of the best new ads.
- **Webinars:** huge creative variety, at least 10 different ads. Adding ads to the same ad set is fine under 20 registrations/day.
- **Cost jumps on a long-running winner:** 1-2 bad days is not a signal. Check CPM, frequency, CTR, opt-in rate vs last 7-30 days first.
- **Show-up drop:** fix ads first, then test a VSL before the application as a 70/30 split.
- **Close rate depends on the source:** cold direct-application ~10-12%, cold in general ~20-30%, organic ~50-60%.
- **Q4:** CPMs climb into Black Friday and the holidays. Fill the pipeline for January.
- **Leads but no bookings:** before more ads, check the follow-up. Who's calling the prequalified leads, how fast, how many touches. (Pacow, Nov 27: 22 prequalified leads in 2 weeks, 0 booked any call, 14 already dropped to Long Term Nurture.)

## Ad bank (every live client, every Wednesday)
- "Add new ads now? yes / not yet / no" + one-line reason.
- Where they go (new ad set ~$50/day, same ad set for webinars, or the bank).
- The winner it builds on (sales first, then cost per booked call; say which), what stays locked (offer, winning pain, and for a proven format like Pacow's "1st video ever": its body), 3-5 directions.
- Ema prefers more of the best-performing format over new formats. Videos > image ads for Pacow.

## Airtable winner rule
1+ sale at cost per sale under $2,000, otherwise cost per main booked call at/under the sheet's MAX (B2C 30-min $300, Pacow 60-min €500, DM $250). A live ad with 1 booking stays Testing.
