# One-time setup (do this before the first run)

## 1. Where to run it
- Claude Code (web at claude.ai/code, desktop app or CLI) with the GitHub repo **`ema-del/client-strategies`** attached/cloned. The review only works inside this repo: `CLAUDE.md`, the scripts and this skill all live here.
- Work on the branch Ema gives you. Never push to `main` without her OK.
- Python 3 with `openpyxl`. The repo's SessionStart hook (`.claude/settings.json`) installs it. If it's missing: `pip install -q openpyxl`.

## 2. Connectors you need (all on your Claude account)
| Connector | What it's for | Access you need |
|---|---|---|
| **Google Drive** | Download every client's reporting sheet as xlsx; read the Pacow Playbook, SOP docs, client profiles, ad bank folders | Viewer on every Sheet ID in the `CLAUDE.md` roster + the "01. Clients" and "08. Templates & SOPs" folders |
| **Google Sheets** | Read webinar tabs (CPP) and single ranges | Same sheets |
| **Google Docs** | Read "01. Funnel Reporting" and "02. Media Buying" SOP docs, VA briefs | Viewer |
| **Meta Ads** | Ad sets, ads, spend, frequency, learning, budgets | Added to every client ad account in the roster (Business Manager). Class101 and CNA are MCP-blocked by Meta: "verify in Ads Manager" |
| **HighLevel (GHL)** | Contacts, tags, utm_content, appointments per client | Agency-level access that can read every location in the roster |
| **Airtable** | Wednesday ad board sync (base `apprmTJjM1hGBQJAG`, table `tblKMxDFIz7lT7djE`) | Editor (writes only after Ema says go) |
| **Canva** (optional) | Find ad bank creatives ("Pacow ads" design etc.) | Member of Pacow's Canva team |

Test each one before the first run:
- Drive: `search_files` for "Pacow Playbook (from Skool)".
- Meta: `ads_get_ad_accounts` (limit 50). Every roster account should show `is_queryable: true`.
- GHL: `list_locations`. You should see every location ID in `references/data-pull.md`.
- Airtable: `list_records_for_table` on the base/table above, max 3 records.

If one fails, ask Ema for access. Don't run a review with a connector missing: a review without GHL is a partial review, and partial reviews are never sent.

## 3. Permissions
`.claude/settings.json` already allows the tools. Never edit it to give yourself write access to anything.

## 4. Docs to skim once
- `CLAUDE.md` (the whole rulebook, ~530 lines). Read it fully before run 1.
- Google Drive: "Pacow Playbook (from Skool)" in 01. Clients (sections "Scaling & Optimizing", "Live Webinar / Challenge Funnel", "IG Follower Funnel / DM Ad Funnel", "Ads Foundations").
- Google Docs: "01. Funnel Reporting" (`1oyWcajslO508zTx_XVAvcOVGw4kgADIcRdZ-ySN5jsQ`) and "02. Media Buying" (`1vn4Gd-ye4jeFymHJrRuN1eTeQRBGasDI7nJvpKLiKT0`). If they disagree with `CLAUDE.md`, the docs win and you tell Ema.
- `docs/airtable_ad_board.md` (Wednesday Airtable rules).
- `docs/daily_report_routine_v18.md` (how the sheets get filled each morning, so you know what's automated vs manual).

## 5. Things you must never touch
- `scripts/get_token.py` and anything in `.secrets/`.
- Meta budgets, statuses, ads. Google Sheets cells. Landing pages. GHL contacts, tags, workflows, appointments.
- Offboarded clients (list in `CLAUDE.md`). Never include them, never list them.
