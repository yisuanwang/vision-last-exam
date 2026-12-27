# Field evidence for plastron modulation

**Status:** private candidate. No claim about a frontier-model failure or human success rate. Design, implementation, diagnostics and notes are AI-assisted and require human review. Media attribution and terms are in `NOTICE`.

## Source and rebuild

Maxime Fauconnier, [Fast capillary waves on an underwater superhydrophobic surface](https://doi.org/10.5281/zenodo.14393997), CC BY 4.0. From `20240517.zip`, use exactly the 12 members in `sources.json`. Use the original adjacent `Metadata.xlsx`, Fig. 2 worksheet, date 20240517. The independent fields are the sample pillar spacing and the modulation of the applied drive. The task never asks for an absolute wave speed or an uncalibrated height.

Run `python3 -I /path/to/authoring/build.py <cine-directory> <Metadata.xlsx> <new-directory>` with NumPy and imageio-ffmpeg. Place the generated files from `assets/` in `environment/assets/`, `gt.json` in `tests/`, and an identical copy of `register.json` in `tests/instrument.json` for diagnostics. Keep the source recordings and workbook outside the task. `build.py` checks the exact digests, reads little-endian sensor words directly at the offsets of the original image headers, and reverses the bottom-up scan rows. The original recording rate reported by the Phantom reader is 159,091 frames per second. Cropping to rows 16–159 and columns 112–367 keeps the interior of the same imaging field. All runs retain the first 121 exposures. FFV1 is lossless after quartile mapping. The two permutations are independent. `sources.json` lists file checksums, not video order.

## Position and novelty

D01 Physical Sciences, III. Super-Decoding. The goal is to infer a hidden drive, not simply notice tiny motion. The shake-table task follows rigid motion; the polarimetric wave proposal asks for simultaneous height differences. Here the observable is a short-lived phase-varying brightness pattern across a fine stationary lattice. Several drives recur on both pitches. Separating surface and drive is essential: each spacing class has six different records, so recognizing the surface alone leaves `6! × 6!` possible assignments. The uniform permutation baseline is `1/12!`.

## Solvability Reason

Every 121-frame block preserves both the spacing of the static pillars and a transient optical response across the air film. A spatial spectrum of the mean image separates the two pitches; add local temporal **powers**, not signed pixel amplitudes, in the optical second-harmonic band. Within each pitch, ordering the resolved optical peaks uniquely matches the six different lab modulations in the supplied register, even though the finite bursts bias absolute frequency estimates. The ordering survived all four disjoint spatial subsamples tested; the smallest within-class separation among their estimates exceeded 250 Hz in modulation units.

## Controls and limitations

- The discarded first version left global brightness intact; a mean-brightness control identified all twelve after texture grouping. The final film has exactly 9,216 pixels at each of four levels in every one of 1,452 frames. This was checked after decoding. All histogram-only signals are constant.
- Using just the whole-image mean of absolute successive differences, plus the same surface grouping and rank step, gets 4/12. A valid no-image identity permutation earns 0.
- `solution/solve.py` reads only the delivered film and register. For each offset 0, 1, 2, 3, evaluate `estimate(block,offset)` for all blocks and call `recover`. Each set separately recovered every record. This is a consistency check, not an assertion that a time window of 121 samples has a Fourier-bin width of 250 Hz. The peak ordering is empirical; it is not guaranteed on arbitrary new substrates.
- Verify with `VLE_WORKSPACE_DIR="$W" bash solution/solve.sh` and `VLE_WORKSPACE_DIR="$W" VLE_LOG_DIR="$L" bash tests/test.sh` on a fresh copy of the assets. The report separates surface, modulation and joint recovery. Neither points nor counts are partial leaderboard credit.
