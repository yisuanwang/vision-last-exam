"""Offline comparison of the complete plate export log."""
import json
from pathlib import Path
import stat
import sys


def unique(pairs):
    obj=dict(pairs)
    if len(obj)!=len(pairs):
        raise ValueError('Duplicate key')
    return obj


def read(p):
    info=p.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_size>65536:
        raise ValueError('Regular file <=64 KiB required')
    ans=json.loads(p.read_bytes().decode('utf-8'),object_pairs_hook=unique)
    if type(ans) is not dict or set(ans)!={'windows'}:
        raise ValueError('Expected windows only')
    items=ans['windows']
    if type(items) is not list or len(items)!=13:
        raise ValueError('Expected 13 plates')
    for entry in items:
        if type(entry) is not list or len(entry)!=3 or any(type(v) is not int for v in entry):
            raise ValueError('Expected integer triples')
        start,at,size=entry
        if not 0<=start<=728:
            raise ValueError('Start outside the film')
        if (at,size)!=(0,0) and not (4<=size<=12 and 10<=at<=42-size):
            raise ValueError('Impossible missing block')
    return items


def grade(pred,truth):
    pairs=list(zip(pred,truth))
    return dict(reward=int(pred==truth),plates=len(pairs),
                exact_starts=sum(a[0]==b[0] for a,b in pairs),
                correct_detection=sum(bool(a[2])==bool(b[2]) for a,b in pairs),
                gap_fields_correct=sum(a[1:]==b[1:] for a,b in pairs),
                exact_triples=sum(a==b for a,b in pairs))


if __name__=='__main__':
    path,reward,report=map(Path,sys.argv[1:])
    truth=read(Path(__file__).with_name('gt.json'))
    try:
        result=grade(read(path),truth)
    except (ValueError,OSError,RecursionError,OverflowError) as e:
        result={'reward':0,'invalid':str(e)[:140]}
    report.write_text(json.dumps(result,allow_nan=False)+'\n')
    reward.write_text(str(result['reward'])+'\n')
