"""Inspect only finished v1.23 receipts; incomplete suites are never a release pass."""
from pathlib import Path
import hashlib, json, re
ROOT=Path(__file__).resolve().parent
VERSION='123'
BUILD_SHA='120dc96b039a2e3abc0028e26c1f8bc0750f240c6ac3f514c6bbbcd704d60328'

def browser_receipt(exit_text, log, expected):
    if exit_text is None:
        return 'pending',0
    if exit_text.strip()!='0' or log is None or re.search(r'^(Traceback \(most recent call last\):|AssertionError:|FAIL\b)',log,re.M):
        return 'failed',0
    count=sum(line.startswith('PASS') for line in log.splitlines())
    return ('passed',count) if expected>0 and count==expected else ('failed',0)

def battle_receipt(exit_text, log, baseline, expected):
    if exit_text is None:return 'pending',0,0
    if exit_text.strip()!='0' or log is None or log!=baseline:return 'failed',0,0
    try:
        rows=[json.loads(x) for x in log.splitlines()]
        if len(rows)!=expected or not all(x.get('phase','over')=='over' and x['blue']*x['red']==0 for x in rows):return 'failed',0,0
        return 'passed',len(rows),sum(x.get('checkpoints',0) for x in rows)
    except (ValueError, TypeError, KeyError):return 'failed',0,0

def inspect(root=ROOT):
    def read(name):
        p=root/name
        return p.read_text() if p.is_file() else None
    assert hashlib.sha256((root/'battletech-v123.html').read_bytes()).hexdigest()==BUILD_SHA
    scripts=re.search("scripts='([^']+)'",read('run_browser123.sh')).group(1).split()
    assert len(scripts)==len(set(scripts))==73
    browser={}
    for n in scripts:
        assert 'battletech-v123.html' in read(n+'.py'),n
        count=2 if n=='record_browser123' else 4 if n in ('layout_browser120','layout_browser121','mobile_browser122') else sum(x.startswith('PASS') for x in read(n+'-v119.txt').splitlines())
        status,passed=browser_receipt(read(n+'-v123.exit'),read(n+'-v123.txt'),count)
        browser[n]={'status':status,'scenarios':passed,'expected':count}
    battles={}
    names={n:(n+'-v112.txt',len(read(n+'-v112.txt').splitlines())) for n in ('simulate','roster27','checkpoint47','checkpoint65')}
    names['simulate_layout120']=('simulate_layout120-v121.txt',6)
    names.update({f'variant-{b}-{v}':(f'variant-{b}-{v}-v121.txt',1) for b in ('valley','woodland','alpine','badlands','snow','ash','scenic') for v in ('ridge','basin')})
    for n,(base,expected) in names.items():
        status,count,restores=battle_receipt(read(n+'-v123.exit'),read(n+'-v123.txt'),read(base),expected)
        battles[n]={'status':status,'completed':count,'restores':restores,'expected':expected}
    return {'build_sha256':BUILD_SHA,'browser':browser,'battles':battles,'summary':{'browser_passed':sum(x['status']=='passed' for x in browser.values()),'browser_failed':sum(x['status']=='failed' for x in browser.values()),'scenarios':sum(x['scenarios'] for x in browser.values()),'battles_completed':sum(x['completed'] for x in battles.values()),'battle_suites_failed':sum(x['status']=='failed' for x in battles.values()),'restorations':sum(x['restores'] for x in battles.values())}}

if __name__=='__main__':print(json.dumps(inspect(),indent=2))
