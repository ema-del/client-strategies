# Data pull: exact calls, IDs and files

## Client IDs (copy of the roster in CLAUDE.md, plus GHL and time zones)
If `CLAUDE.md` changes, it wins. Update this table and `scripts/split_calls.py` (ACCT / LOC maps) to match.

| Key | Client | Meta account | GHL location | Time zone | Sheet ID | Funnel |
|---|---|---|---|---|---|---|
| pcw | Pacow Media (OLead) | 3720107534883410 | 0qwvw0jdwrp2PHxMeBiF | Europe/Madrid | 1Rnf9ydutojWkWozdMgp6tXvZL8yGHZ-dzS1e36LUffU | B2B call funnel (30-min then 60-min) |
| mini | Pacow Mini-Course | same as pcw | same as pcw | Europe/Madrid | 1pnisEwkxJuXlf3FLtB5ibLFxPXaf8seGKcc1t_Tj5k4 | Mini-course opt-in |
| pp | Personalized Prep | 1747267276471518 | ED1AmWov8r8nkMVd2j7d | America/Los_Angeles | 17fseVTM39w18nAD3PvdSBIAh_kfqHB-qPBF0Z8fntYo | DM (Messenger) |
| c101 | Class101 | 2980228195651210 (MCP blocked) | aHEltqJeunfokavH34Dp | America/Detroit | 1Ata7HhBeW5ci4FK8uMr4kToyQH7XcwCBUe7bXaZxhIU | DM (Messenger) |
| nae | North Avenue Education | 10100817269307566 | 5FdOp9F5Ykv0utafqtJw | America/Los_Angeles | 1Z82ommJsxEn13PArnAGGu1Ki5H1OAvhVWnhze-DnDKI | Call funnel. Only "OLead - NAE - 30+" is ours |
| uca | UCA | 1150974895696033 | none | America/Los_Angeles | 1L23VKg6j2MG5g7f8vq5XuF-LWgIMP7K9QMTulyDijw4 | Low-ticket |
| ms | Much Smarter | 1188526852804019 | BiXA05d3lZtOOKL4qz29 | America/New_York | 1xFKdhYqGNlY-R0NEnJYmSM8S25ra9kRQU_kY563YI6A | Free trial → paid sub |
| ips | IPS | 54671718 | none (ActiveCampaign) | ad account tz | 1gEF5m_tq_UkkBfkJDcnIN3bJK8b4n8lTig0FcTSXNZU | Call funnel |
| cna | CNA Training | 10150383113508216 (MCP blocked) | none | ad account tz | 11wgx68clelDJNlI3PlMNQNd-ZBGPiiml3wPBK5YbkNM | Lead form |
| tc | Tutoring Club Round Rock | 1083923977552261 | obAQOtXrmIZEg3fdnN0o | America/Chicago | 1E1dYj8DHjuyD7B1h6pVVMEiVAxdl-q735id5_15QzLE | Lead form |
| cpp | College Prep Pro | 1332534914680605 (MCP blocked) | none | n/a | 1cIt_lcLmhO0R9fcsM1ukLW2q2vLVrtgx506peZmLaIQ | Webinar (read tabs by hand) |
| gfm | GFM | 3430858818430 | none | n/a | 1FH7z0E_IQ6x3civ9vV000tAx4DMuocld7o0KGU0SsNY | Near-zero spend: ask Ema |
| gaja | Gaja Collective | 1095582199186919 | UAYJ0s7WOOyMnEyh7uEv | America/Los_Angeles | 1KxiVVZbHiX0ckZisPrS06_lrQ6LHBXl1_N3-IhO_FUk | Call funnel. No client recap |
| lna | LNA Health Careers | 1023951874630614 | y1MqcXeCXZZbilWg5fWq | America/New_York | 1VHEfEryyZ8gJIIrbvFG-WkmtVBc4Sq78olonTn352IQ | Instant form. No client recap |
| aa | AA (Ascentia Academy, AUD) | 1051531133248395 | dwCSWIRIM6s4UBLxQWOM | Australia/Sydney | 1gc4vwwzMHKSteGkhZaFds3YBX3T92kkYMS8HKC8BUpQ | Lead. No client recap |

USM is stopped. Offboarded clients (Lingua Verna, College Zoom, Cyber6, Zinkerz, CMS, Englisher, EdvancedLearning, Smarta) are never included.

## 1. Sheets (main session)
Google Drive `download_file_content`:
- `fileId` = Sheet ID
- `exportMimeType` = `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`

