"""Exhaustive time registration by spatial support, not intensity totals."""
from pathlib import Path
import sys
import json
from collections import defaultdict

import cv2
import numpy as np


def shape(points):
    y,x = points.T
    return tuple(sorted(((y-y.min())*1280+(x-x.min())).tolist()))


def footprints(path):
    cap = cv2.VideoCapture(str(path))
    # Visit only the recorder's active pixel rows in each column.
    c = np.arange(1280)
    rows = np.arange(-16,17)[:,None] + ((c+59)//3)
    cols = np.broadcast_to(c,rows.shape)
    inside = (rows>=0)&(rows<444)&(abs(3*rows-cols-58)<=49)
    rows,cols = rows[inside],cols[inside]
    shots = []
    while True:
        ok,frame=cap.read()
        if not ok:
            break
        hot = frame[rows,cols,1]>=194
        shots.append(set(zip(rows[hot].tolist(),cols[hot].tolist())))
    cap.release()
    coords = sorted(set.union(*shots))
    rank = {cell:i for i,cell in enumerate(coords)}
    packed = [sum(1<<rank[p] for p in shot) for shot in shots]
    return np.array(coords),packed


def histories(frames):
    width = 52
    for start in range(len(frames)-width+1):
        clip = frames[start:start+width]
        front,back = [0],[0]
        for i in range(width):
            front.append(front[-1] | clip[i])
            back.append(back[-1] | clip[-1-i])
        yield (start,0,0),front[-1]
        for missing in range(4,13):
            for at in range(10,width-missing-10+1):
                yield (start,at,missing),front[at] | back[width-at-missing]


def solve(folder):
    files=sorted(folder.glob('plate_*.png'))
    wanted=[]
    for f in files:
        mask=cv2.imread(str(f),0)[::4,::4]>0
        wanted.append(shape(np.argwhere(mask)))
    coords,frames=footprints(folder/'sky.avi')
    counts={len(k):0 for k in wanted}
    matches=defaultdict(list)
    tried=0
    for label,bits in histories(frames):
        tried+=1
        size=bits.bit_count()
        if size not in counts:
            continue
        counts[size]+=1
        array=np.frombuffer(bits.to_bytes((len(coords)+7)//8,'little'),np.uint8)
        support=np.unpackbits(array,bitorder='little',count=len(coords)).astype(bool)
        signature=shape(coords[support])
        if signature in wanted:
            matches[signature].append(label)
    print('Total histories:',tried,'surviving by area alone:',[counts[len(s)] for s in wanted])
    print('Full spatial matches:', [len(matches[s]) for s in wanted])
    if not all(len(matches[s])==1 for s in wanted):
        raise ValueError('Ambiguous or missing match')
    return {'windows':[matches[key][0] for key in wanted]}


if __name__=='__main__':
    root=Path(sys.argv[1])
    (root/'answer.json').write_text(json.dumps(solve(root))+'\n')
