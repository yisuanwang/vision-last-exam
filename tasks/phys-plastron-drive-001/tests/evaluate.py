"""One-to-one lab record mapping. Record-level counts are diagnostic only."""
import json
from pathlib import Path
import stat
import sys


def unique(pairs):
    obj=dict(pairs)
    if len(obj)!=len(pairs):
        raise ValueError('Duplicate key')
    return obj


def read(path):
    info=path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_size>65536:
        raise ValueError('Expected a regular file <= 64 KiB')
    data=json.loads(path.read_bytes().decode('utf-8'),object_pairs_hook=unique)
    if type(data) is not dict or set(data)!={'runs'}:
        raise ValueError('Use only runs')
    ids=data['runs']
    if type(ids) is not list or len(ids)!=12 or any(type(k) is not int for k in ids):
        raise ValueError('Twelve integers required')
    if sorted(ids)!=list(range(1,13)):
        raise ValueError('Not a permutation')
    return ids


if __name__=='__main__':
    answer,reward,report=map(Path,sys.argv[1:])
    truth=read(Path(__file__).with_name('gt.json'))
    records=json.loads(Path(__file__).with_name('instrument.json').read_text())
    try:
        guess=read(answer)
        pairs=[(records[i-1],records[j-1]) for i,j in zip(guess,truth)]
        result=dict(reward=int(guess==truth),runs=12,
                    correct_surfaces=sum(x[0]==y[0] for x,y in pairs),
                    correct_modulations=sum(x[1]==y[1] for x,y in pairs),
                    correct_pairs=sum(x==y for x,y in pairs))
    except (ValueError,OSError,OverflowError,RecursionError) as e:
        result={'reward':0,'error':str(e)[:160]}
    reward.write_text(str(result['reward'])+'\n')
    report.write_text(json.dumps(result,allow_nan=False)+'\n')
