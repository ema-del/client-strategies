#!/usr/bin/env python3
"""Compact raw GHL contact pages into ghl_<key>.json for ghl_by_adset.py.
Usage: python3 -I scripts/ghl_compact.py <raw_dir> <out_dir>
<raw_dir> holds the raw search-contacts-advanced results, one file per page, named <key>_p1.json, <key>_p2.json ...
(each file = the tool result JSON, i.e. {"data": {"contacts": [...]}}).
Keeps id, dateAdded, tags, source, utm attribution and the client's utm custom fields (CF map below).
Drops names, emails and phones. Flags possible test contacts.
New client: add its custom-field ids to CF (get them from one raw contact: customFields[].id, and the
location's custom fields list in GHL).
"""
import json,sys,re,glob,os,collections
R=sys.argv[1]; OUT=sys.argv[2]
CF={
'lna':{'XbzfldnjSRuONPpNjK5Z':'utm_source','rpEBDV9pDcSn7AfV1W7Z':'utm_campaign','xwzBZRjNQXqnpzDNifKr':'utm_medium','loqep9YoTHUQWinaVmbd':'utm_content'},
'aa':{'FwKvGRchfGC26shkLn8R':'utm_campaign','OvZ9xUyLBPHwZwNIQX9Z':'utm_source','V4zWogiTG3RiHG5StvZ1':'utm_content','vJygVDnMS6wc21AD3ZIl':'utm_medium'},
'pcw':{'5UyghXB1i6Y8IJHD1ABx':'utm_campaign','BGlxD9dvNNUC6CPM1Jjo':'first_utm_campaign','Fd5VzDisBeRIJIb46Km3':'first_utm_source','TZKxU940zRmwqLVl0DRO':'utm_content','df7T9oSJEyVaVwcKDkmO':'utm_source','gWXLWeq6a8JlF5VLn3DJ':'utm_medium','oTvs6lY3Wy4AFhBPkSbg':'first_utm_medium'},
'nae':{'8jvERy1tyXoR4ummRKfM':'first_utm_campaign','AUyhPJDnBE4ezChbnc3Z':'first_utm_medium','PMoNEh58vKvysDKYTkxC':'utm_content','fWF19jCvlMB6TUN272DA':'utm_medium','mh1NKuyxV05oQU2T9Eiq':'utm_campaign','nWVt1pnS3hzR2GWPSFSa':'first_utm_source','ufPnAYmWgcfgmX87zmAh':'utm_source'},
'tc':{'2GDaM9iz020qnRdh7Wc4':'utm_content','XgcRYBOnjktxfUPF47CR':'first_utm_campaign','b1oAbZ05jQbNlkttifjh':'utm_source','kkFMHe8PkhY9xNCOk5jC':'utm_campaign','yzTmdOYxugpZ7W675N5O':'utm_medium'},
'gaja':{'6Qhiqy4K4rlRiYoAflLW':'utm_content','QfZ9mLpuaxvKKknUnRJd':'utm_medium','W0LWpilUAMFgWJMItyvy':'utm_source','vdYF0R71T4DeGknEK9Rj':'utm_campaign'},
'ms':{'6VzgWiVutytjwLPT2tiG':'utm_content','EIFcnwctQS7qXrOh7V3h':'first_utm_medium','bVeEdLb4YSqKLZQk1bLw':'utm_medium','bWcWtXk2XUD9r8gZb9IW':'first_utm_campaign','dtTh9ibf1SumL1GYhvUG':'utm_source','lyp5x8kdPh0qQUDxwZHI':'utm_campaign','rjX7KY50ujaKrCbZXwQh':'first_utm_source'},
}
def keepk(k):
    kl=k.lower()
    return ('utm' in kl or kl.startswith('ad') or 'campaign' in kl or 'source' in kl or 'medium' in kl) and kl!='mediumid'
TESTRX=re.compile(r'test|staff|pacow|demo|dummy|asdf',re.I)
keys=sorted(set(os.path.basename(f).split('_p')[0] for f in glob.glob(R+'/*_p*.json')))
for key in keys:
    out=[]; seen=set(); unk=collections.Counter(); flags=[]
    for f in sorted(glob.glob(f'{R}/{key}_p*.json')):
        for c in json.load(open(f))['data']['contacts']:
            if c['id'] in seen: continue
            seen.add(c['id'])
            m=CF.get(key,{})
            cfs=[]
            for x in c.get('customFields') or []:
                if x['id'] in m: cfs.append({'id':x['id'],'name':m[x['id']],'value':x.get('value')})
                else: unk[x['id']]+=1
            full=' '.join(filter(None,[c.get('firstName'),c.get('lastName'),c.get('email'),c.get('contactName'),c.get('companyName')]))
            fl=bool(TESTRX.search(full))
            fn=(c.get('firstName') or c.get('contactName') or '')
            rec={'id':c['id'],'dateAdded':c['dateAdded'],'tags':c.get('tags') or [],'source':c.get('source'),
                 'attributionSource':{k:v for k,v in (c.get('attributionSource') or {}).items() if keepk(k)},
                 'lastAttributionSource':{k:v for k,v in (c.get('lastAttributionSource') or {}).items() if keepk(k)},
                 'customFields':cfs,'firstInitial':fn[:1].upper(),'possibleTest':fl}
            if fl: flags.append((c['id'],rec['firstInitial'],TESTRX.search(full).group(0).lower()))
            out.append(rec)
    out.sort(key=lambda r:r['dateAdded'])
    json.dump(out,open(f'{OUT}/ghl_{key}.json','w'),indent=1)
    print(key,len(out),'unmapped customfield ids (dropped):',len(unk),'flags:',flags)
