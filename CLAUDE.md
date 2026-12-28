# Pacow Client Scaling Review

Triggers: **"monday"** (funnel review) and **"wednesday"** (media buying + scaling). Ema prompts them manually. "Scale" is no longer a separate run: it is part of Wednesday. If Ema types "scale", run Wednesday. Every run covers **ALL clients in the roster**. If she names a client, put that client first, but still cover everyone (unless she says "only").

Everything below (data steps, ROI walk, gates, Lead checks, bad numbers, ROI flag, client recaps) is the toolkit both days use. The day-by-day steps and output formats are in "Monday and Wednesday SOPs" at the end.

This file reuses the rules from the weekly funnel reporting session (`ema-del/business` → `CLAUDE.md`), with one change: the goal is **scaling clients**, not just finding bottlenecks. Every run answers per client: **Is there a funnel leak? If not, do they match the scaling rules? Verdict: Scale, or Don't scale (first fix x, y, z).**

Source for the scaling rules: "Pacow Playbook (from Skool)" in Google Drive (01. Clients), sections "Scaling & Optimizing", "Live Webinar / Challenge Funnel", "IG Follower Funnel / DM Ad Funnel" and "Ads Foundations". Follow the playbook, not generic advice.

This routine is **READ-ONLY**. GHL reads are always allowed without asking; anything that changes GHL (contacts, tags, workflows, appointments) needs Ema's approval first (Ema, 2026-10-28). Never write, PUT, POST, or otherwise modify any Google Sheet, landing page, ad account or budget. Diagnosis and recommendations only. Ema makes every live change.

## Data source (ALWAYS follow these steps, in order)

Every "scale" run pulls the full daily data for every client. Do not skip steps, do not use `read_file_content` on the sheets (it only returns the sheet structure, no numbers), and never guess numbers.

**Step 1. Download every workbook (every client in the roster, both tables, in one parallel batch).**
For each client in the roster, call Google Drive `download_file_content` with:
- `fileId` = the client's Sheet ID
- `exportMimeType` = `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`

This exports the whole workbook (every month tab, daily rows). The result is too big for chat, so the tool saves it to a file and the error message gives the path (`.../tool-results/mcp-Google_Drive-download_file_content-XXXX.txt`). Note each client's path. That's expected, not a failure.

