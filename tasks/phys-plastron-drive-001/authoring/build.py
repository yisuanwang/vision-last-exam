"""Rebuild from the twelve pinned Phantom movies and the independent lab register."""
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
from xml.etree import ElementTree
from zipfile import ZipFile

import imageio_ffmpeg
import numpy as np


def labels(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == '8935189d0f9031af41e84ca0beae95276d886a69806743085014a2957ae1db5d'
    with ZipFile(path) as book:
        strings = [''.join(t.itertext()) for t in ElementTree.fromstring(book.read('xl/sharedStrings.xml'))]
        doc = ElementTree.fromstring(book.read('xl/worksheets/sheet1.xml'))
    out = {}
    for row in doc.findall('.//{*}row')[2:]:
        fields = [strings[int(c.findtext('{*}v'))] if c.get('t')=='s' else c.findtext('{*}v')
                  for c in row if c.findtext('{*}v')]
        date,name,_,pitch,freq = fields[:5]
        assert date=='20240517'
        out[name.strip(" '")+'.cine'] = (round(1e6*float(pitch)),int(freq))
    return out


def sequence(path,checksum):
    data=path.read_bytes()
    assert hashlib.sha256(data).hexdigest()==checksum
    assert struct.unpack_from('<iiHH',data,48)==(384,176,1,16)
    assert struct.unpack_from('<I',data,20)[0]>=121
    index=struct.unpack_from('<I',data,32)[0]
    for offset in struct.unpack_from('<121Q',data,index):
        assert struct.unpack_from('<II',data,offset)==(8,135168)
        image=np.frombuffer(data,dtype='<u2',offset=offset+8,count=384*176).reshape(176,384)[::-1]
        # Fixed field; rank-normalize each exposure without moving any sample.
        # Equal quartile populations remove framewise brightness and gain cues.
        field=image[16:160,112:368]
        ordering=np.argsort(field.ravel(),kind='stable')
        grey=np.empty(field.size,dtype=np.uint8)
        grey[ordering]=np.repeat([32,96,160,224],field.size//4)
        yield grey.reshape(field.shape)


def main(source,book,out):
    sources=json.loads(Path(__file__).with_name('sources.json').read_text())
    table=labels(book)
    files={p.name:p for p in source.rglob('*.cine') if p.name in sources}
    assert set(files)==set(sources)
    assigned=np.random.default_rng(0xd38631dfde003a7).permutation(sorted(sources)).tolist()
    log=[table[name] for name in np.random.default_rng(0x5fe6e112eabc896).permutation(sorted(sources))]
    assert len(set(log))==12
    (out/'assets').mkdir(parents=True,exist_ok=False)
    (out/'assets'/'register.json').write_text(json.dumps(log)+'\n')
    (out/'gt.json').write_text(json.dumps({'runs':[1+log.index(table[n]) for n in assigned]})+'\n')
    proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-nostdin','-v','error','-f','rawvideo',
        '-pix_fmt','gray','-video_size','256x144','-framerate','30','-i','pipe:0','-an','-map_metadata','-1',
        '-c:v','ffv1','-coder','1','-context','1','-pix_fmt','gray','-threads','2',str(out/'assets'/'waves.avi')],stdin=subprocess.PIPE)
    with proc.stdin as pipe:
        for name in assigned:
            for img in sequence(files[name],sources[name]):pipe.write(img.tobytes())
    if proc.wait():raise RuntimeError('Video encoding failed')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
