# Helper agent briefs (copy, fill the <...>, start in the background)

Why helper agents: one Meta account or one page of GHL contacts can be 300,000 characters. Pulled in the main chat, a few of them fill the context and the run dies halfway. The helpers make the calls, and you read their results from their transcript with `scripts/extract_calls.py` (it also follows the "Output has been saved to ..." pointers that big results get replaced with).

Start both with the Agent tool, `subagent_type: general-purpose`, `run_in_background: true`, in the same message.

---

## Meta brief

```
READ ONLY. Never change any budget, status, ad, ad set or campaign. Never run a next_action that needs confirmation.

Load the Meta tools first: ToolSearch "select:mcp__Meta_ads__ads_get_ad_accounts,mcp__Meta_ads__ads_get_ad_entities,mcp__Meta_ads__ads_get_field_context,mcp__Meta_ads__ads_account_get_activity_logs".
Use client_conversation_id "<20 random letters/digits>", client_model "<your model id>", advertiser_job "report_measure_or_look_up" on every call.

Windows (use these exact time_range strings, nothing else):
- 7d:  {"since":"<S7>","until":"<END>"}
- 14d: {"since":"<S14>","until":"<END>"}

1. ads_get_ad_accounts (limit 50). Report is_queryable / is_ads_mcp_enabled for each account below, and any OTHER account with spend in the last 7 days.
2. For each account below, for BOTH windows:
   a. level "ad", fields [name,id,adset_name,adset_id,campaign_name,effective_status,created_time,amount_spent,impressions,link_click,frequency,results,creative_id], filtering amount_spent GREATER_THAN 0, reporting_purpose ["metric_lookup"], include_additional_context false.
   b. level "adset", fields [name,id,campaign_name,effective_status,daily_budget,optimization_goal,promoted_object,learning_stage_info,updated_time,created_time,amount_spent,frequency,results], filtering effective_status IN [ACTIVE, WITH_ISSUES].
   c. level "campaign" (14d only), fields [name,objective,effective_status,amount_spent,results,created_time], filtering amount_spent GREATER_THAN 0.
3. For accounts with live ad sets: ads_account_get_activity_logs for the last 14 days, budget and status changes only.
Skip trend/benchmark/opportunity calls on accounts with $0 spend.

Accounts: pcw 3720107534883410, pp 1747267276471518, c101 2980228195651210, nae 10100817269307566, uca 1150974895696033, ms 1188526852804019, ips 54671718, cna 10150383113508216, tc 1083923977552261, cpp 1332534914680605, gfm 3430858818430, gaja 1095582199186919, lna 1023951874630614, aa 1051531133248395.
(Class101, CNA and CPP are usually MCP-blocked: try once, report it, move on.)

Final report (short, no raw dumps): per account: access status, 7d and 14d spend, live ad sets (name, daily budget, optimization goal / custom_event_type, learning status, last significant edit date, 7d frequency, 7d results), ads WITH_ISSUES or rejected, budget changes in the last 14 days, and any non-roster account spending.
```

---

## GHL brief

```
READ ONLY in GoHighLevel. Never create, update, delete, tag or move anything.
Load tools: ToolSearch "select:mcp__HighLevel__execute_operation,mcp__HighLevel__describe_operation,mcp__HighLevel__search_operations,mcp__HighLevel__list_locations".

For each location below, pull EVERY contact added in the window, using execute_operation operationId "search-contacts-advanced":
{"body":{"pageLimit":100,"filters":[{"field":"dateAdded","operator":"range","value":{"gte":"<from UTC>","lte":"<to UTC>"}}],"sort":[{"field":"dateAdded","direction":"asc"}]}}
Page with "searchAfter" (the last contact's searchAfter value) until a page returns fewer than 100 contacts.
Do NOT add a projection (the scripts need tags, attribution and customFields).
It's fine that results get saved to files: do not read them back, just keep paging.

Windows (local midnight to local midnight, converted to UTC):
<key> <locationId> <tz>: gte <...>, lte <...>
pcw 0qwvw0jdwrp2PHxMeBiF Europe/Madrid
pp ED1AmWov8r8nkMVd2j7d America/Los_Angeles
c101 aHEltqJeunfokavH34Dp America/Detroit
nae 5FdOp9F5Ykv0utafqtJw America/Los_Angeles
ms BiXA05d3lZtOOKL4qz29 America/New_York
tc obAQOtXrmIZEg3fdnN0o America/Chicago
gaja UAYJ0s7WOOyMnEyh7uEv America/Los_Angeles
lna y1MqcXeCXZZbilWg5fWq America/New_York
aa dwCSWIRIM6s4UBLxQWOM Australia/Sydney
(Window = <S14> 00:00 local to <END+1> 00:00 local.)

Final report (short): per location, number of pages and contacts pulled, and any call that failed. No contact data in the report.
```

---

## Lookup brief (when Ema asks "did these people book anything?")

```
READ ONLY in GHL, location <id>. For each email/phone below: search-contacts-advanced with "query": "<email>" (then phone if no match), then get-appointments-for-contact for every match (any calendar, any status). Check for duplicate contacts (same phone or full name). Report a table: email | contact id | appointments (calendar, date, status) or none | tags | pipeline stage. Then one line: how many booked anything. Say clearly if a lookup failed.
<list>
```
