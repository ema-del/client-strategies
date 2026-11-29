#!/usr/bin/env python3
"""Pull every tool call + result out of a subagent transcript, so big Meta/GHL results never enter the main chat.
Usage: python3 -I scripts/extract_calls.py <subagent transcript .jsonl> <out calls.json>
Transcript path: ~/.claude/projects/<project folder>/<session id>/subagents/agent-<agentId>.jsonl
(the agentId is in the Agent tool result).
"""
import json,re,sys
SAVED=re.compile(r'Output has been saved to (\S+?\.txt)')
uses={};res={}
T=sys.argv[1]
for line in open(T):
    try: d=json.loads(line)
    except: continue
    m=d.get('message',{})
    c=m.get('content')
    if not isinstance(c,list): continue
    for b in c:
        if b.get('type')=='tool_use': uses[b['id']]=(b['name'],b.get('input',{}))
        elif b.get('type')=='tool_result':
            cc=b.get('content')
            if isinstance(cc,list): cc=''.join(x.get('text','') for x in cc if isinstance(x,dict))
            m2=SAVED.search(cc or '')
            if m2:  # big results are replaced by a pointer to a saved file: read the file instead
                try: cc=open(m2.group(1)).read()
                except Exception: pass
            res[b['tool_use_id']]=cc
out=[]
for k,(n,i) in uses.items():
    if k in res: out.append({'name':n,'input':i,'result':res[k]})
json.dump(out,open(sys.argv[2],'w'))
print(len(out))
for o in out: print(o['name'].split('__')[-1], o['input'].get('ad_account_id'), o['input'].get('level'), o['input'].get('time_range'), len(o['result']))
