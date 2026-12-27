"""Rebuild in a new directory from the original LFR archive and tracking file."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

import cv2
import numpy as np
from scipy.io import loadmat


IMAGES = '6015e091b982474947ea5a37854ae06f1630e53f0b3fce57006531e48d2f6afa'
TRACKS = 'ea606c5d3142e856c90d9bdc9647841268bb304cc46f0b1b47b6786699c221ee'
START, STOP = 200, 820
GATES = (730, 520, 315, 200)


def select(path):
    data = loadmat(path, squeeze_me=True)['trackData']
    assert len(data) == 866
    positions = np.full((142, len(data), 2), np.nan)
    clearance = np.full(positions.shape[:2], np.nan)
    for k, frame in enumerate(data):
        for row in frame:
            if not np.isfinite(row[3]):
                continue
            ident = int(row[3])
            assert not np.isfinite(positions[ident,k,0])
            positions[ident,k] = row[:2] - 1  # MATLAB pixel centres to array indices
            others = frame[frame[:,3] != ident, :2]
            clearance[ident,k] = np.min(np.linalg.norm(others-row[:2],axis=1))
    trials = []
    for idx, (x,y) in enumerate(positions.transpose(0,2,1)):
        if not np.any(x > 870) or not np.any(x < 195):
            continue
        start, finish = np.argmax(x < 870), np.argmax(x < 190)
        if not (START <= start < finish < STOP - 2):
            continue
        if not np.all(clearance[idx,start:finish+2] > 17):
            continue
        records = []
        for gate in GATES:
            i = start + np.argmax(x[start:finish+1] <= gate)
            assert start < i <= finish and x[i] <= gate < x[i-1]
            if x[i-1]-x[i] < 2.8:
                break
            fraction = (x[i-1]-gate)/(x[i-1]-x[i])
            t = i-1-START+fraction
            height = y[i-1]*(1-fraction) + y[i]*fraction
            records.append([round(float(t),3), round(float(height),3)])
        if len(records)==4:
            trials.append(([int(start-START),round(float(x[start])),round(float(y[start]))],records))
    assert len(trials)==23
    order = np.random.default_rng(20456).permutation(len(trials))
    return [trials[i][0] for i in order], [trials[i][1] for i in order]


def main():
    p = argparse.ArgumentParser()
    for name in ['archive','tracks','output']:
        p.add_argument(name,type=Path)
    args = p.parse_args()
    assert sha256(args.archive.read_bytes()).hexdigest()==IMAGES
    assert sha256(args.tracks.read_bytes()).hexdigest()==TRACKS
    (args.output/'assets').mkdir(parents=True,exist_ok=False)
    seeds,events = select(args.tracks)
    (args.output/'assets'/'seeds.json').write_text(json.dumps(seeds)+'\n')
    (args.output/'gt.json').write_text(json.dumps({'events':events})+'\n')
    dest = args.output/'assets'/'flume.mp4'
    out = cv2.VideoWriter(str(dest),cv2.VideoWriter_fourcc(*'mp4v'),26.,(1018,100))
    assert out.isOpened()
    with ZipFile(args.archive) as files:
        for index in range(START,STOP):
            key = f'rotIma5et1p5mm41pcent{232000+index}.tif'
            im = cv2.imdecode(np.frombuffer(files.read(key),np.uint8),cv2.IMREAD_GRAYSCALE)
            assert im.shape==(100,1019)
            out.write(cv2.cvtColor(im[:,:1018],cv2.COLOR_GRAY2BGR))
    out.release()


if __name__=='__main__':
    main()
