"""Inspect only finished v1.26 receipts; incomplete suites are never a release pass."""
from pathlib import Path
import hashlib, json, re
ROOT=Path(__file__).resolve().parent
VERSION='127'
BUILD_SHA='75b316f28ca0546e88f6038a7ff393f0c5a173cf84bce2a5da8623d1c0fc8d6f'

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

def split_receipt(exit_text, log, baseline, seed=125, split_shots=2):
    if exit_text is None:
        return 'pending', None
    try:
        row=json.loads(log)
        expected=json.loads(baseline)
        fields={'seed','phase','round','blue','red','splitShots','shots','checkpoints'}
        if (exit_text.strip()!='0' or set(row)!=fields or row!=expected
            or any(type(row[k]) is not int or row[k]<0 for k in fields-{'phase'})
            or row['seed']!=seed or row['phase']!='over' or row['round']<1
            or row['blue']*row['red']!=0 or row['blue']+row['red']>3
            or row['splitShots']!=split_shots or row['shots']<split_shots or row['checkpoints']<1):
            return 'failed', None
        return 'passed', row
    except (ValueError, TypeError, KeyError):
        return 'failed', None

def tactical_receipt(exit_text,log,baseline):
    if exit_text is None:return 'pending',None
    try:
        row=json.loads(log);expected=json.loads(baseline)
        fields={'seed','phase','round','blue','red','shots','splitSalvos','splitShots','prompts','checkpoints'}
        if (exit_text.strip()!='0' or row!=expected or set(row)!=fields or row['seed']!=127 or row['phase']!='over'
            or any(type(row[k]) is not int or row[k]<0 for k in fields-{'phase'})
            or row['round']<1 or row['blue']*row['red']!=0 or row['blue']+row['red']>3
            or row['splitSalvos']<1 or row['splitShots']<2*row['splitSalvos'] or row['prompts']<2 or row['checkpoints']<1 or row['shots']<row['splitShots']):return 'failed',None
        return 'passed',row
    except (ValueError,TypeError,KeyError):return 'failed',None

def inspect(root=ROOT):
    def read(name):
        p=root/name
        return p.read_text() if p.is_file() else None
    assert hashlib.sha256((root/'battletech-v127.html').read_bytes()).hexdigest()==BUILD_SHA
    scripts=re.search("scripts='([^']+)'",read('run_browser127.sh')).group(1).split()
    assert len(scripts)==len(set(scripts))==77
    browser={}
    for n in scripts:
        assert 'battletech-v127.html' in read(n+'.py'),n
        count=4 if n=='split_browser126' else 2 if n in ('split_browser124','split_browser125','tactical_split_browser127') else sum(x.startswith('PASS') for x in read(n+'-v123.txt').splitlines())
        status,passed=browser_receipt(read(n+'-v127.exit'),read(n+'-v127.txt'),count)
        browser[n]={'status':status,'scenarios':passed,'expected':count}
    battles={}
    names={n:(n+'-v112.txt',len(read(n+'-v112.txt').splitlines())) for n in ('simulate','roster27','checkpoint47','checkpoint65')}
    names['simulate_layout120']=('simulate_layout120-v121.txt',6)
    names.update({f'variant-{b}-{v}':(f'variant-{b}-{v}-v121.txt',1) for b in ('valley','woodland','alpine','badlands','snow','ash','scenic') for v in ('ridge','basin')})
    for n,(base,expected) in names.items():
        status,count,restores=battle_receipt(read(n+'-v127.exit'),read(n+'-v127.txt'),read(base),expected)
        battles[n]={'status':status,'completed':count,'restores':restores,'expected':expected}
    split_status,split_result=split_receipt(read('simulate_split125-v127.exit'),read('simulate_split125-v127.txt'),read('split125-baseline.json'))
    new_status,new_result=split_receipt(read('simulate_split126-v127.exit'),read('simulate_split126-v127.txt'),read('split126-baseline.json'),126,3)
    replay={}
    for seed,shots in ((125,2),(126,3)):
        status,row=split_receipt(read(f'split{seed}-replay127.exit'),read(f'split{seed}-replay127.txt'),read(f'split{seed}-baseline.json'),seed,shots)
        if status=='passed' and (read(f'split{seed}-replay127-match.exit') or '').strip()!='0':status='failed'
        replay[str(seed)]={'status':status,'result':row}
    tactical={n:{'status':status,'result':row} for n in ('simulate_tactical127-v127','tactical127-replay127') for status,row in [tactical_receipt(read(n+'.exit'),read(n+'.txt'),read('tactical127-baseline.json'))]}
    return {'tactical_ai_battles':tactical,'split_three_target_battle':{'status':new_status,'result':new_result},'split_replays':replay,'split_battle':{'status':split_status,'result':split_result},'build_sha256':BUILD_SHA,'browser':browser,'battles':battles,'summary':{'browser_passed':sum(x['status']=='passed' for x in browser.values()),'browser_failed':sum(x['status']=='failed' for x in browser.values()),'scenarios':sum(x['scenarios'] for x in browser.values()),'battles_completed':sum(x['completed'] for x in battles.values()),'battle_suites_failed':sum(x['status']=='failed' for x in battles.values()),'restorations':sum(x['restores'] for x in battles.values())}}

if __name__=='__main__':print(json.dumps(inspect(),indent=2))