The result is too big for chat, so it's saved to a file. Note `key=<saved path>`. Never use `read_file_content` on the sheets (it returns structure only, no numbers). Never guess numbers.

## 2. Meta (helper agent, brief in subagent-briefs.md)
Every Meta call needs `client_conversation_id` (any 20-character alphanumeric string, reused for the whole run), `client_model`, and `advertiser_job: "report_measure_or_look_up"`.

1. `ads_get_ad_accounts` (limit 50): note `is_queryable` / `is_ads_mcp_enabled` for every roster account. Flag any non-roster account with spend in the last 7 days.
2. Per account, per window (7d and 14d), `ads_get_ad_entities`:
   - **Ad level:** `level: "ad"`, `time_range: "{\"since\":\"<S>\",\"until\":\"<END>\"}"`, fields `["name","id","adset_name","adset_id","campaign_name","effective_status","created_time","amount_spent","impressions","link_click","frequency","results","creative_id"]`, filtering `[{"field":"amount_spent","operator":"GREATER_THAN","value":["0"]}]`, `reporting_purpose: ["metric_lookup"]`, `include_additional_context: false`.
   - **Ad set level:** `level: "adset"`, same time_range, fields `["name","id","campaign_name","effective_status","daily_budget","optimization_goal","promoted_object","learning_stage_info","updated_time","created_time","amount_spent","frequency","results"]`, filtering `[{"field":"effective_status","operator":"IN","value":["ACTIVE","WITH_ISSUES"]}]`.
   - **Campaign level** (only to see objectives / how many live campaigns): fields `["name","objective","effective_status","amount_spent","results","created_time"]`.
3. Also ads "with issues" or rejected (`effective_status` WITH_ISSUES / DISAPPROVED).
4. Last budget changes: `ads_account_get_activity_logs` for accounts where you need "last edit".

The time_range strings must match `--w7` / `--w14` given to `split_calls.py` exactly, or the rows are skipped.

## 3. GHL (helper agent)
HighLevel `execute_operation`, `operationId: "search-contacts-advanced"`, `locationId: <location>`:
```
{"body": {"pageLimit": 100,
  "filters": [{"field": "dateAdded", "operator": "range",
               "value": {"gte": "<S14 local midnight as UTC ISO>", "lte": "<day after END local midnight as UTC ISO>"}}],
  "sort": [{"field": "dateAdded", "direction": "asc"}]}}
```
- Next page: add `"searchAfter": <the last contact's searchAfter value>`. Keep going until a page has fewer than 100 contacts.
- Convert local midnight to UTC per client time zone (Python `zoneinfo`). A UTC cutoff can miss a whole evening of leads.
- Count every contact with a Meta utm (meta, fb, ig, facebook, instagram), not one source only.
- Appointments for a contact: `get-appointments-for-contact`. Calendar events: `get-calendar-events`. Use these when Ema asks "did these people book anything".

## 4. Files you end up with
| File | From | Used by |
|---|---|---|
| `meta_<key>_7d.json`, `meta_<key>_14d.json` | split_calls.py | ghl_by_adset.py `--meta`, kill tables |
| `meta_adsets.json` | split_calls.py | ad set table (budget, learning, last edit, frequency) |
| `ghl_raw/<key>_p<n>.json` | split_calls.py | ghl_compact.py |
| `ghl_<key>.json` | ghl_compact.py | ghl_by_adset.py `--ghl` |

`ghl_compact.py` keeps only id, date, tags, source and utm fields (no names, emails or phones). New client: add its utm custom-field IDs to the `CF` map at the top of the script. Find them in one raw contact (`customFields[].id`) or in the location's custom fields.

## 5. GHL tag names that matter
- **Pacow:** `meta | prequalified`, `90d | not prequalified`, `connection call | booked` (30-min), `90d growth | decision booked` (60-min), `mini-course lead`, `90d growth | lead | nurtured: replied/stale/re-engaged`, `meta | disqualified lead`. The calendar "Free Growth Call with Pacow Media" (7NPxioFxJEtTGHdLoBzx) is not counted.
- **Other clients:** open `ghl_<key>.json` and list the tags (a `collections.Counter` over tags) before you pass `--tag` regexes.

## 6. Sheet layout (for reading by hand)
One tab per month ("Nov"). Row 1 = headers, row 2 = Targets, data from row 3. Column A = date. Pacow's main sheet counts OLead only. Mini-course has its own sheet. PP and Class101 use the DM layout (Messages as leads, 15/60-min calls with a Keyword column).
