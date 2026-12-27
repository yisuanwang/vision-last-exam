"""Track from the supplied seeds; never load annotations or source videos."""
import json
from pathlib import Path
import sys

import cv2
import numpy as np


GATES = [730,520,315,200]
RADIUS = 13


def track(frames, template, seed, inertia=True):
    first,x,y = seed
    prev = np.array([x,y],float)
    velocity = np.array([-6.,0.]) if inertia else np.zeros(2)
    answers = []
    dx,dy = 10,8
    y1,x1 = np.mgrid[-dy:dy+1,-dx:dx+1]
    for t in range(first+1,len(frames)):
        cx,cy = np.rint(prev+velocity).astype(int)
        cy = np.clip(cy, RADIUS+dy, frames.shape[1]-1-RADIUS-dy)
        roi = frames[t, cy-dy-RADIUS:cy+dy+RADIUS+1, cx-dx-RADIUS:cx+dx+RADIUS+1]
        scores = cv2.matchTemplate(roi,template,cv2.TM_CCOEFF_NORMED)
        peak = np.argmax(scores - .005*(x1*x1+y1*y1))
        i,j = np.unravel_index(peak,scores.shape)
        section = np.s_[max(0,i-1):i+2,max(0,j-1):j+2]
        w = np.exp(12*scores[section])
        pos = np.array([cx+np.average(x1[section],weights=w),cy+np.average(y1[section],weights=w)])
        line = GATES[len(answers)]
        if pos[0] <= line < prev[0]:
            a = (prev[0]-line)/(prev[0]-pos[0])
            answers.append([round(float(t-1+a),3),round(float(prev[1]+a*(pos[1]-prev[1])),3)])
            if len(answers)==len(GATES):
                break
        if inertia:
            velocity = .32*velocity + .68*(pos-prev)
        prev = pos
    return answers


def solve(root, inertia=True):
    seeds = json.loads((root/'seeds.json').read_text())
    cap = cv2.VideoCapture(str(root/'flume.mp4'))
    frames = []
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frames.append(cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY))
    cap.release()
    frames = np.stack(frames)
    r = RADIUS
    samples = [frames[t,y-r:y+r+1,x-r:x+r+1] for t,x,y in seeds]
    model = np.median(samples,axis=0).astype('uint8')
    return {'events':[track(frames,model,seed,inertia) for seed in seeds]}


if __name__=='__main__':
    folder = Path(sys.argv[1])
    (folder/'answer.json').write_text(json.dumps(solve(folder))+'\n')
