#!/usr/bin/env python3
"""Exact 7-day and 14-day rolls from the reporting sheets (Monday board numbers).

Usage (run from the repo folder):
  python3 -I scripts/window.py <7d start> <end = yesterday> <14d start> pcw=<xlsx export path> nae=<path> ...
Example: python3 -I scripts/window.py 2026-11-22 2026-11-28 2026-11-15 pcw=/path/to/export.txt

Prints per client: spend, clicks, leads, prequalified, qualified, 30-min booked/taken, 60-min booked/taken,
new clients, revenue, LPCR, CPL, cost per 30-min booked, lead to booked, plus the daily rows.
"""
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
import scale_data as s  # noqa: E402

D = dt.date.fromisoformat
a7, b, a14 = D(sys.argv[1]), D(sys.argv[2]), D(sys.argv[3])
for arg in sys.argv[4:]:
    k, p = arg.split('=', 1)
    rows = s.daily_rows(s.load(p))
    print(f'===== {k}')
    for lab, a in [('7d', a7), ('14d', a14)]:
        x = s.agg([r for d, r in rows.items() if a <= d <= b])
        keep = ['spend', 'clicks', 'leads', 'pq', 'q', 'b30', 't30', 'b60', 't60', 'new', 'rev', 'LPCR', 'CPL',
                'cost_per_booked_30', 'lead_to_booked']
        print(f'  {lab}: ' + ' | '.join(f'{c}={x[c]:.2f}' if isinstance(x.get(c), float) else f'{c}={x.get(c)}' for c in keep))
    print('  daily spend/clicks/leads/b30/t30/b60/new: ' + '  '.join(
        f"{d.strftime('%m%d')}:{r['spend']:.0f}/{r['clicks']:.0f}/{r['leads']:.0f}/{r['b30']:.0f}/{r['t30']:.0f}/{r['b60']:.0f}/{r['new']:.0f}"
        for d, r in sorted(rows.items()) if a14 <= d <= b))
