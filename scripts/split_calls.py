#!/usr/bin/env python3
"""Turn the calls.json from extract_calls.py into the files the review scripts read.

Usage:
  python3 -I scripts/split_calls.py <calls.json> <out_dir> --w7 2026-11-18:2026-11-24 --w14 2026-11-11:2026-11-24

Writes, in <out_dir>:
  meta_<key>_7d.json / meta_<key>_14d.json  ad-level rows (ad, adset, spend, impressions, clicks, frequency, meta_leads ...)
                                            -> pass to ghl_by_adset.py --meta
  meta_adsets.json                          ad-set level: budget, optimization goal, learning, last edit, freq, spend, results
  ghl_raw/<key>_p<n>.json                   raw GHL search-contacts-advanced pages -> pass ghl_raw to ghl_compact.py

Meta calls must be ads_get_ad_entities with time_range exactly {"since":..,"until":..} matching --w7 / --w14.
GHL calls must be execute_operation search-contacts-advanced with a locationId listed in LOC below.
"""
import argparse, collections, json, os

ACCT = {  # Meta ad account id -> roster key
    '3720107534883410': 'pcw', '1747267276471518': 'pp', '2980228195651210': 'c101',
    '10100817269307566': 'nae', '1150974895696033': 'uca', '1188526852804019': 'ms',
    '54671718': 'ips', '10150383113508216': 'cna', '1083923977552261': 'tc',
    '1332534914680605': 'cpp', '3430858818430': 'gfm', '1095582199186919': 'gaja',
    '1023951874630614': 'lna', '1051531133248395': 'aa',
}
LOC = {  # GHL location id -> roster key
    '0qwvw0jdwrp2PHxMeBiF': 'pcw', 'ED1AmWov8r8nkMVd2j7d': 'pp', 'aHEltqJeunfokavH34Dp': 'c101',
    '5FdOp9F5Ykv0utafqtJw': 'nae', 'BiXA05d3lZtOOKL4qz29': 'ms', 'obAQOtXrmIZEg3fdnN0o': 'tc',
    'UAYJ0s7WOOyMnEyh7uEv': 'gaja', 'y1MqcXeCXZZbilWg5fWq': 'lna', 'dwCSWIRIM6s4UBLxQWOM': 'aa',
}


def num(x):
    if x is None:
        return 0
    if isinstance(x, dict):
        if 'values' in x:
            try:
                return float(x['values'][0]['value'])
            except Exception:
                return 0
        try:
            return float(x.get('value'))
        except Exception:
            return 0
    try:
        return float(x)
    except Exception:
        return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('calls')
    ap.add_argument('out')
    ap.add_argument('--w7', required=True)
    ap.add_argument('--w14', required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    os.makedirs(os.path.join(a.out, 'ghl_raw'), exist_ok=True)
    win = {}
    for lab, w in (('7d', a.w7), ('14d', a.w14)):
        s, u = w.split(':')
        win[(s, u)] = lab
    calls = json.load(open(a.calls))
    adsets = {}
    pages = collections.Counter()
    for c in calls:
        name, i, res = c['name'], c.get('input', {}), c.get('result') or ''
        if name.endswith('ads_get_ad_entities'):
            k = ACCT.get(str(i.get('ad_account_id')))
            try:
                tr = json.loads(i.get('time_range') or '{}') if isinstance(i.get('time_range'), str) else (i.get('time_range') or {})
            except Exception:
                tr = {}
            w = win.get((tr.get('since'), tr.get('until')))
            if not k or not w:
                continue
            try:
                rows = json.loads(json.loads(res)['ad_entities'])
            except Exception as e:
                print('SKIP (unreadable result)', k, w, i.get('level'), e)
                continue
            if i.get('level') == 'ad':
                out = [{'ad': r.get('name'), 'ad_id': r.get('id'), 'adset': r.get('adset_name'), 'adset_id': r.get('adset_id'),
                        'campaign': r.get('campaign_name'), 'status': r.get('effective_status'), 'created': r.get('created_time'),
                        'spend': num(r.get('amount_spent')), 'impressions': int(num(r.get('impressions'))),
                        'clicks': int(num(r.get('link_click'))), 'frequency': round(num(r.get('frequency')), 3),
                        'meta_leads': int(num(r.get('results'))), 'result_type': (r.get('results') or {}).get('indicator'),
                        'creative_id': r.get('creative_id'), 'currency': (r.get('amount_spent') or {}).get('unit')} for r in rows]
                json.dump(out, open(os.path.join(a.out, f'meta_{k}_{w}.json'), 'w'), indent=1)
                print(f'meta {k} {w}: {len(out)} ads, spend {sum(o["spend"] for o in out):.2f}, meta results {sum(o["meta_leads"] for o in out)}')
            elif i.get('level') == 'adset':
                for r in rows:
                    s = adsets.setdefault(k, {}).setdefault(r['id'], {'name': r.get('name')})
                    for f in ['campaign_name', 'effective_status', 'daily_budget', 'optimization_goal', 'promoted_object',
                              'learning_stage_info', 'updated_time', 'created_time']:
                        if f in r:
                            s[f] = r[f]
                    s['freq_' + w] = round(num(r.get('frequency')), 2)
                    s['spend_' + w] = num(r.get('amount_spent'))
                    s['results_' + w] = int(num(r.get('results')))
        elif name.endswith('execute_operation') and i.get('operationId') == 'search-contacts-advanced':
            k = LOC.get(i.get('locationId'))
            if not k:
                continue
            try:
                d = json.loads(res)
            except Exception:
                print('SKIP (unreadable GHL page)', k)
                continue
            if not (d.get('data') or {}).get('contacts') and not d.get('contacts'):
                continue
            if 'data' not in d:
                d = {'data': d}
            pages[k] += 1
            json.dump(d, open(os.path.join(a.out, 'ghl_raw', f'{k}_p{pages[k]}.json'), 'w'))
    json.dump(adsets, open(os.path.join(a.out, 'meta_adsets.json'), 'w'), indent=1)
    print('ad sets:', {k: len(v) for k, v in adsets.items()})
    print('GHL pages:', dict(pages))


if __name__ == '__main__':
    main()
