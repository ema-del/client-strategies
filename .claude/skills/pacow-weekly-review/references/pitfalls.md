# Mistakes already made once (don't repeat them)

## Data
- **Meta CPL is not real CPL.** Pacow OLead #2 showed 35 leads at €20 in Meta. GHL had 5 leads (€194 each) and 0 bookings. Always count leads from GHL utm_content.
- **Pulling Meta/GHL in the main chat floods it.** Use the helper agents and `extract_calls.py`.
- **UTC cutoffs miss leads.** USM, Oct 20: a UTC cutoff showed 6 registrations, the real Pacific day had 16. Use each client's time zone.
- **One utm source only undercounts.** Count meta, fb, ig, facebook, instagram.
- **A sheet full of zeros doesn't mean ads are off.** College Zoom, Oct 19: sheet blank since Oct 15, Meta still spending ~$166/day. Check Meta spend before calling a client "off".
- **Sheets lag and change between runs.** Re-download every run. Never reuse last week's numbers. Say when numbers moved.
- **Pacow's main sheet counts OLead only.** Mini-course has its own sheet. Don't mix them.
- **GHL booking tags can undercount.** Pacow, Nov 25: GHL had 5-6 tagged bookings in 14 days, the sheet had 11. Before killing an ad for "0 bookings", check the calendar.
- **Never assume a campaign list.** Read every live campaign in every account. Never decide "Lead campaign" from the name.
- **NAE:** only "OLead - NAE - 30+" is ours. Leave out the SAT/ACT webinar campaign and Marketplace boosts.
- **Much Smarter ≠ Smarta Tutoring.** Different companies. Smarta is offboarded.
- **Meta "required" follow-up calls** (trend, benchmark, opportunity score) on $0 accounts return nothing. Skip them.
- **Year boundary:** in early January the 7-day window can reach into last year's sheet. Say which days are missing.

## Judgment
- **Don't add a new ad set for a client doing 1 lead a day** (TC, Nov 25). New ad sets are for scaling a working ad set. At low volume, fix the ads/page in the existing one.
- **A format test keeps the same message, new visuals.** Same hook, same copy, same pain, only the design changes. Name them `p1<format>` (e.g. p1tweet, p1card, p1bubbles).
- **For a proven winner (Pacow "1st video ever", running a year), new versions keep its body.** Change the hook / awareness level, not the whole script.
- **Don't push image ads for Pacow when videos win.** Ema's call (Nov 27): more of the best video, not new image ads that burn cash.
- **"More calls ASAP" is usually a follow-up problem, not an ad problem.** Before more spend, list the prequalified leads who never booked and who's working them.
- **"Ready to Film" Airtable cards:** check them before recommending ads. A card can already exist (Pacow "breaking vika claude").
- **Calls taken = 0 with bookings > 0:** treat as real (0 shows). Only flag it if it's the first problem in the chain.
- **Never "kill or keep" without walking the funnel side by side.** Switching campaigns doesn't fix a leak after the opt-in.

## Process
- **Never send a partial review.** If GHL is still running, wait.
- **Side questions don't change the process.** If Ema asks a side question mid-run, answer it. Don't edit `CLAUDE.md` or the routine unless she asks.
- **New rule from Ema → `CLAUDE.md`, with "(Ema, <date>)".** Commit and push to the working branch.
- **When she says "find it in my Drive" and it isn't there, check Canva.** The Pacow ad bank statics live in the Canva design "Pacow  ads" (pages 41-50), not Drive.
- **Give exact things:** the page number, the ad name, the budget, the person's email. "Be specific" is the most common correction.
