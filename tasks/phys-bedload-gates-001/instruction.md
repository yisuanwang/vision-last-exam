A laboratory lost four optical gates' passage logs. Reconstruct them from a side view of glass beads moving right to left in a water flume.

`/workspace/flume.mp4` preserves all 620 consecutive camera frames, captured at 130 Hz and played at 26 fps. `/workspace/seeds.json` identifies 23 different large beads by `[frame, x, y]` at their initial observation. Frame and pixel indices start at zero. Pixel centres have integer coordinates, x rightward and y downward. Track the centre of each whole bead, not an internal reflection. Many other beads pass the same gates.

For each seed, recover its first leftward crossing of each vertical gate at x = 730, 520, 315 and 200 pixels, in that order. Interpolate linearly between adjacent centre positions to give both the fractional **frame number** and the **y coordinate** at the instant of crossing. Each selected bead is visible through the last gate.

Write `/workspace/answer.json` with the sole key `events`: an array of 23 rows in seed order. Each row contains four `[frame, y]` numeric pairs in gate order. Use finite JSON numbers in [0,619] for frame and [0,99] for y. UTF-8, no duplicate keys, regular file up to 64 KiB.

All 92 crossings must be correct: absolute errors at most 0.40 frame and 2.0 pixels in y, both inclusive, against expert-corrected track crossings rounded to the nearest 0.001. No partial reward.
