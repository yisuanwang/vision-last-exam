"""Identify the lattice first, then fit the coherent optical carrier in that group."""
import json
from pathlib import Path
import sys

import cv2
import numpy as np


def observe(film):
    cap=cv2.VideoCapture(str(film))
    bursts=[]
    while True:
        ok,img=cap.read()
        if not ok:break
        bursts.append(img[:,:,1])
    cap.release()
    return np.stack(bursts).reshape(12,121,144,256)


def estimate(block,offset=0,average_first=False):
    image=block.mean(axis=0)
    profile=abs(np.fft.rfft(image,axis=1)).mean(axis=0)
    cycles=25+np.argmax(profile[25:58])
    trace=block[:,offset::4,offset::4].reshape(121,-1).astype('float64')
    trace-=trace.mean(axis=0)
    if average_first:trace=trace.mean(axis=1,keepdims=True)
    # Sum power across the field rather than adding out-of-phase amplitudes.
    # Evaluate the short-window periodogram via its temporal covariance.
    cov=np.einsum('ij,kj->ik',trace,trace)
    ac=np.array([np.trace(cov,offset=i) for i in range(len(cov))])
    power=2*np.fft.rfft(ac,n=4096).real-ac[0]
    f=np.fft.rfftfreq(4096,1/159091)/2
    idx=np.flatnonzero((f>5500)&(f<10150))
    return int(cycles),float(f[idx[np.argmax(power[idx])]])


def recover(register,measurements):
    ordered=sorted(range(len(register)),key=lambda j:(-register[j][0],register[j][1]))
    split=sum(row[0]==max(r[0] for r in register) for row in register)
    ids=sorted(range(len(measurements)),key=lambda j:measurements[j][0])
    if measurements[ids[split-1]][0]>=measurements[ids[split]][0]:
        raise ValueError('Unresolved pillar spacings')
    out=[0]*len(ids)
    for group,entries in [(ids[:split],ordered[:split]),(ids[split:],ordered[split:])]:
        ranked=sorted(group,key=lambda j:measurements[j][1])
        if len(set(measurements[j][1] for j in group))!=len(group):
            raise ValueError('Frequency order is unresolved')
        for j,k in zip(ranked,entries):out[j]=k+1
    return {'runs':out}


if __name__=='__main__':
    folder=Path(sys.argv[1]);registry=json.loads((folder/'register.json').read_text())
    features=[estimate(group) for group in observe(folder/'waves.avi')]
    (folder/'answer.json').write_text(json.dumps(recover(registry,features))+'\n')
