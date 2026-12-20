#!/usr/bin/env python3
"""Check the size and SHA-256 of each private GitHub release asset without downloading it."""
from pathlib import Path
import argparse, collections, json, subprocess, sys
ROOT=Path(__file__).resolve().parent
REPO='moderncavemann/finwm'
TAG='market-v1'

def api(path):
    return json.loads(subprocess.check_output(['gh','api','repos/'+REPO+path],timeout=90))

def remote():
    repo=api('')
    if repo['full_name']!=REPO or repo['private'] is not True:
        raise ValueError('Repository identity or privacy check failed')
    tag=api('/releases/tags/'+TAG)
    if tag['tag_name']!=TAG:
        raise ValueError('Unexpected release tag')
    url='/releases/'+str(tag['id'])+'/assets?per_page=100&page='
    result={}
    for i in range(1,12):
        records=api(url+str(i))
        for a in records:
            result[a['name']]={k:a.get(k) for k in ('id','name','size','state','digest','created_at')}
        if len(records)<100:break
    return result

def matches(actual,want):
    return bool(actual and actual['state']=='uploaded' and actual['size']==want['bytes']
                and actual['digest']=='sha256:'+want['sha256'])

def evaluate(m,r):
    by_name={a['name']:a for a in m['assets']}
    good={n for n,a in by_name.items() if matches(r.get(n),a)}
    errors=[n for n in by_name if n in r and n not in good and r[n]['state']=='uploaded']
    done=collections.Counter(); total=collections.Counter(); size=0
    for f in m['files']:
        total[f['group']]+=1
        if set(f['assets'])<=good:
            done[f['group']]+=1
            size+=f['bytes']
    return dict(verified_assets=len(good),total_assets=len(by_name),verified_bytes=sum(by_name[n]['bytes'] for n in good),
            total_bytes=sum(a['bytes'] for a in by_name.values()),restorable_files=sum(done.values()),
            total_files=len(m['files']),restorable_file_bytes=size,groups={g:[done[g],total[g]] for g in sorted(total)},
            missing_or_unfinished=sorted(set(by_name)-good-set(errors)),digest_or_size_error=sorted(errors),
            extra=sorted(set(r)-set(by_name)),complete=len(good)==len(by_name) and bool(good))

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--json',action='store_true')
    args=cli.parse_args()
    m=json.loads((ROOT/'manifest.json').read_text())
    if (m['repo'],m['tag'])!=(REPO,TAG):raise ValueError('Manifest target mismatch')
    s=evaluate(m,remote())
    if args.json:print(json.dumps(s,indent=2))
    else:
        print('Verified %d / %d assets, %.3f / %.3f GB. Restorable files %d / %d.' % (
            s['verified_assets'],s['total_assets'],s['verified_bytes']/1e9,s['total_bytes']/1e9,
            s['restorable_files'],s['total_files']))
        for g,(n,t) in s['groups'].items(): print(f'{g:44} {n:4}/{t:<4}', 'ready' if n==t else 'pending')
        if s['digest_or_size_error']:print('MISMATCH',s['digest_or_size_error'])
        if s['extra']:print('Outside manifest',s['extra'])
    return 0 if s['complete'] else 1
if __name__=='__main__':sys.exit(main())
