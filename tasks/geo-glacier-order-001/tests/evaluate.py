"""Both full arrays must match; pairwise agreement is only diagnostic."""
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
    if type(ans) is not dict or set(ans)!={'chronology','reversed'}:
        raise ValueError('Invalid fields')
    for row in ans.values():
        if type(row) is not list or len(row)!=19 or any(type(v) is not int for v in row):
            raise ValueError('Expected arrays of 19 integers')
    if sorted(ans['chronology'])!=list(range(1,20)) or not set(ans['reversed'])<={0,1}:
        raise ValueError('Invalid permutation or flag')
    return ans


def grade(pred,truth):
    chain=truth['chronology']
    rank={n:i for i,n in enumerate(pred['chronology'])}
    pair_hits=sum(rank[x]<rank[y] for i,x in enumerate(chain) for y in chain[i+1:])
    return dict(reward=int(pred==truth),
                exact_ranks=sum(i==rank[n] for i,n in enumerate(chain)),
                correct_directions=sum(a==b for a,b in zip(pred['reversed'],truth['reversed'])),
                pairs_in_order=pair_hits,total_pairs=171,bursts=19)


if __name__=='__main__':
    path,reward,report=map(Path,sys.argv[1:])
    truth=read(Path(__file__).with_name('gt.json'))
    try:
        result=grade(read(path),truth)
    except (ValueError,OSError,RecursionError,OverflowError) as e:
        result={'reward':0,'invalid':str(e)[:140]}
    report.write_text(json.dumps(result,allow_nan=False)+'\n')
    reward.write_text(str(result['reward'])+'\n')
