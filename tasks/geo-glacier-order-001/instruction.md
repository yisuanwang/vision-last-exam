The field camera at a glacier lost the ordering of its image bursts. Reassemble the time-lapse and identify every burst played backwards.

`/workspace/ice.avi` contains 19 bursts of five frames each. Burst 1 comprises frames 0–4, burst 2 frames 5–9, and so on. Each burst contains five consecutive pictures in the original time-lapse, either forward or reversed. The bursts do not overlap. Gaps between pictures and between bursts can be very unequal. The 5 fps playback rate is for viewing only.

The camera looks across two glaciers. **The nearer, debris-streaked ice advances to the right** during this period. Its persistent surface features are in the lower half of the picture, above the stationary foreground. Clouds, snowfall, lighting and the distant ice need not follow the same trend.

Write `/workspace/answer.json` with exactly two unique keys:

- `chronology`: all burst IDs 1–19, once each, from earliest to latest.
- `reversed`: 19 integer flags in **input ID order**, not chronological order. Use 1 if the burst plays backwards, 0 if forward.

Both values must be arrays of JSON integers (not booleans, floats or strings). UTF-8, regular file up to 64 KiB. Both entire arrays must be correct for reward 1; otherwise 0.
