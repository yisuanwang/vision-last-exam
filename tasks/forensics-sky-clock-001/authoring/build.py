"""Build a digital archive-recovery test from a published astronomical movie."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import cv2
import numpy as np


SOURCE='5fbc3f02f27bb337ef5b37c0ec30414f31f777a0a0efb016473fcd0c7f473f6a'
# Start, first missing local frame, length. Digital editing labels, not
# assertions about errors or exposure times in the source observatory.
TRIALS=[(121,25,7),(213,23,6),(240,0,0),(280,19,5),(320,29,8),
        (349,0,0),(393,18,10),(411,16,9),(444,29,6),(482,0,0),
        (516,17,7),(665,12,7),(726,0,0)]


def build(source,out):
    assert sha256(source.read_bytes()).hexdigest()==SOURCE
    assets=out/'assets'
    assets.mkdir(parents=True,exist_ok=False)
    order=np.random.default_rng(9216171).permutation(len(TRIALS))
    tests=[TRIALS[k] for k in order]
    cap=cv2.VideoCapture(str(source))
    writer=cv2.VideoWriter(str(assets/'sky.avi'),cv2.VideoWriter_fourcc(*'FFV1'),25.,(1280,444),False)
    assert cap.isOpened() and writer.isOpened()
    plates=np.zeros((len(tests),444,1280),dtype=bool)
    y,x=np.indices(plates.shape[1:])
    ribbon=abs(3*y-x-58)<=49
    # A single global, monotone contrast curve. No position-dependent masking
    # of the movie. 153 in the original green channel maps to level 194.
    v=np.arange(256)
    lut=np.where(v<96,0,np.where(v<153,80+2*(v-96),194+(v-153)*61//102)).astype(np.uint8)
    for k in range(980):
        ok,image=cap.read()
        assert ok
        if k<200:
            continue
        g=image[140:584,:,1]
        writer.write(lut[g])
        for j,(first,drop,size) in enumerate(tests):
            dt=k-200-first
            if 0<=dt<52 and not drop<=dt<drop+size:
                plates[j] |= (g>=153)&ribbon
    cap.release()
    writer.release()
    for j,plate in enumerate(plates):
        rows,cols=np.where(plate)
        patch=plate[rows.min():rows.max()+1,cols.min():cols.max()+1]
        canvas=np.zeros((96,240),np.uint8)
        height,width=patch.shape
        a,b=(96-height)//2,(240-width)//2
        assert a>=0 and b>=0
        canvas[a:a+height,b:b+width]=patch*255
        result=cv2.resize(canvas,(960,384),interpolation=cv2.INTER_NEAREST)
        assert cv2.imwrite(str(assets/f'plate_{j+1:02d}.png'),result)
    (out/'gt.json').write_text(json.dumps({'windows':tests})+'\n')


if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
