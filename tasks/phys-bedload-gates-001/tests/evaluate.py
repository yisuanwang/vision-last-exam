"""Strict offline crossing judgment. Distinguish time errors from wrong elevation."""
from decimal import Decimal, DecimalException
import json
from pathlib import Path
import stat
import sys


def unique(pairs):
    data=dict(pairs)
    if len(data)!=len(pairs):
        raise ValueError('Duplicate key')
    return data


def read(p):
    info=p.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_size>65536:
        raise ValueError('Regular file <=64 KiB required')
    data=json.loads(p.read_bytes().decode('utf-8'),parse_float=Decimal,parse_int=Decimal,
                    object_pairs_hook=unique)
    if type(data) is not dict or set(data)!={'events'}:
        raise ValueError('Expected events only')
    rows=data['events']
    if not isinstance(rows,list) or len(rows)!=23:
        raise ValueError('Expected 23 seeds')
    for row in rows:
        if not isinstance(row,list) or len(row)!=4:
            raise ValueError('Each row needs four crossings')
        for pair in row:
            if type(pair) is not list or len(pair)!=2:
                raise ValueError('Expected a pair')
            for v,limit in zip(pair,[619,99]):
                if type(v) is not Decimal or not v.is_finite() or not 0<=v<=limit:
                    raise ValueError('Invalid measurement')
    return rows


def grade(pred,gt):
    # Build exact interval endpoints on the small reference numbers. Do not
    # subtract and round a high-precision prediction before comparing.
    times=elevations=hits=seeds=0
    gate_hits=[0]*4
    for estimates,truth in zip(pred,gt):
        good=0
        for j,((t,y),(at,level)) in enumerate(zip(estimates,truth)):
            dt=Decimal('0.40')
            within_t=at-dt<=t<=at+dt
            within_y=level-2<=y<=level+2
            times+=within_t
            elevations+=within_y
            match=within_t and within_y
            good+=match
            gate_hits[j]+=match
        hits+=good
        seeds+=int(good==4)
    return dict(reward=int(hits==92),timing_ok=times,elevation_ok=elevations,
                joint_ok=hits,crossings=92,complete_seeds=seeds,per_gate=gate_hits)


if __name__=='__main__':
    path,reward,report=map(Path,sys.argv[1:])
    gold=read(Path(__file__).with_name('gt.json'))
    try:
        result=grade(read(path),gold)
    except (ValueError,OSError,RecursionError,OverflowError,DecimalException) as e:
        result={'reward':0,'invalid':str(e)[:140]}
    report.write_text(json.dumps(result,allow_nan=False)+'\n')
    reward.write_text(str(result['reward'])+'\n')
