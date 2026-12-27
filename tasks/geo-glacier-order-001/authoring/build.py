"""Make shuffled camera bursts. Only original time-lapse indices determine labels."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import cv2
import numpy as np


SOURCE = 'c79d319fda3f1702fc93ea695fcd70b5364116e4eccd479287b3c5fded60dfde'
STARTS = (33,40,47,52,57,62,67,72,77,89,95,105,110,115,125,153,158,179,185)


def main(src, out):
    assert sha256(src.read_bytes()).hexdigest()==SOURCE
    (out/'assets').mkdir(parents=True,exist_ok=False)
    camera = cv2.VideoCapture(str(src))
    bursts = []
    for frame in range(max(STARTS)+5):
        ok,image = camera.read()
        assert ok and image.shape[:2]==(1280,1920)
        if frame in STARTS:
            bursts.append([])
        if bursts and len(bursts[-1])<5:
            # No on-screen time label is anywhere near this fixed crop.
            bursts[-1].append(image[320:1024,80:1616].copy())
    camera.release()
    rng = np.random.default_rng(9407363)
    order = rng.permutation(len(STARTS))
    reverse = rng.integers(0,2,len(order))
    writer=cv2.VideoWriter(str(out/'assets'/'ice.avi'),cv2.VideoWriter_fourcc(*'MJPG'),5.,(1536,704))
    assert writer.isOpened()
    for j,k in enumerate(order):
        for image in bursts[k][::-1 if reverse[j] else 1]:
            writer.write(image)
    writer.release()
    key = {'chronology':(1+np.argsort(order)).tolist(),'reversed':reverse.tolist()}
    (out/'gt.json').write_text(json.dumps(key)+'\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
