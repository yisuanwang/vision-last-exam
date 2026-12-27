An archive has 13 event plates of a spacecraft re-entry. They lost their timestamps, and a recording gap broke some of the exposures. Find the time span and any missing frames for every plate.

`/workspace/sky.avi` contains 780 frames from an observatory's published camera reconstruction, contrast-stretched and stored losslessly. Use decoded frame indices starting at 0, not wall time. The gaps were introduced only when making the plates for this exercise.

Each `/workspace/plate_01.png` through `/workspace/plate_13.png` was made as follows:

- Take a span of 52 consecutive video frames. Either use all of them, or omit one contiguous block of 4–12 frames, leaving at least 10 frames on each side. Different spans may overlap.
- A detector pixel is white if it reaches grey level 194 or above in **any** retained frame and is in the fixed sky strip `|3y − x − 58| ≤ 49`. Otherwise it is black. Pixel indices start at the top left, x right, y down.
- Keep the entire white pattern. Shift it by an integer number of pixels to centre it on a black 240 × 96 canvas and enlarge 4× by pixel replication. No rotation, reflection or lost white pixels.

Write `/workspace/answer.json` with the sole key `windows`: 13 triples `[first, offset, length]` in plate number order. `first` is the frame index at the start of the span. `offset` is the number of retained frames before the gap. `length` is the number omitted. Set both gap fields to 0 for an intact plate.

Use JSON arrays of integers only (no booleans, floats or strings), no duplicate keys, UTF-8, regular file up to 64 KiB. Only an exact match on all triples earns reward 1.
