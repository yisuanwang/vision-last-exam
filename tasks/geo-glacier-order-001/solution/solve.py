"""Restore direction and order using displacements in the debris-covered ice."""
import json
from pathlib import Path
import sys

import cv2
import numpy as np


def read_features(root):
    cap = cv2.VideoCapture(str(root/'ice.avi'))
    features = []
    detector = cv2.SIFT_create(nfeatures=950,contrastThreshold=.018)
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        ice = cv2.cvtColor(frame[345:520,90:1300],cv2.COLOR_BGR2GRAY)
        keys, desc = detector.detectAndCompute(ice,None)
        features.append((np.array([p.pt for p in keys]),desc))
    cap.release()
    if len(features)!=95:
        raise ValueError('Incomplete film')
    return [features[i:i+5] for i in range(0,95,5)]


def displacements(a,b,ratio=.77):
    x,first = a
    y,second = b
    if first is None or second is None or len(second)<2:
        return []
    pairs = cv2.BFMatcher().knnMatch(first,second,k=2)
    delta = np.array([y[p.trainIdx]-x[p.queryIdx] for p,q in pairs if p.distance<ratio*q.distance])
    if not len(delta):
        return []
    dx,dy = delta.T
    # Near-ice features drift slightly uphill in image coordinates. Reject
    # stationary as well as transverse matches, symmetrically in time.
    mask = (abs(dx)>.6) & (abs(dx)<130) & (abs(dy+.15*dx)<3+.09*abs(dx))
    return dx[mask].tolist()


def reconstruct(groups,ratio=.77):
    orientations=[displacements(g[0],g[-1],ratio) for g in groups]
    if any(len(d)<15 or abs(np.median(d))<.75 for d in orientations):
        raise ValueError('Weak orientation signal')
    flags = [int(np.median(d)<0) for d in orientations]
    n=len(groups)
    before=[set() for _ in groups]
    margins={}
    for i in range(n):
        for j in range(i+1,n):
            votes = []
            for a,b in zip(groups[i],groups[j]):
                votes.extend(displacements(a,b,ratio))
            if len(votes)<15:
                continue
            forward = sum(d>0 for d in votes)
            if max(forward,len(votes)-forward)<.87*len(votes):
                continue
            a,b = (i,j) if forward>len(votes)/2 else (j,i)
            before[b].add(a)
            margins[a,b]=(len(votes),abs(float(np.median(votes))))
    order=[]
    left=set(range(n))
    while left:
        eligible=[i for i in left if not before[i] & left]
        if len(eligible)!=1:
            raise ValueError('Ambiguous or inconsistent visual ordering')
        left.remove(eligible[0]);order.append(eligible[0])
    links = [margins[i,j] for i,j in zip(order,order[1:])]
    print('Precedence edges:',len(margins),'weakest adjacent support:',min(a for a,b in links),
          'smallest median shift (px):',round(min(b for a,b in links),2),
          'fewest direction votes:',min(map(len,orientations)))
    return {'chronology':[i+1 for i in order],'reversed':flags}


if __name__=='__main__':
    folder=Path(sys.argv[1])
    cv2.setNumThreads(2)
    result=reconstruct(read_features(folder))
    (folder/'answer.json').write_text(json.dumps(result)+'\n')