**Step 2. Run the data script once with all the files** (add the extra keys, e.g. `lv=<path> cz=<path> ips=<path> cna=<path> tc=<path> pocr=<path>`; webinar sheets are read by hand).
```
python3 scripts/scale_data.py --as-of <today YYYY-MM-DD> pcw=<path> edv=<path> pp=<path> c101=<path> nae=<path> sma=<path> uca=<path> ms=<path>
```
(`openpyxl` is installed by the SessionStart hook in `.claude/settings.json`. If it's missing: `pip install -q openpyxl`.)

Per client the script prints:
- **ELIGIBLE:** checks the two most recent dated rows up to yesterday. "NO" = ads are off: still list the client (one short block: ads off since when, last ROI, what to fix before relaunch). Never drop a client from the run.
- **TARGETS** from the current month tab.
- **DAILY last 10 days** (spend / clicks / leads / booked 30 / booked 60 / taken 30 / taken 60, plus notes).
- **T7** (yesterday and the 6 days before), **T14** (yesterday and the 13 days before) and **T3** (last 3 days), aggregated from raw counts: CPM, CTR, CPC, LPCR, CPL, pre-qualified and qualified rates, cost per qualified, lead to booked, cost per booked (30, 60, all), show-up, close rate, cost per client, booked calls per day.
- **Month history:** current month to date + the last 3 full months.
- **BEST MONTH** cost per booked call (months with 5+ bookings), the fallback baseline when a target is blank.
- **FLAG** when calls taken = 0 but bookings > 0 in T7.
- **SCORECARD T7** and **SCORECARD T14** (top of funnel: CTR, LPCR, CPL, lead-to-qualified, cost per booked) and **SCORECARD last full month** (every metric with a sheet target, including show-up, cost per call taken, close rate, cost per client, ROI). Each line says Good / Borderline / BAD, then an **ALL BAD** line.
- **ROI CHECK** for the last full month, the last 3 full months and year to date, with **ROI FLAG** when collected ROI is under 200% or contracted ROI is under 400%.

The windows end **yesterday**, because today's row is usually incomplete.

**Always review BOTH the last 7 days AND the last 14 days**, for every client, every run. Show both numbers side by side (e.g. "CPB T7 $204 / T14 $126") and judge both. When they disagree, say which way it's trending (T7 better than T14 = improving, worse = getting worse). T3 is only for the refresh check.

**Step 3. Only if a download fails** for a client: if the connector says the message was too large, re-download with `exportMimeType` = `application/zip` (HTML of every tab) and convert with `python3 -I scripts/html2xlsx.py <saved path> <scratchpad>/<key>.json 2026`, then pass `<key>=<scratchpad>/<key>.json` to the scripts. Otherwise retry that one once. If it still fails, say so for that client and carry on with the rest. Never fill gaps with guesses.

**Step 4. Meta Ads (only for clients that pass step 1, "no leak").** Use the Meta Ads MCP to check what the sheet can't show: ad set learning status, last budget change, current daily budget, ABO vs CBO, number of live ads, testing ad set (Level 2+), and frequency. Check `is_ads_mcp_enabled` via `ads_get_ad_accounts` first. EdvancedLearning and Class101 are MCP-blocked: write "verify in Ads Manager". **Read only. Never change a budget, status or ad.**

### Reading the data
- **Calls taken = 0 with bookings > 0:** treat it as accurate (0 shows) unless Ema says the sheet is behind (Ema, 2026-10-21). Only flag it when it's the first problem in the chain; if there's a bigger issue upstream (page, leads, booking), flag that one and leave the calls-taken flag out, because Ema doesn't always update calls taken (Ema, 2026-10-28).
- **Template targets:** right now the 8 call-funnel sheets carry the same template targets (CPL <$15, max $45; cost per 30-min booked <$150, max $300; cost per 60-min booked <$250, max $500), in USD even for Smarta (GBP). Use them, but note it once per run until the sheets get client-specific targets.
- **Prequalified Lead event (Matt, 2026-10-22):** when the Lead event fires only on prequalified opt-ins, or the ad is a direct offer ("we'll help you", not a free training), the $15-25 CPL template is for free-training opt-ins and doesn't apply. **About $50 per prequalified lead is good.** Applies to Pacow now (B2B, Lead fires on prequalified) and any client set up the same way. Use $50 as the CPL target in the Lead checks for these clients, and still judge on cost per booked call first.
- **Kill/scale targets:** cost per booked call target = the sheet's Cost Per 30 Booked ($150, max $300; Pacow: Cost Per 60 Booked $250). CAC target = the sheet's Cost Per New Client ($1,000, max $2,000). We don't track cost per qualified call: never use it.
- **Which booked call counts:** for Pacow, the 60-min call is the real goal (the 30-min call is the first step). For the B2C clients, the 30-min call is the main booking.
- **Pacow booked calls = GHL calendars (Ema, 2026-12-03).** Count every appointment on any Pacow calendar whose name has "Free Growth" or "Growth Call" (today: Free Growth Call with Pacow Media `7NPxioFxJEtTGHdLoBzx`, Free Growth Call `Qsn57viBHccrK39K8CnN`, Free Growth Call with Viktorija `onANWvEUKrrzjBKeyIpf`, Growth Call with Viktorija's Team `YzudTE4sCW6gLMQZwaeX`, Growth Call with Pacow's Team `eEbrebdmfpTzjgqf8k7o`; re-list calendars every run in case names change). Pull with HighLevel `get-calendar-events` per calendar. Count by booking date (dateAdded), one per person per week, skip cancelled/invalid unless rebooked, skip tests. Map each booking to its ad with the contact's utmContent. Show who was staff-booked (contactdetails_page) vs self-booked (booking_widget), and list upcoming calls. The calendar beats the sheet and GHL booking tags for Pacow bookings (the sheet missed the new calendars from Nov 25).
- **Pacow goal: double booked calls per week first, ROI second (Ema, 2026-11-30).** Pacow just hired a closer who needs calls. For Pacow only, every Monday and Wednesday judges and ranks actions by **booked 30-min calls per week**, then ROI. Baseline = the average 30-min booked per week over the 4 full weeks before 2026-11-30 (work it out from the sheet on the first run, write it down, keep it fixed). **Baseline = 6.5 booked 30-min calls/week** (Nov 2-8: 5, Nov 9-15: 5, Nov 16-22: 10, Nov 23-29: 6; sheet, run of 2026-11-30). **Goal = 13/week.** Goal = 2x that baseline. Show "booked this week vs baseline vs goal" at the top of Pacow's block, and rank Pacow's steps by calls added per week. This doesn't loosen the rest: still no rash spend (no new image ad set just to force calls; Ema, 2026-11-27), still kill on the normal rules, still read only. ROI flag still shows.
- **Year boundary:** sheets are per year. In early January the T7 window can reach into last year's sheet. If so, say which days are missing.
- **Fallback targets:** if a target cell is blank, use the client's BEST MONTH from the script. Only then the generic fallback (CPC <$4, directional only for non-USD accounts).
- **CPM (Matt, 2026-10-22):** directional only. Never kill or scale on CPM: Meta charges more per impression because it finds buyers better. Use it to compare events or ads (Lead vs Schedule, static vs video). B2B: under $150-200 is fine (Pacow ~$80 is fine; Matt runs $150-160, others $200-300). B2C: over ~$100 is a warning. The old "CPM <$30" target is retired.

## The 3 levers: scale, new ads, kill (Ema, 2026-12-20). Overrides older trigger numbers below.

Three separate decisions. Never mix them.
1. **Scale (vertical, then horizontal).** Grow one ad set to its trigger, then open a new ad set.
   - **OLead (Lead event):** trigger = **6-10 leads/day from the ad set**. Under the trigger and CPL at the ad set's target → raise budget (+20% every 2-3 days) until it reaches 6-10 leads/day. At 6-10 leads/day → leave it and launch a new ad set. Repeat.
   - **OSchedule (Schedule event):** same ladder, trigger = **3 booked calls/day from the ad set**. Count a booking on the **day the person chose the slot** (appointment dateAdded), never the day of the call. Under 3/day and cost per booking at target → +20% budget until 3/day. At 3/day → new ad set.
2. **New ads (ad fatigue).** For an ad set whose results are slowing and need recovering: add new ads to bring it back. Not a scaling move.
3. **Kill.** For ads that are simply out of KPI (cost per booking over target after 2x the target in spend, per the kill rules). Not tied to scaling or fatigue.

## Higher-budget clients: extra rules (Matt, group call 2026-12-23). Added on top of the 3 levers, never instead of them.

Apply to any client spending about **$5k+/month (~$150+/day)** on Meta, or scaling toward it (today: Pacow; check others every Wednesday). The scaling ladder and triggers above stay the same.
1. **New ads must grow with spend.** If the budget goes up 3-5x, the number of new ads launched per week goes up about 3-5x too. Spend up with the same old ads = frequency climbs = CPM climbs = cost per call climbs.
2. **Weekly creative drop.** Every scaling client gets new ads every week, mostly **videos** (not only statics), ready in the bank before they're needed. Flag any scaling account where all live ads are statics, or where nothing new launched in the last 7 days.
3. **Frequency ~3 (30 days) on cold = refresh signal.** Meta is reshowing the same ads; launch new ones (into the slowing ad set if under trigger, into a new ad set if at trigger).
4. **Decide on cost per booked call, per ad and per ad set, even on Lead campaigns.** Lead is only the signal we send Meta. CPL is a side metric.
5. **Over target on cost per call (7-day window):** cut that ad set's budget 20% → wait 2-3 days → still climbing: turn off the ad soaking up the spend, or (if the ad set is under trigger) add new ads. Never jump back to the starting budget in one go.
6. **Minimum before a new ad set: 3 pixel fires/day in the current one.** Under 3/day, everything new goes into the existing ad set. (Our Lead trigger to open a new ad set stays 6-10 leads/day; Schedule stays 3 bookings/day.)
7. **New ad set budget = at least 1x cost per result** (CPL €100 → €100/day), then +20% steps until it stops being profitable. Each ad set finds its own ceiling (one may hold $500/day, a small niche $200/day).
8. **One avatar/niche per ad set once it's proven.** Testing several callouts (tutoring, consultants, training companies) in one test ad set is fine. A winner gets its own ad set with 3-5 ads for that avatar.
9. **Seasonality: Q4 (Oct-Dec) CPMs are the year's highest, Q1 the cheapest for info/education.** In Q4 don't raise spend to force calls. Kill losers, build the ad bank, plan the launch, relaunch strong Jan 1.
10. **Per-ad call tracking (Hyros or GHL utm_content) is required above ~$5k/month.** No per-ad cost per call = no kill or scale call on that ad; say so.
11. **Event choice:** stay on Lead when Schedule's CPM/CPC is much higher (Pacow: ~50% higher). Revisit Schedule once budget is bigger.

## Core scaling rules (from the playbook)

1. **Fix the funnel before the ads.** "Great ads pouring into a leaky funnel still won't make you money." If anything upstream is broken, the action is a fix, not a budget increase.
2. **Judge on sales first, then cost per booked call. Never CPL.** "You'd rather have a $40 CPL and low cost per booking than $4 CPL." (Matt, 2026-10-15: CPL barely matters when most leads book.) We don't track cost per qualified call, so it's never used.
3. **Leave winners alone.** Untouched winning ads stay consistent. Find winners by checking **utm_content** in GHL for each booked call (webinars: the H AD ID on the form submission).
4. **Feed Meta good data.** Only fire the Lead event on qualified opt-ins. As a client scales, optimize for deeper events (qualified booked calls, applications, purchases).
5. **Budget down rule:** if numbers go south, cut 20%. Never drop back to the starting budget in one go.
6. **Ad bank:** a scaling client needs new ads built every 1-2 weeks, ready before they're needed. Never rush an ad because a campaign is tanking.
7. **Never "kill or keep" without branching.** Before recommending turning off a campaign, ad set or ad (or comparing two campaigns), walk ITS funnel stage by stage (CPM → CTR → LPCR → prequalified → survey taken → qualified → booked → show-up → close), side by side with the alternative, and find WHY it's underperforming. If the bottleneck is downstream or shared by both (survey step, show-up, close rate, tracking), the answer is: fix that bottleneck first, then re-judge the campaign on cost per booked call. Switching campaigns doesn't fix a leak that sits after the opt-in. A kill rule (e.g. 2-3x cost-per-booked target with no booked call) only applies once the funnel behind it is working.

## Scaling levels (conversion / lead funnels)

Set each client's level from booked calls per day (trailing 7 days).

**Level 1: under 3 booked calls/day**
- Setup: 1 campaign, 1 ad set, 5 ads. Start $100/day B2C, $250/day B2B.
- Raise budget **+20% every 2-3 days**, only when the ad set is out of learning AND cost per booked call is at target.
- **Refresh** when cost per booked call is **50%+ above normal over the trailing 3 days**: add 2-3 new ads from the winning pain point, in different formats. Not 10. One rough day is not a signal.
- Launch never worked (none of the 5 ads booking at a reasonable cost): don't wait for fatigue. New pain points and angles, then relaunch.
- Graduate to Level 2 at **3+ booked calls a day**.

**Level 2: 3-10 booked calls/day**
- Same campaign. Keep scaling the main ad set.
- Add a **testing ad set at $100-200/day** with 3-5 new ads. Never scale the testing ad set.
- Promote a test ad after **2-3 calls at or under target**: duplicate it into the scaling ad set, turn off the test copy, then turn off the testing ad set and launch a new one.
- Judge on cost first: 1 call at $90 vs a $200 target has earned its spot. 3 calls at $400 each hasn't.
- **ABO, not CBO.** Graduate to Level 3 at **10+ booked calls a day**.

**Level 3: 10+ booked calls/day**
- Diversify across several ABO ad sets, 1-3 winners each.
- Launch fresh sets of about 5 ads. New winners seed new ad sets.

## Funnel-specific scaling rules

**DM ads / Messenger funnel** (Skool "The DM Ad Funnel"; clients on it: PP since Oct 26, Class101 since Oct 30)
- Chain: spend → messages (conversations started) → response rate (**>25%**) → qualified (**20-25% of leads**) → booked → show → client.
- Sheet ("FB DM Ad Tracking Sheet - B2C"): Messages, Cost per Message (<$15, cutoff $30-40), 15-min and 60-min calls booked/taken with a Keyword column, clients, revenue. `scale_data.py` reads Messages as leads and skips the qualified step; its LPCR line (messages ÷ link clicks) is not a DM metric, ignore it. Response rate and qualified % aren't in the sheet: ask the setter or read the DMs.
- Review on a **7-day window**. Main number = **cost per booked call** (B2C $100-250, sheet target <$200, max $250, cutoff $500).
- Diagnose backwards (Skool): bad CTR → new creative; CPM above ~$70 → weak call-out, niche down; expensive messages → one ad eating spend or fatigue; bad show rate → reminders; no clients → lead quality or sales; weak ROAS → price or close rate.
- Benchmarks: cost per lead B2C direct **$10-25** (indirect $2-5); cost per booked call B2C **$100-250 (most ~$200)**; cost per client ~25% of program price; cash collected 2-3x spend, contracted 4-6x.
- Best under ~$100/day; over that, look at conversion ads.
- Each ad has its own keyword: bookings per ad come from the keyword (ad renamed daily with calls + clients), not GHL utm.
- Kill: an ad spends **2-3x the cost-per-call KPI** with no qualified call (e.g. $200 → $400-600). Kill sooner if every lead is clearly awful. Don't touch for the first 3 days.
- Green light to scale: running **3+ days**, at least **1 call booked**, and **20-25% of leads look qualified**. Then +20% every 2-3 days, in the morning. If things go south, drop 20%.
- New ads: winning pain → 5 new ads in a **new ad set** at $50-100/day. Never into the winning ad set.
- Follow-up check (direct offer): reply within 10-15 min, then 6h, 24h, 48h. No response = fix follow-up before the ads.

**IG follower / remix scaling**
- Find the pain point booking the cheapest calls. Build 5 new ads around it (new angles first, then new formats or awareness levels).
- Launch them in a **new ad set** at $50-100/day next to the winner. Never add ads into a winning ad set.

**Webinars / challenges** (clients on this funnel: CPP, USM)
- Ads run 5-10 days. Fill the tracking sheet daily before touching anything.
- Cost per registration good: raise budget **20-50% per day** (up to 100% if numbers are strong). Not good: kill weak ads, shift budget, add new ads.
- Fix checks after each webinar: landing page under 20% → fix the page. Show rate under 30% → fix reminders. Judge lead quality only after $3-5k spent and 50-100+ people live.
- Scale by frequency: monthly → every other week → weekly. Never put a specific date in ad copy.
- **Webinar creative rule (Skool, Ema 2026-10-16): HUGE variety, always.** At least 10 genuinely different ads (about 3 pain points × 2-3 creative styles), no near-duplicates. Under 20 registrations/day: 1 campaign, 1 ad set, 10-20 ads. Over 20/day: ABO ad sets by creative style or by pain point, 5-10 ads each, $100-200 each; duplicate winning ad sets with a small audience tweak. Bad cost per registration: kill weak ads, shift budget, add new ads ASAP. Starting budget $100/day B2C, $250 B2B. Goal 200-400 registered to get 50+ live.
- **This overrides Matt's "never add ads to the ad set" for webinar/registration campaigns.** Matt's rule applies to Lead and booking campaigns with a proven winner.
- Webinar volume outside ads: 20-100 invites/day (200 invites ≈ 30 live), reminder sequence with SMS, 72-hour replay, next-day DM to attendees and no-shows, VIP upsell (half-off paid consultation) on the thank-you page.

**"Hammer Them" retargeting (recommend once a client has steady leads)**
- Awareness objective, CBO, **$1/day per ad set** (5+ ad sets), max reach, frequency cap 1 per 5-7 days.
- Audience: leads, qualified leads, booked calls and attendees (last 30 days) + IG/FB engagers (last 30 days). Use existing organic posts.

## Diagnostic method (same as the reporting session)

Before any scaling call, run the backward decision tree:

1. Start at the bottom-line number (booked calls, new clients, ROI) and walk upstream one stage at a time: Call Taken → Call Booked → Qualified → Pre-Qualified → Lead → Link Clicks → Impressions/CPM.
2. Judge each stage against the sheet's Target/Max first, then the client's best month, then the generic fallback.
3. Context-adjust: B2B CPM/CPC runs higher than B2C. Judge against that client's ICP and history.
4. Find the **single most-upstream broken number**. Name independent problems separately.
5. If the ask was "scale X" but X has a broken upstream number, say so: "You asked to scale, but the real blocker is Y."

### Metric thresholds

**LPCR (Leads ÷ Link Clicks).** Goal 20%. ≥15% Good, 12-15% Borderline, <12% Bad.

**Single-threshold metrics** (below target = miss): CTR, SUP-% (show-up), Lead-to-Qualified, Closing Rate, ROI.

**Target/Max cost metrics:** below Target = Good, Target to ~1.3× Max = Borderline, beyond ~1.3× Max = Bad.

### Interpretive rules
1. CTR healthy + LPCR low → landing page/offer mismatch is the primary suspect, above CPM.
2. Real clicks + near-0 leads → top priority, always.
3. Real leads + 0 downstream movement → assume a disconnected post-lead pipeline first.
4. Pre-Qualified/Qualified 0/0 by design → "not tracked, skip evaluating" (Smarta Tutoring). Qualified > 0 with Pre-Qualified = 0 → funnel/process gap, not CRM.
5. Revenue lag: closing rate, cost per client and ROI lag spend by weeks. Flag it.
6. Small sample: 1-2 booked/taken/closed in the window → say so, don't treat as signal.

## ALWAYS walk backwards from ROI (every client, every run)

Run `python3 scripts/roi_backwards.py --as-of <today> <key>=<path> ...` on the same files as step 2. It treats ROI as a chain of multiplications and walks it **backwards, metric by metric, through every metric in the sheet**:

collected/contracted → deal size → close rate → show-up (60) → 30-min taken to 60-min booked → show-up (30) → booked rate → lead to qualified → LPCR → CTR → CPM

For each link it prints the actual, the baseline (sheet target, else playbook target, else the client's best month with 20+ leads; deal size and collection use the year-to-date average) and **"ROI x if fixed alone"**: how many times ROI would multiply if only that link hit its baseline. A link at zero is BROKEN. It also prints **DATA** notes when the sheet itself is inconsistent (more bookings than qualified leads, more 60-min bookings than 30-min calls taken, calls taken not entered).

How to use it:
- **Start every client write-up from ROI and go backwards.** The answer to "why is there no ROI" is the ranked list of leaks with their multipliers, not the first bad number at the top of the funnel.
- **Never judge a link the DATA notes say is broken.** Say the data is wrong and what to fix in the sheet, then rank the rest.
- **Use the right close rate.** For 2-step funnels (Pacow: 30-min then 60-min), close rate = clients ÷ 60-min calls taken. The sheet's "Call Closing Rate" divides by all calls and understates it.
- **Fixes multiply.** Two x1.5 fixes = x2.25. Show what fixing the top 2-3 together does to ROI.
- **Any decision about a campaign, ad set or budget gets checked against this chain** (e.g. a campaign with 30% higher CPM has to improve later links by more than 30% to pay off).
- UCA and MS: the walk needs a full month of data. Until then, use the scorecards.

## Track every bad number (never stop at the first one)

The backward decision tree finds the **root cause** (most-upstream broken number). That's still the first fix. But every run also **lists every BAD number in the chain**, all the way to ROI. Don't stop at cost per booked, bookings or show-up.

- Use the script's two scorecards: **T7** for the top of the funnel, **last full month** for the slower stages (show-up, call taken, close rate, cost per client, ROI lag the spend, so 7 days is too early to judge them).
- In each client write-up, add an **"All bad numbers"** line with every BAD from both scorecards, grouped: root cause first, then downstream symptoms, then independent problems.
- A downstream BAD that's caused by an upstream one (e.g. high cost per client because LPCR is bad) is still listed, marked "symptom of X".
- A downstream BAD that isn't caused upstream (e.g. close rate 5% while bookings are cheap) is its own issue and gets its own Issue → Solution → Tangible Action.
- Skip 60-min call metrics for clients with no 60-min bookings in the last 90 days (the script does this).
- Pre-Qualified/Qualified stays "not tracked, skip" for Smarta.

## ROI flag (every run, every client)

Targets from the sheets: **Collected ROI above 200%** and **Contracted ROI above 400%**.

- **🚩 ROI FLAG** when either is under target in the **last full month** or the **last 3 full months**. Show the year-to-date number for context.
- Show it in every client write-up and in the recap table, even when the verdict is already "Don't scale".
- **Revenue lag:** clients often pay weeks after the call. A weak last month with a healthy 3-month number = flag, but say "likely lag".
- **Zero revenue:** always flag it, no exceptions. Some sheets have revenue that was never entered, others are genuinely bad. Either way it gets the 🚩. Add "(check revenue is entered)" next to the flag, but never drop or soften the flag.
- **Scaling rule:** an ROI flag on the last 3 full months blocks a "Scale" verdict unless the shortfall is clearly revenue lag. Scaling spend into a funnel that doesn't pay back makes the loss bigger.

## Scale or no scale: 4 gates (all must pass)

The ROI walk says where money leaks. The gates say whether more budget would make more money. Check in this order and stop at the first NO.

| Gate | Question | Pass when | If NO |
|---|---|---|---|
| 1. Money back | Did ads pay back? | Collected ROI 200%+ and contracted 400%+ over the last 3 full months (clearly lag = note it, can pass) | ❌ Don't scale: more spend = bigger loss |
| 2. Can they close? | Do booked calls turn into clients? | Show-up and close rate at target on 5+ calls taken (last full month or 3 months; right close rate for 2-step funnels) | ❌ Don't scale: more calls get wasted. Fix show-up / sales first |
| 3. Cheap enough calls? | Is cost per booked call at target? | CPB at/under target over T7 AND T14 (3+ bookings each), and T3 not 50%+ above normal | ❌ Don't scale yet: the client can close, the ad/page side is the bottleneck. Fix top of funnel |
| 4. Ready in Meta | Can the ad set take more budget? | Out of learning, no budget change in 2-3 days, not 50%+ above normal CPB over T3 (that's a refresh) | Wait / refresh, then scale |

All 4 pass = ✅ Scale, with the next step for their level (+20% budget, testing ad set, promote ad X).
Gate 2 passing with gate 3 failing is the "they can close, we just need cheaper calls" case. Gate 3 passing with gate 2 failing is "we're sending calls they can't close": never scale that.
Non-call funnels (UCA, MS): gate 2 = purchase rate / trial to paid at target, gate 3 = cost per sign-up / paid sub at target.

## Lead-optimized campaigns: 3 checks (replace the 4 gates)

For any campaign **optimizing on the Lead event**, use these 3 checks instead of the 4 gates. Everything else (OSchedule, OCompleteRegistration, purchase, webinar, DM, non-call funnels) keeps the original 4 gates.
- How to tell: every run, check **every live campaign in every client's ad account** in Meta (ad set `optimization_goal` / `promoted_object`). A name starting with "OLead" (O = optimization event) is a hint, not proof. Never assume a fixed list. EdvancedLearning and Class101 are MCP-blocked: go by name and write "verify in Ads Manager".
- Still run the ROI backwards walk and show the ROI flag. They tell you what to fix. They don't block the verdict for these campaigns.

| Check | Question | Window | Pass when |
|---|---|---|---|
| 1. Volume | 10+ leads a day? | T7 and T14 | leads ÷ days ≥ 10 in both (report both) |
| 2. Calls | Booked calls AND calls taken? | T7 and T14 (last full month if the calls-taken lag flag is on) | both > 0 |
| 3. Closes | Any closes? | last 30 days | new clients > 0 |

Order:
1. **Check 1 fails:** is CPL under the sheet's Max (template $45; prequalified-Lead clients like Pacow: about $50)?
   - Yes: **the first scaling step is a small budget bump on the existing ad set (+20%, per the playbook)** to reach 10 leads a day. Then check 2 and 3 anyway, and list what fails as the next fix.
   - No: don't bump. Fix CPL first (page or ads, whichever the ROI walk ranks higher).
2. **Checks 2 or 3 fail (with check 1 passing):** don't scale. Fix that stage first (booking, show-up, sales, or the sheet if it's a data gap).
3. **All 3 pass: ✅ scale the campaign.**

**How to scale a Lead campaign:** add NEW ad sets with testing variety (different pain points, angles, formats, audiences), and **stop touching the first ad set**. The goal is many ad sets working at once (about 10), so one winner dropping doesn't take the account down with it. Never edit, add ads to, or rebudget the original winning ad set.

**Budget ceiling per ad set (Matt, 2026-10-22, mainly B2B / prequalified Lead):** a working Lead ad set gets raised **+20% every 2-3 days while CPM, frequency and cost per result stay flat**, up to about **€500/day** (at ~$50 per prequalified lead that's ~10 leads/day). Then launch a new ad set. Rough rule: one Lead ad set per ~€500/day of spend. If lead quality drops after a raise, go back to the last budget where quality was good and launch the new ad set from there. B2C with cheap leads hits 10 leads/day at a much lower budget, so the 10 leads/day trigger comes first. Example: Pacow's relaunched OLead ad set (4-5 prequalified leads/day at ~€50-60, €300/day) → +20% steps toward €500, new ad set after that.

**Optimization event tests (Matt, 2026-10-22):** judge Lead vs Subscribe vs Schedule on **booked calls and cost per call**, never CPL or CPM (a Schedule ad set can show $50-100 CPL and still win on cost per call). 7 calls vs 1 is a clear winner: kill the loser. Next test after Lead wins: duplicate the winning ad set with the Schedule event at the same budget. When cash is tight, run one test at a time, and new, clearly better ads come before an event test.

Output for these campaigns: swap the gates table for
```
| Check | Result |
|---|---|
| 1. 10+ leads/day | ✅/❌ T7 <x>/day · T14 <x>/day · CPL <y> vs max <z> |
| 2. Booked + taken | ✅/❌ <booked> booked / <taken> taken |
| 3. Closes | ✅/❌ <n> in 30 days |
```
then **✅ Scale: new ad set(s) with <test idea>** or **⬆️ Bump budget +20% (CPL under max), then fix <x>** or **❌ Don't scale: <check that failed>**.

## Clients with 2+ campaigns (per-campaign breakdown)

Any client with 2+ live campaigns in Meta (check every account, every Wednesday; Ema may also name them) gets a per-campaign split:
1. Meta: spend, impressions, link clicks per campaign for the window (ads_get_ad_entities, level adset or campaign, time_range).
2. GHL: contacts for the window (HighLevel search-contacts-advanced, dateAdded range, paginate with searchAfter).
3. Run `python3 scripts/campaign_split.py --from <date> --to <date> --meta "<utm_campaign>:<label>=<spend>,<impr>,<clicks>" ... <ghl files>`. It prints the chain per campaign side by side (CPM → CTR → LPCR → CPL → prequalified → qualified → booked → cost per booked).
4. Show-up, close and revenue usually aren't tagged per campaign in GHL: use the sheet's numbers for those and say "shared".
5. Each campaign gets its own one-line verdict (scale / hold / fix / cut) with the gate that decides it. A campaign with higher CPM has to beat the other on later links by more than that CPM gap.

| Client | Campaigns (label = utm_campaign in GHL) | GHL location |
|---|---|---|
| Pacow | OLead = `newmay2026`, OCompleteRegistration = `ocompleteregistration` (launched 2026-10-09) | `0qwvw0jdwrp2PHxMeBiF` |

## Client block format (reused inside Monday Block 2 and Wednesday scaling. Ema knows what every number means: no explanations)

Per client:
```
### <Client> · Level <n> · <x> booked/day
ROI: <last month> collected <c>% / contracted <k>% · 3 months <c>% / <k>% <🚩 or ok>

| Metric (backwards from ROI) | Actual | Baseline | ROI × | Fix |
|---|---|---|---|---|
(every row from roi_backwards.py, in order. "Fix" = one short action, only on rows × 1.05+ or BROKEN. DATA gaps as one row: "data gap: <what to fix in the sheet>")

Fix top 2-3 together: ROI <now> → <after>

| Gate | Result |
|---|---|
| 1. Money back | ✅/❌ <number> |
| 2. Can they close | ✅/❌ <show-up>, <close> |
| 3. Cheap calls | ✅/❌ CPB T7 <x> / T14 <y> (T3 <z>) vs <target> |
| 4. Ready in Meta | ✅/❌/not checked |

**✅ Scale: <next step>** or **❌ Don't scale: <gate that failed, in a few words>**
```
- Multi-campaign clients: add the campaign split table + one verdict line per campaign.
- No paragraphs, no "what this means" sections. Tables + one-line fixes + verdict.
- End the run with the recap table: client · verdict · failed gate · #1 ROI leak (× multiplier) · ROI flag.
- Chat only, never an artifact. Ema's writing rules: no em dashes, no buzzwords, specific numbers.
- **Write everything for Ema as if a toddler who knows ads is reading it (Ema, 2026-12-28).** Very short lines, one idea per line, plain words, numbered steps. Say what to do now first. No long tables when a list works. Same for PDFs.

## Client roster

| Key | Client | Meta Account | Sheet ID | Notes |
|---|---|---|---|---|
| pcw | Pacow Media | act_3720107534883410 | `1Rnf9ydutojWkWozdMgp6tXvZL8yGHZ-dzS1e36LUffU` | B2B. **Goal: 2x booked calls per week first, then ROI** (Ema, 2026-11-30). |
| pp | Personalized Prep | act_1747267276471518 | `17fseVTM39w18nAD3PvdSBIAh_kfqHB-qPBF0Z8fntYo` | **Messenger (DM ad) funnel** since late Oct 2026 (Ema, 2026-10-28). Judge with the DM Ad Funnel benchmarks below. Old sheet `1tNfePmCajYBhJRibCiVeUk4UJZPn1IXTnxW7X9k3W4Y` is retired. |
| c101 | Class101 | act_2980228195651210 | `1Ata7HhBeW5ci4FK8uMr4kToyQH7XcwCBUe7bXaZxhIU` | **Messenger (DM ad) funnel** since Oct 30, 2026 (Ema, 2026-11-02). Judge with the DM Ad Funnel benchmarks. Old sheet `1BDn5J24XwEhq6IagIqGZAOd6nO-J6QAGM5Xdc3ebDxk` is retired. Ads MCP blocked (rolling out). |
| nae | North Avenue Education | act_10100817269307566 | `1Z82ommJsxEn13PArnAGGu1Ki5H1OAvhVWnhze-DnDKI` | Only "OLead - NAE - 30+" (OLead – Membership) is ours. The SAT/ACT Webinar traffic campaign and Marketplace listing boosts (e.g. "2 Beds 1 Bath House") are NOT ours: leave them out of reviews, kill tables, spend totals and Airtable (Ema, 2026-11-18). |
| uca | UCA | act_1150974895696033 | `1L23VKg6j2MG5g7f8vq5XuF-LWgIMP7K9QMTulyDijw4` | **Low-ticket funnel** (no calls). Ads launched 2026-10-09. |
| ms | Much Smarter (MS, "TheGame") | act_1188526852804019 | `1xFKdhYqGNlY-R0NEnJYmSM8S25ra9kRQU_kY563YI6A` | **Subscription funnel** (free trial → paid sub, no calls). Ads launched 2026-10-08. |

**Added 2026-10-16 (live clients outside the original 10). Include them in every run.**

| Key | Client | Meta Account | Sheet ID | Notes |
|---|---|---|---|---|
| pocr | Pacow OCompleteRegistration | act_3720107534883410 | `1bkzfuqn968YoJXiY7GHTLNzCA8JFB2Ak7swifecJw9E` | Separate OCR sheet. The main Pacow sheet counts OLead only. |
| ips | IPS (Institute of Pediatric Sleep) | act_54671718 | `1gEF5m_tq_UkkBfkJDcnIN3bJK8b4n8lTig0FcTSXNZU` | Meta account is queryable. Launched about Oct 13. **CRM is ActiveCampaign, not GHL** (its GHL location is empty): bookings per ad come from Ema / AC. Nov 6: booked calls come from P3 Founder Image. |
| cna | CNA Training Institute | act_10150383113508216 | `11wgx68clelDJNlI3PlMNQNd-ZBGPiiml3wPBK5YbkNM` | **Lead form funnel.** Ads MCP blocked. Launched Oct 15. |
| tc | Tutoring Club Round Rock | act_1083923977552261 | `1E1dYj8DHjuyD7B1h6pVVMEiVAxdl-q735id5_15QzLE` | **Lead form funnel** (Meta instant form). Launched Oct 15. |
| cpp | College Prep Pro | act_1332534914680605 | `1cIt_lcLmhO0R9fcsM1ukLW2q2vLVrtgx506peZmLaIQ` | **Webinar funnel**: one tab per webinar, `scale_data.py` can't read it, read the tabs directly. Ads MCP blocked. |
| usm (STOPPED) | University of Santa Monica | act_785549255489263 | `18d8rUDZPAQ62sdszlK_J6gc1_wS0bqoYSOOpK9xB3yQ` | **Webinar funnel** (same rules as CPP): one tab per webinar, read the tabs directly, judge on cost per registration, show-up live, bookings from the webinar. Reporting sheet: https://docs.google.com/spreadsheets/d/18d8rUDZPAQ62sdszlK_J6gc1_wS0bqoYSOOpK9xB3yQ/edit?gid=212552964 (Ema, 2026-10-21). |
| gfm | GFM | act_3430858818430 | `1FH7z0E_IQ6x3civ9vV000tAx4DMuocld7o0KGU0SsNY` | Near-zero spend: ask Ema if still a client. |
| gaja | Gaja Collective | act_1095582199186919 | `1KxiVVZbHiX0ckZisPrS06_lrQ6LHBXl1_N3-IhO_FUk` | Added to every run (Ema, 2026-11-09). GHL location: "Gaja Collective". |
| lna | LNA Health Careers | act_1023951874630614 | `1VHEfEryyZ8gJIIrbvFG-WkmtVBc4Sq78olonTn352IQ` | Added to every run (Ema, 2026-11-25). Campaign "OLead - Manchester - Free Call" (launched Nov 19). GHL location `y1MqcXeCXZZbilWg5fWq` ("LNA Training Programs in New Hampshire"), America/New_York. Instant-form lead funnel. No client recap. |
| aa | AA | act_1051531133248395 | `1gc4vwwzMHKSteGkhZaFds3YBX3T92kkYMS8HKC8BUpQ` | Ascentia Academy (AUD, Australia/Sydney). Added to every run (Ema, 2026-11-25). GHL location `dwCSWIRIM6s4UBLxQWOM`. Campaign "oLead - Summer Holiday Program" (created Nov 25). No client recap. |

Every run also checks every other ad account in Meta for spend in the last 7 days and flags any spender not listed here.

**Offboarded (Ema, 2026-10-19, 2026-10-26 and 2026-11-09): Lingua Verna, College Zoom, Cyber6, Zinkerz, Core Medical (CMS), Englisher, EdvancedLearning, Smarta Tutoring. Never include them in any run, even if their ad accounts still spend. Don't list them in "Not shown" either.**

**USM: stopped (Ema, 2026-10-28). Don't run USM in Monday or Wednesday until Ema says it's back.**

**Gaja Collective: include in EVERY run (Ema, 2026-11-09).** See the roster row `gaja`.

**LNA Health Careers and AA: include in EVERY run (Ema, 2026-11-25).** See the roster rows `lna` and `aa`.

**Funnel types (Ema, 2026-10-26/28):** CNA and TC = lead form funnel. CPP = webinar funnel. PP and Class101 = Messenger (DM ad) funnel. MS = free trial app funnel. UCA = low-ticket funnel. The rest = free training / call funnel.

"Smarta Tutoring" (sma) and "Much Smarter" (ms, act_1188526852804019) are different companies. Never mix them up.

### Non-call funnels (UCA, MS)
These two have no booked calls, so the call-based rules (booked calls/day, cost per booked call, show-up, close rate) don't apply. Judge them on their own chain:
- **UCA (low-ticket):** CPM → CTR → LPCR → CPL → **new sign-ups** (purchases) → purchase rate (sheet target >70%) → cost per new client (target <$1,000, max $2,000) → **collected ROI** (target >2x).
- **MS (subscription):** CPM → CTR → LPCR → CPL → **free trial starts** → **paid subs** → cost per paid sub → **new MRR**. ROI = new MRR ÷ spend, flagged under 2x like collected ROI. The sheet has no targets beyond CTR yet: use the generic fallbacks and say so.
- **Level** for these = paid conversions per day (sign-ups or paid subs) instead of booked calls per day, same thresholds (under 3 / 3-10 / 10+).
- The script reads both layouts: sign-ups and paid subs count as "new", new MRR counts as collected revenue.

Before writing anything client-facing, check the client's offer (GrowthOS 90-day, Done for you, Coaching only, Course only) in "01. Clients → 00. Client Profiles (Claude)".

## Monday and Wednesday SOPs (manual triggers)

**Output flow, both days (Ema, 2026-10-21): one client at a time, steps 1 by 1.** Ema works through the output live (doing it herself or making VA tasks), so big blocks overwhelm her.
- Go client by client, in order of fastest money. One short top line with the order.
- Per client: one line of numbers + the verdict, then **numbered steps she can do right now** (one action per step, with the exact ad / ad set / budget). Then the ad bank as its own short step.
- Page / landing page fixes: one step only, "Page: separate task". No breakdown (she handles pages in a separate task).
- No big tables across all clients, no long recap sections. Keep every client block short. Monday's client recaps stay (Monday only).
- **After the checklist, both days: "Top 3 holding back ROI" per client** (Ema, 2026-10-21). Anything that blocks ROI, ours or the client's (show-up, sales, tracking, page, follow-up, offer). One short line each, biggest first.

**Before every Monday / Wednesday run: send the Pacow ad plan PDF first (Ema, 2026-12-27).** Plan source: `docs/pacow_plan/pacow_ads_plan.html`. Update section 1 ("Where we are") and the date with the fresh Meta + GHL numbers from the run, tick off steps that are done, re-render to `docs/pacow_plan/pacow_ads_plan.pdf` (Playwright `page.pdf`, A4), send it with SendUserFile, then start the reporting. Keep doing this until Ema says the plan is finished.

**Open reminder: Pacow callout (niche) test rescues (Ema, 2026-12-28).** At the start of EVERY new conversation or run, first line: remind Ema that the rescue ads for the callout/niche test still need to be made. Build them the way the Jan rescues were built (`downloads/pacow_jan/upcoming_scripts.md`, section 1): from scratch, in winning formats, matched to that ad set's test (callout changes, everything else stays like the 1st video ever), 2 videos + statics, CTA = "click below, watch the short video and book a call with me". Old winners as-is don't count. Keep reminding until Ema says they're done.

Ema types **"monday"** or **"wednesday"** (optionally + client names). Run the matching SOP on **all clients**. Source docs: "01. Funnel Reporting" (`1oyWcajslO508zTx_XVAvcOVGw4kgADIcRdZ-ySN5jsQ`) and "02. Media Buying" (`1vn4Gd-ye4jeFymHJrRuN1eTeQRBGasDI7nJvpKLiKT0`). If those docs change, follow the docs.

Read only, as always: findings and actions for Ema, never live changes.

**Leads and CPL come from GHL, never from Meta (Ema, 2026-11-02).** For every client on GHL, leads, CPL and bookings per ad set and per ad are counted from GHL contacts (utm_content → map each ad to its ad set with Meta's ad list). Meta's lead count is only used in the tracking recap. Never quote a Meta CPL as a result. Lesson: Pacow OLead #2 showed 35 leads at €20 in Meta, but GHL had 5 leads (€194 each) and 0 bookings: the opposite call.
**Never send a partial review.** The output waits until the sheets, Meta AND GHL are all in. If GHL is still running, wait. If it failed, say so before anything else and don't judge any ad set on Meta numbers.

**Data pull (both days, before anything else):**
1. All 10 workbooks + `scale_data.py` + `roi_backwards.py` (Data source steps 1-3). Always T7 and T14.
2. Meta, every account: ad set level (budget, optimization goal, learning status, last edit, frequency, leads) and ad level (spend, clicks, leads, frequency, status incl. "with issues"), last 7 days. An account flagged "unqueryable" can still answer: try it before giving up.
3. GHL, every client on GHL: contacts for the last 7 and 14 days, split by campaign and utm_content (ad), with tags for prequalified / qualified / booked. This gives leads and bookings per campaign and per ad. Clients without GHL (Core Medical uses its own CRM): say "bookings per ad not tracked".
   Save the raw GHL contact JSON per client (`<scratchpad>/ghl_<key>.json`) and Meta's ad list per client (`<scratchpad>/meta_<key>.json`: ad, adset, spend, meta_leads), then run `python3 -I scripts/ghl_by_adset.py --meta <meta file> --ghl <ghl file> --from <date> --to <date>`. It prints real leads, CPL, prequalified, bookings and sales per ad set and per ad from GHL, next to Meta's lead count (Meta ÷ GHL). Fix anything under UNMATCHED with `--map "<utm>=<meta ad>"`. Tag regexes default to Pacow's tags; override with `--tag b30=<regex>` for other clients. These are the numbers for every ad set / ad call.
4. Tracking check: Meta Lead count vs GHL opt-ins for the same campaign and dates. Find out what the Lead event should fire on before calling it broken.

### To-do list (END of every Monday AND Wednesday run, Ema 2026-10-26)
Always the last section. Same format both days:
```
Group 1: get to 10 leads a day (closest and fastest first)
1. <Client> · <x> leads/day · <cost per 30-min booking, or cost per lead / registration if no bookings>

* <action>
* <action>

Group 2: already at 10+ leads a day → now ROI
<n>. <Client> · <x> leads/day · <cost per lead vs goal>

* <action>

Group 3: no data / off
<n>. <Client> (<paused / sheet blank since X>)

* <action>
```
- Group 1 order: closest to 10 leads/day first, then fastest money. Leads/day = 7d roll (Meta when the sheet is empty, say so).
- Short bullets, one action each, exact ad / ad set / budget. Page work = "Page test: opt-ins <now>% → <goal>%".
- Carry over Ema's open items: when she pastes her last list, struck-through items are done (drop them), everything else that's still true comes back on the new list.
- Numbering runs across the 3 groups.

### MONDAY output (all eyes on all clients, and DEEP per client: Ema, 2026-11-02)
Ema's focus (2026-10-19): ROI is the headline, but she controls **30-min booked calls** and **leads per day**. Those two drive every signal.
- **30-min booked calls are the priority.** Show 60-min booked (Pacow) small, never as the main number: the client books those.
- **Leads per day per ad set, goal 10** (the Lead scaling trigger). Always show it.
- Only **7-day roll** and **14-day roll**, written "7d / 14d". No T3, no T7/T14 labels.
- **Signals:** 🟢 = cost per 30-min booking at/under target AND bookings coming in · 🟡 = bookings come in but cost over target, or leads under 10/day, or too new to judge · 🔴 = 0 bookings, clicks with no leads, or cost per booking over 1.3x max. Signal on the 7-day roll; say if 14d disagrees (improving / getting worse).
- **Leave out:** offboarded clients, clients off for 7+ days, out-of-roster accounts. Show a client turned off in the last 7 days (one line). One "Not shown" line at the end listing who was skipped.
- **DEEP, always (Ema, 2026-11-02): "SUPER specific for me to be able to make the campaigns work. Not surface level."** After the board, every live client gets a deep block:
  - The ladder with numbers at every step (spend → clicks → leads (GHL) → prequalified → booked → taken → clients → revenue), 7d and 14d, and where it breaks.
  - Per ad set and per ad from `ghl_by_adset.py`: spend, real leads, CPL, bookings, cost per booking, sales, Meta ÷ GHL. Name every ad: keep / kill candidate (with the rule and the spend vs the kill line) / too early.
  - The ROI walk's top leaks with multipliers.
  - Numbered steps with the exact ad set, ad name, budget and number, plus what to check after (which number, by when).
  - What we don't know yet and how to find out (who to ask, which tag or column).

Output, in this order:
1. **The board** (one table, every live client): client · signal · leads/day 7d / 14d · 30-min booked 7d / 14d · cost per 30-min booking 7d / 14d (target) · ROI 3 months collected (🚩 rules) · the one fix this week.
2. **CAPI / tracking recap** (every run, so Ema sees if it gets better): client · Meta leads 7d · sheet (or GHL) leads 7d · match % · last check · better / worse / same. Within 15% = ✅.
3. **Grouped action recap** (Ema's favourite): 🟢 Scale · ⬆️ Bump the budget · 🔴 Leads come in, nobody books · 🟡 Calls booked, people don't show or buy · 🔧 Page is broken · ⚪ No data · ⏳ Too new · Off (only if turned off in the last 7 days). Per client: **bold name**, one line of numbers, "Monday:" 1-2 actions, "Then:" next fix. Skip empty groups. End with **"Your Monday in order:"**.
4. **Client recaps** (drafts, never sent): format below. Ema likes them as they are.
5. **To-do list** (format above).

### WEDNESDAY output (thorough, includes scaling)
Per client:
1. **Tracking gate** line (from Monday, or re-checked).
2. **Kill table**, ad level, last 7 days: ad · spend · leads (GHL) · booked · cost per booking · sales · spend vs the 2x-CPB / 2-3x-CAC windows · verdict (KILL / keep / watch). Plus every ad "with issues" or rejected.
3. **Campaign split** for clients with 2+ live campaigns (`campaign_split.py`), one verdict line per campaign.
4. **Scale decision**:
   - Lead campaigns: the 3 Lead checks table (T7 and T14) → ✅ new ad set / ⬆️ +20% bump / ❌ fix X.
   - Other campaigns: the 4 gates table (client block format).
   - Either way, show the ROI line and ROI × of the top leak, so a scale call is always checked against the chain.
5. **Ad set table**: ad set · budget · leads/day T7 · frequency · learning · last edit · action (duplicate into new ad set / leave alone / bump / cut 20%).
6. **Ad bank: next ads to create (every live client, every Wednesday, Ema 2026-10-20).** The SOP says every client always has new ads ready, so this section is never skipped, even for clients that don't need new ads this week.
   - **Add new ads now? Yes / not yet / no**, with the one-line reason from the review (e.g. "yes: frequency 1.8, one ad carries everything" or "not yet: fix the page first, new ads won't help a 9% opt-in rate").
   - **Where they go:** new ad set (Lead/booking campaigns, about $50/day), same ad set (webinars under 20 registrations/day), or into the bank to launch later.
   - **Direction, not scripts:** the winner it builds on (sales → cost per booked call, say which), what stays locked (offer, winning pain), and 3-5 directions to explore (new angles, formats, awareness levels or pain points). Short and loose: Ema writes or briefs the actual ads.
   - Flag any new ads sitting inside a winning ad set (they starve).
7. **Airtable sync (every Wednesday, Ema 2026-11-11).** Keep the ad board ("Paid Ads 🚀", base `apprmTJjM1hGBQJAG`, table `tblKMxDFIz7lT7djE`) matching reality. Full rules, field IDs and allowed values: `docs/airtable_ad_board.md`. Uses the Meta + GHL data already pulled for the run.
   - Every ad that ran since the client's launch (or 2026-05-01) has exactly one card, all 9 fields filled (name, client, status, type, awareness, angle, pain, offer, hook). Hook = text ON the image or the first caption/script line; can't see it = "check hook (...)", never a guess.
   - Status: live = Testing · off and not a winner = Not Winners/Killed · in the Drive ad bank folder, never launched = In Bank.
   - **Winner:** best = 1+ sale at a cost per sale under the sheet's max cost per new client ($2,000). Otherwise cost per main booked call at/under the sheet's MAX (B2C call funnels: 30-min booked $300 · Pacow: 60-min booked €500 · DM funnels PP/Class101: $250). Bookings and sales per ad from GHL utm_content (DM funnels: the keyword). A live ad with only 1 booking stays Testing.
   - Class101, CNA, CPP: Meta blocked (and no GHL for CNA/CPP). Cards from Drive and sheets; Ema moves Winner/Killed herself.
   - **Output:** a short "Airtable changes" list per client (new cards, status moves with the number that decided it, hooks fixed). Write it to Airtable only after Ema says go. Never touch Big Idea / Doing It / Writing / Ready to Film / Editing cards unless that ad actually launched.

End of Wednesday:
- **Recap table**: client · verdict (scale / bump / hold / fix / kill) · why (check or gate) · #1 ROI leak (×) · ROI flag.
- **To-do list** (format above), ordered by Group 1 / 2 / 3.
- **No client recaps on Wednesday** (Ema, 2026-10-21). Client recaps are Monday only.

Wednesday rules from Ema (2026-10-21):
- **Kills that bring CPL or cost per booking down:** for every client, say which ads to turn off (and which ad sets to cut) to lower CPL or cost per 30-min booking, with the numbers. Check everything available: GHL bookings per ad, Meta spend/leads per ad, ad set CPL. Say what you checked.
- **Ad bank for ALL clients, always**, even when another bottleneck comes first. "Add now?" can be "not yet", but the directions are always written so the bank is ready.

### Client recaps (end of Monday AND Wednesday, drafts only)
Per client, for the client to read (they don't know what the numbers mean):
- **Good news** (2-3 bullets) and **Bad news** (2-3 bullets), with a little context in plain words ("only 4 of every 100 people who click sign up").
- **How to get ROI** (1-2 bullets).
- **Action items** (their side only).
- Then the roadmap reminder, with that client's roadmap link:

  There are other outstanding tasks in your roadmap, here: <roadmap link>

  Remember: you've invested in learning how to run these ads, and that starts with watching the course modules on time, before coaching, so you can apply it to your own ads.

Check the offer first (Client Profiles folder). Course reminder only for clients with course modules (GrowthOS 90-day / DWY). Done-for-you (Smarta): no course reminder. No client recap for Pacow (that's us), Gaja, LNA or AA (Ema, 2026-11-25). Every other live client gets a recap every Monday (Good news / Bad news included), even when the offer isn't in the CRM yet (Ema, 2026-10-26): write it for their funnel type and skip only the course reminder if the offer is unknown.

| Client | Offer | Roadmap |
|---|---|---|
| Personalized Prep | DWY | https://docs.google.com/spreadsheets/d/1ydOARWLGTq1ZpkSUPqq3mRG5mm5DxVDlPhT3Z-i32Sw/edit |
| Class101 | DWY | https://docs.google.com/spreadsheets/d/1xXsQNLAYVsjGMT5mk7EFN2ngHQo4NfvN-7T9xFTWPGM/edit |
| North Ave | DWY | https://docs.google.com/spreadsheets/d/1ogYZOegjmxZQyCgq4ZQWLbbwazq1rYtgaagC5fehwoc/edit |
| UCA | GrowthOS roadmap exists, no profile (confirm offer) | https://docs.google.com/spreadsheets/d/1qHAz-eOS9y7jefjKCFWYJGCo9vQktA-u1vQ2mQrTP4I/edit |
| Lingua Verna | check profile | https://docs.google.com/spreadsheets/d/1Nwze4rpdzfWFW_KOXhmcEueJRmxDsYkMSI_r8E_inrM/edit |
| College Zoom | check profile | https://docs.google.com/spreadsheets/d/1zWmTR6CijXJmfv9mrYda217tPpbrSjZaDN7kErKtAFA/edit |
| IPS | check profile | https://docs.google.com/spreadsheets/d/1GQObu2c0kDhj0dAaNzaJp7cNwAwsgwkOHAAwKxCcFgM/edit |
| CNA | check profile | https://docs.google.com/spreadsheets/d/1oi_ApDhRn7OFbukGIoBbku73frqF5ymaKo7ZjBFvUl8/edit |
| Tutoring Club | check profile | https://docs.google.com/spreadsheets/d/1JZjEpZI42J6LX6DbBk2Ajm-n3wL16lxyzWdZOgSAS84/edit |
| College Prep Pro | check profile | https://docs.google.com/spreadsheets/d/14S5nLypDLrC4RYz5D42a5BlytmW9UznGZw1SCAM-qyI/edit |
| USM | check profile | https://docs.google.com/spreadsheets/d/1rVRn_kQCHZgxWlzizK65J__B9vNaBfIZA8FqMfrtpmU/edit |
| Cyber6 | check profile | https://docs.google.com/spreadsheets/d/1VmF5uDnwHgbhmoUY0jKNA5UPPe8bekv6s0tDzuf3RVU/edit |
| GFM | check profile | https://docs.google.com/spreadsheets/d/1DIx09a-YiLHRfhZAaulD3kolRZ0XsNfizIEnosRnPwQ/edit |
| Much Smarter | unknown: ask Ema | none found |

### Learnings from the trial runs (apply every time)
- Sheets can lag or change between runs: re-download every run, never reuse old numbers, and say when numbers moved.
- Check which campaigns the sheet counts (Pacow's sheet = OLead only).
- Never assume a campaign list: read every account in Meta.
- New ads inside a winning ad set starve: always flag them.
- An account with ads off still gets a short block (since when, last ROI, fix before relaunch).
- A sheet full of zeros does not mean the ads are off. Check Meta spend before calling a client "off" (CZ, Oct 19: sheet blank since Oct 15, Meta still spending about $166/day). Script ELIGIBLE: NO + Meta spend = data gap, not off.
- GHL date ranges: use the client's local time zone, not UTC (USM, Oct 20: a UTC cutoff showed 6 registrations, the real Pacific-time day had 16). Count every contact with a Meta utm (meta, fb, ig), not one source only.
- Meta "required" follow-up calls (trend, benchmark, opportunity score) on an account with $0 spend return nothing: skip them.

### MONDAY: Funnel Review (diagnose, don't fix live)

**Block 1: Scan every account.** Read 5 numbers per client, last 7 and 14 days:
1. Cost per booked call vs target (Pacow: the 60-min call).
2. Leads add up: Meta Lead count vs GHL opt-ins for the same campaign and dates. First check what the Lead event should fire on (every opt-in or prequalified only) and compare against that. Within 15% = fine. Instant-form clients without GHL: compare Meta with the sheet.
3. Show rate vs target, per call type.
4. Closes and cash this week (clients, contracted, collected).
5. Sheet filled in up to yesterday (calls taken, clients, revenue). Missing = data gap, not red.

Mark 🟢 (all on target: flag "scale Wednesday", note which ad set works and its headroom), 🔴 (anything off: Block 2), or data gap (ask client/VA to fill it, judge next Monday).

**Block 2: Deep-dive red accounts only.**
1. Tracking first. Broken = that's the fix, log it, move on.
2. Walk the ladder: leads → bookings → shows → pitches → closes, number and % at each step.
3. Stop at the first big drop: leads, no bookings → page/VSL or speed to lead · bookings, no shows → SMS/email reminders + confirmation call · shows, no pitches → survey/call opening · pitches, no closes → sales (AI grader).
4. Assign it: VA brief or note to Viktorija (what's broken, the number, the fix).

**Block 3: Loose ends.**
1. Red accounts not reached → next Monday or hand clear ones to a VA.
2. Check last week's fixes actually shipped (look at the page, ad, automation).
3. Same leak in 2+ accounts = SOP gap: one template, rolled out everywhere.
4. Odd sheet data (numbers moving between months, revenue disappearing) → ask who changed it.

Rules: one leak per account per week. More than 4 red → worst 4, push the rest. A Lead campaign can be red Monday and still pass the 3 Lead checks Wednesday: then scale and fix the leak in parallel.

### WEDNESDAY: Media Buying + New Ads

Before: bookings per ad from GHL (utm_content on booked contacts). No GHL → ask the client, or judge on CPL only and say so.

**Block 1: Buying.**
- Tracking gate: use Monday's result. Broken → judge on GHL numbers, not Meta's.
- Kill (ad level, Matt's rule):
  1. Judge on **cost per booked call**. Spend at least **2x the cost-per-booked target** on the ad before judging (target $150 → $300).
  2. Over target at that spend → KILL.
  3. In target → keep it until **2-3x the CAC target** (cost per new client target, e.g. $1,500 → $3k) before killing it for no sales.
  4. CPL only matters if leads aren't booking (lead to booked weak). Then a fresh ad with high CPL and 0 bookings can go early.
  - Check every ad "with issues" or rejected. Before killing a whole campaign, walk its ladder next to the alternative (core rule 7).
- Scale, Lead campaigns: the 3 Lead checks (6-10 leads/day per ad set (Ema, 2026-12-20), booked + taken, 1+ close in 30 days), T7 and T14. All yes → new ad set with a new test, never touch the original, aim for about 10 ad sets. Check 1 no + CPL under max → +20% budget. CPL at/over max → no bump, fix CPL. Check 2 or 3 no → fix that step.
- **Inside an ad set that hit its trigger:** only kill losers. Never add new ads to it. New ads always go into a new ad set.
- **Trigger = optimization-event fires per day per ad set** (Ema, 2026-12-20, see "The 3 levers"): 6-10 leads/day for Lead, 3 booked calls/day for Schedule (counted by the day the slot was chosen). Over that → add ad sets. Same logic for every campaign type, only the number changes because Lead is a cheaper action.
- All ad sets: frequency over 1.5 on cold → new ad set, not more budget. Raise budget only if CPL stays flat. (Matt, 2026-10-22: on a long-running winner, 30-day frequency ~2 and 7-day ~1.5 is normal; people need to see several ads before they convert.)
- **Cost per result jumps on a long-running winner (Matt, 2026-10-22):** one or two bad days is not a signal. Check in order:
  1. CPM, frequency, CTR and landing page opt-in rate vs the last 7-30 days. All flat → it's not the ads. Wait 2-3 more days.
  2. Did a newer ad start soaking up the spend? If yes and it's still bad after 2-3 days → turn that ad off.
  3. Still bad → add about **3 of the best new ads into that same ad set** (not 10-15). This is the one exception to "never add ads to a winning ad set": the ad set is declining and already has the audience data.
  4. Still bad after another week → funnel test (VSL vs no VSL, see show-up below).
- **Q4 seasonality (Matt, 2026-10-22):** CPMs climb into Black Friday and the holidays (e-commerce dumps budget). Nov-Dec are usually slower for sales: focus on filling the pipeline (leads, free content) for January instead of forcing sales. Learn each client's own seasons from their history.

**Block 2: Create ads.**
1. Pick the winner: **most sales** → if not enough sales, **cheapest cost per booked call** (GHL utm_content). Say which one you used. Note format, angle, pain.
2. Lock format + offer + winning pain. Swap the angle only.
3. Winner + 5 new angles → 5 scripts (offer to write them).
4. New batch goes into a fresh test ad set at about $50/day. Never into the winning ad set (flag any new ads found inside a winner: they starve).
5. Log what went live (ad set, angles, date) for next Wednesday.

### Decision rules (both days)
- Success and kills: cost per booked call (judge after 2x its target in spend), then keep winners until 2-3x CAC before killing for no sales. CPL only matters when leads don't book. Kill on Wednesday only.
- New ads are built from: sales → cost per booked call.
- Default scale = new ad set. More budget only if CPL stays flat. Inside a triggered ad set: kill losers only, never add ads. Exception: a working Lead ad set can be raised +20% at a time up to ~€500/day before the new ad set (B2B / prequalified Lead, Matt 2026-10-22).
- **Show-up drop (Matt, 2026-10-22):** fix the ads first (cost per call), then test a VSL before the application in GHL as a **70/30 split** (70% to the page that works). Tag which page each contact came from and compare bookings, show-up and closes. The VSL adds friction, so cost per call may rise while show-up and close improve.
- **Close rate depends on the source (Matt, 2026-10-22):** cold direct-application ads ~10-12%, cold traffic in general ~20-30%, organic / YouTube / community ~50-60%, blended ~30-40%. Judge a client's close rate against the source of the calls, not one flat number.
- Ad set trigger = event fires per day: 6-10 leads for Lead, 3 booked calls for Schedule (by the day the slot was chosen). Same logic for both (Ema, 2026-12-20).
- Always T7 and T14 side by side (T7 better = improving). T3 only for sudden drops.
- **Treat the sheet as accurate first** (Ema, 2026-10-21). A blank or 0 is read as a real 0 (no shows, no sales). Don't call it a data gap or "not filled yet" unless Ema says the sheet is behind. Meta or GHL disagreeing with the sheet goes in the tracking recap, not as a reason to doubt the sheet.
