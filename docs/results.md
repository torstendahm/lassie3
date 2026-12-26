# Results of the extended Lassie

## PhaseNet inside Lassie

The [comparison of the two programs](comparison.md) changes two things at once: Qseek has another
characteristic function (PhaseNet instead of STA/LTA and wave packets) *and*
another search (a refining octree with interpolation instead of a fixed grid).
`--lassie-cf phasenet` separates them by stacking PhaseNet's P and S
probabilities in Lassie's own grid search; `--lassie-cf combined` stacks them
together with Lassie's original functions. `src/lassie3/lassie_phasenet.py` is
an `IFC` subclass, one of Lassie's extension points, so Lassie itself stays
unmodified. PhaseNet runs as in the Qseek setup (weights `original`, zero-phase
2–30 Hz band-pass, 1500 samples overlap) with equal weights for P and S.
Everything else is the nine-station baseline.

`scripts/check_phasenet_timing.py` compares the stacked traces with the 177
held-out picks that `ssst-terms` made through separate code: median offset
0.000 s, 95 % within 0.02 s for both phases.

### How it is judged

- **Accuracy** against the 13 ISC events, as everywhere else.
- **False alarms** on a time-shifted day. `scripts/shift_stations.py` rolls
  each station's waveforms round the day by its own offset (up to 20 h), which
  keeps the noise and the single-station signals but destroys the coherence
  between stations. What a method still reports there is false. This matters
  because the catalog cannot say whether a detection outside its 13 events is
  real.
- **Thresholds.** Each Lassie setup is run once at a low threshold;
  `lassie3.redetect` then repeats Lassie's peak search on the saved image
  function at every level needed. Filtering the low-threshold catalog by
  strength is *not* equivalent: it gave 45 detections instead of 38 for the
  baseline. The repeated search returned exactly the detections of the
  four independent runs at higher thresholds it was checked against.
- **Weight of the combination.** PhaseNet is scaled by 22.9, the ratio of the
  two image functions' MADs, so that both have the same noise level. It was
  not tuned against the reference events.

### Detection

Thresholds that leave no detection on the shifted day:

| | detections | recovered ±1 / 5 s | weakest reference event / strongest false alarm |
|---|---:|---:|---:|
| Lassie, original | 19 | 9 / 10 | 0.95 |
| both original and PhaseNet, within 3 s, 30 MAD each | 37 | 13 / 13 | |
| Lassie, combined | 84 | 13 / 13 | 1.91 |
| Lassie, PhaseNet | 96 | 13 / 13 | 2.00 |
| Qseek | 99 | 13 / 13 | 2.23 |

At fixed settings, detections on the real day / on the shifted day:

| | 20 MAD | 30 MAD | 40 MAD | 60 MAD |
|---|---:|---:|---:|---:|
| Lassie, original | 80 / 19 | 38 / 1 | 21 / 1 | 5 / 0 |
| Lassie, PhaseNet | 307 / 583 | 146 / 45 | 108 / 5 | 74 / 0 |
| Lassie, combined | 236 / 275 | 110 / 15 | 77 / 0 | 46 / 0 |

Qseek at its default reports 1071 / 998, but its pick-supported detections
130 / 1. Most of its catalog is therefore noise, and the supported subset is
not.

PhaseNet gives Lassie about five times as many detections at no false alarm,
and all 13 reference events instead of 10. It needs a stricter threshold than
the 30 MAD used for the original functions: 40 MAD is the comparable operating
point.

### Location

Median errors against the ISC events at 40 MAD (Qseek: pick-supported):

| | recovered ±1 / 5 s | origin time | epicentre | depth | mean depth error | matched depths |
|---|---:|---:|---:|---:|---:|---|
| Lassie, original, 2 km | 10 / 11 | 0.373 s | 2.05 km | 2.20 km | 2.65 km | 2 km ×1, 12 km ×10 |
| Lassie, PhaseNet, 2 km | 13 / 13 | 0.193 s | 1.75 km | 0.20 km | 0.61 km | 8 km ×4, 10 km ×9 |
| Lassie, combined, 2 km | 13 / 13 | 0.193 s | 2.04 km | 0.20 km | 0.16 km | 10 km ×13 |
| Lassie, PhaseNet, 2 km, station terms | 11 / 13 | 0.265 s | 0.97 km | 1.80 km | 1.58 km | 8 km ×11, 10 km ×2 |
| Lassie, combined, 2 km, station terms | 11 / 13 | 0.267 s | 0.95 km | 1.80 km | 1.73 km | 8 km ×12, 10 km ×1 |
| Lassie, PhaseNet, 1 km | 13 / 13 | 0.084 s | 0.72 km | 0.20 km | 0.16 km | 10 km ×13 |
| Lassie, combined, 1 km | 13 / 13 | 0.080 s | 0.72 km | 0.20 km | 0.16 km | 10 km ×13 |
| Lassie, PhaseNet, 1 km, station terms | 13 / 13 | 0.086 s | 0.72 km | 0.20 km | 0.16 km | 10 km ×13 |
| Lassie, combined, 1 km, station terms | 13 / 13 | 0.086 s | 0.72 km | 0.20 km | 0.16 km | 10 km ×13 |
| Qseek | 13 / 13 | 0.063 s | 0.81 km | 0.10 km | 0.15 km | |
| Qseek, station terms | 13 / 13 | 0.009 s | 0.24 km | 0.10 km | 0.13 km | |

- **The depth failure came from the characteristic function.** On the same
  2 km grid, with the same stations and travel times, PhaseNet moves the
  matches from 2 and 12 km to 8 and 10 km. This answers the question the 1 km
  variant above left open.
- **With PhaseNet, the grid becomes the limit.** On the 1 km grid all 13
  events fall on one node, with and without station terms. The 0.72 km is thus
  mostly the distance from that node to the cluster and depends on where the
  grid happens to lie; it does not show that Lassie locates as well as Qseek.
- **Station terms need a finer search than Lassie's.** On the 1 km grid they
  raise the summed strength of the matched PhaseNet detections by 20 % but
  move none of them; on the 2 km grid they improve the epicentres and push
  most depths to the 8 km node. Qseek turns them into better locations, and so
  does Lassie with the refinement of the next section.
- **The combination has no advantage over PhaseNet alone.** Many reference
  events stand out more clearly (up to 4.6 times the strongest false alarm
  instead of 3.2), but the weakest does not, fewer events are detected at the
  same false alarm count, and on the 1 km grid the locations are the same.

These results rest on one day, 13 events of one cluster, one set of time
shifts and one weighting. Differences such as 96 against 99 detections mean
nothing; those between the original and the PhaseNet functions are far larger.
The false alarm runs used the 2 km grid and no station terms.

### Reproducing it

Needs `task all` and `task ssst` first. The script runs whatever is missing of
the runs above and of the next section, on the real and on the time-shifted
day, which takes roughly four hours in total on an Apple M2:

```sh
source .venv/bin/activate
bash scripts/run_methods.sh --dry-run          # only lists the commands
bash scripts/run_methods.sh
python scripts/compare_methods.py              # all tables
python scripts/plot_methods.py                 # figures; also with 1km or octree
```

An octree run is evaluated by the rule for choosing detections it was made
with, which is Lassie's own for all runs of `run_methods.sh`. To evaluate them
by the other rule (see "Events close together"), add `strongest`; the runs
themselves stay as they are. `lassie` does the opposite. The tables and the
octree figure name the rule:

```sh
python scripts/compare_methods.py strongest
python scripts/plot_methods.py octree strongest
```

For another day, prepare it with `lassie3 --day`, then give the same day to
`shift_stations.py` for the false alarm test, and to the other two scripts once
the runs are made. `run_methods.sh` covers the test day only. The tables list
the methods whose runs exist, on the real day and on the shifted one:

```sh
lassie3 --day 2024-03-21 prepare
python scripts/shift_stations.py 2024-03-21
# ... the runs of the day, with and without --results-dir results/shifted ...
python scripts/compare_methods.py 2024-03-21
python scripts/plot_methods.py octree 2024-03-21
```

Run the shifted day with the threshold of the real one (`run-lassie
--lassie-threshold`, the value is in the real run's log). On a day with many
earthquakes the shifts spread them over many more moments, which raises the
noise level. A threshold derived from it is too high, so that the octree
refines too little and false alarms are undercounted.

The shifts also separate the stations of every earthquake. Below a threshold of
2 each of them can become a false alarm of its own: of the 685 on 2020-12-22 at
a threshold of 1.4 (without station terms), at least 555 were the recording of a
clear earthquake at one station.

## Octree refinement

`--lassie-refine 250` gives Lassie the second half of Qseek's design, the
refining search, as an option (`src/lassie3/refine.py`). It is not a port of
Qseek's octree:

1. Lassie scans the volume on its fixed grid, unmodified. The characteristic
   functions it stacks are kept.
2. Wherever the scan rises above a third of the way from its median to the
   threshold, the stack is repeated for stretches of at most 2 s, first on the
   scan's nodes and then around the best ones (up to 64, those within 80 % of
   the strongest) at 1 km, 500 m and 250 m.
3. The maxima found replace the scan's. Lassie's own peak search then runs on
   the refined image function, with a threshold that still counts from the
   noise of the scan, so numbers with and without refinement are comparable.

The refinement uses exact Cake travel times. Lassie interpolates its own from
a table whose tolerance grows with the node spacing: on the 2 km grid it is
off by 0.04 s in the median and by up to 0.15 s, the same size as the station
terms (0.01 to 0.17 s).

### Checks

- Against a complete 250 m search of the whole volume (3.3 million nodes), for
  each of the three signals' 13 reference events and 40 random candidates: the
  octree reached at least 99.5 % of the true maximum in all 79 cases, and the
  exact maximum in 76, including all reference events.
- Travel times plus station terms agree with direct Cake calls to 0.7 ms.
- The scan of a run with refinement is identical to that of a run without.

### Results

Locations are median errors over the 13 ISC events at 30 MAD. False alarms are
counted on the time-shifted day (see "How it is judged" above); "contrast" is
the weakest reference event relative to the strongest false alarm.

| signal | station terms | search | detections at no false alarm | contrast | origin time | epicentre | depth |
|---|---|---|---:|---:|---:|---:|---:|
| original | – | 2 km | 19 | 0.95 | 0.395 s | 2.11 km | 2.20 km |
| original | – | octree | 20 | 0.95 | 0.315 s | 1.91 km | 2.00 km |
| original | yes | 2 km | 19 | 0.89 | 0.395 s | 1.98 km | 2.20 km |
| original | yes | octree | 19 | 0.91 | 0.233 s | 1.21 km | 1.70 km |
| PhaseNet | – | 2 km | 96 | 2.00 | 0.193 s | 1.75 km | 0.20 km |
| PhaseNet | – | 1 km | | | 0.084 s | 0.72 km | 0.20 km |
| PhaseNet | – | octree | 107 | 2.62 | 0.093 s | 0.72 km | 0.25 km |
| PhaseNet | yes | 2 km | 107 | 2.60 | 0.265 s | 0.97 km | 1.80 km |
| PhaseNet | yes | 1 km | | | 0.086 s | 0.72 km | 0.20 km |
| **PhaseNet** | **yes** | **octree** | **105** | **3.18** | **0.030 s** | **0.21 km** | **0.15 km** |
| combined | – | 2 km | 84 | 1.91 | 0.193 s | 2.04 km | 0.20 km |
| combined | – | octree | 90 | 2.16 | 0.084 s | 0.73 km | 0.25 km |
| combined | yes | 2 km | 81 | 2.09 | 0.267 s | 0.95 km | 1.80 km |
| combined | yes | octree | 91 | 2.54 | 0.029 s | 0.21 km | 0.15 km |
| Qseek | – | octree | 99 | 2.23 | 0.063 s | 0.81 km | 0.10 km |
| Qseek | yes | octree | 101 | 2.72 | 0.009 s | 0.24 km | 0.10 km |

- **With PhaseNet and station terms, Lassie locates as well as Qseek.** The two
  put each of the 13 events within 0.03 to 0.22 km of each other, although
  their searches are separate implementations.
- **Octree and station terms need each other.** Alone, the octree is no better
  than a 1 km grid, and the station terms move no event on the 1 km grid.
- **Events stand out more, but not more of them are found.** On the 2 km grid
  an event reaches about 78 % of its full PhaseNet strength, noise nearly all
  of it, so refining widens the gap between them. The number of detections at
  the same false alarm count hardly changes.
- **The original signals gain little.** They are so broad in time that the grid
  is not what limits them; three of the 13 events stay near the surface
  instead of 10 km depth.
- **The combination has no advantage over PhaseNet here either.** Its locations
  are the same and it finds fewer events.

With station terms, one event is 1.02 s from its catalog time and thus drops
out of the ±1 s count (Qseek: 0.99 s). It is one of the two from PRU instead
of WBNET, with an origin time rounded to the second.

A full day with PhaseNet, station terms and refinement took 7:45 minutes on an
Apple M2, 29 s of it for the refinement. Projected from one hour of data, a
fixed 1 km grid takes about 19 minutes and a fixed 250 m grid would take about
14 hours.

The limits stated above apply here too: one day, 13 events of one cluster and
one set of time shifts. In addition, the station terms were learned from WBNET
locations of the same cluster on other days, so part of the agreement with
WBNET is built in; that Lassie and Qseek agree with each other is not.

### A second day

2024-03-21 is a harder test, with 64 catalog events (63 from WBNET) down to
magnitude 0.0. Lassie (PhaseNet, octree, its own rule for choosing detections)
and Qseek ran with the settings of 2024-03-20 and with station terms learned
from the other days. The levels of 40
and 50 MAD were fixed before the runs. Errors are medians against the WBNET
events, and an event counts as found if it has a detection of its own within 2 s.

| | Lassie, 03-20 | Lassie, 03-21 | Qseek, 03-20 | Qseek, 03-21 |
|---|---:|---:|---:|---:|
| catalog events found | 13 / 13 | 61 / 64 | 13 / 13 | 62 / 64 |
| origin time | 0.029 s | 0.025 s | 0.005 s | 0.027 s |
| epicentre | 0.21 km | 0.23 km | 0.18 km | 0.22 km |
| depth | 0.15 km | 0.15 km | 0.06 km | 0.11 km |

The locations hold up. The events in the cluster that both report are 0.15 km
apart in the median.

Qseek reports more detections on both days, but many of them are echoes: weaker
detections within 5 s of a stronger one. Of its 549 pick-supported detections
on 2024-03-21, 100 are of this kind. Only two of these lie within 3 km of the
cluster, the others mostly 10 to 15 km away, at about half the strength. The
time-shifted day cannot reveal them, because it has no coherent events that
could cause any. So the table also counts the events in the cluster (within
3 km of 50.373° N, 12.486° E, 10.1 km depth) without echoes:

| false alarms allowed | | Lassie, 03-20 | Qseek, 03-20 | Lassie, 03-21 | Qseek, 03-21 |
|---:|---|---:|---:|---:|---:|
| 0 | all detections | 105 | 101 | 383 | 397 |
| | cluster, no echoes | 94 | 85 | 372 | 380 |
| 5 | all detections | 115 | 131 | 403 | 507 |
| | cluster, no echoes | 97 | 89 | 385 | 422 |
| 20 | all detections | 131 | 149 | 455 | 545 |
| | cluster, no echoes | 105 | 93 | 428 | 436 |

- **Neither detector is ahead on both days.** Lassie has 9 to 13 % more cluster
  events on 2024-03-20, Qseek 2 to 10 % more on 2024-03-21.
- **Lassie misses events that follow each other closely.** From the moment the
  image function rises above the threshold, its peak search takes only the
  strongest peak of the next 16.8 s. Of the 48 cluster events that only Qseek
  has on 2024-03-21 at five false alarms, 29 lie that close to a Lassie
  detection; the others are too weak for Lassie's threshold.
- **The missed catalog events:** Lassie misses one of magnitude 0.29, 9 s before
  a stronger one. Both miss one 3.4 s after another of similar size, and both
  are 2.3 s off the only PRU entry, which is probably imprecise.
- **The false alarm test is harder on a busy day.** The time shifts spread every
  earthquake over nine moments, so the shifted day is almost three times as
  noisy as the real one. It was run with the real day's threshold.

Both days show the same cluster, so another region is still untested.

### Events close together

Shortening Lassie's search time does not solve the problem of close events. At
8 s, echoes appear on 2024-03-20, and below that the search ends before the
actual maximum: at 4 s the median epicentre error of that day grows to 3.5 km.

`--lassie-peaks strongest` uses another rule. It takes the highest peak of the
day first, drops all others within 8.4 s before and after it, and continues
with the next highest. The total span is Lassie's own 16.8 s. Separate events
in the cluster, counted as above:

| false alarms allowed | | Lassie's rule | strongest first | Qseek |
|---:|---|---:|---:|---:|
| 0 | 2024-03-20 | 94 | 97 | 85 |
| | 2024-03-21 | 372 | 393 | 380 |
| 5 | 2024-03-20 | 97 | 100 | 89 |
| | 2024-03-21 | 385 | 406 | 422 |
| 20 | 2024-03-20 | 105 | 109 | 93 |
| | 2024-03-21 | 428 | 445 | 436 |

- In the whole search volume, the strongest-first rule gives 110 detections without a
  false alarm on 2024-03-20 (at 44 MAD), Lassie's rule 105. This is the number in the
  README; `scripts/compare_methods.py strongest` prints it.
- At 50 MAD there are still no false alarms on either day, with 103 detections
  instead of 100 and 373 instead of 357.
- The median errors in origin time and epicentre stay the same to within
  0.001 s and 0.01 km. On 2024-03-21 it finds 62 of the 64 catalog events instead of 61.
- Most of the added events are real: without false alarms, 377 of the 393 on
  2024-03-21 are among Qseek's pick-supported detections (before: 361 of 375).
- Spans of 14 to 20 s give similar results. At 12 s and less, more detections
  appear outside the cluster on 2024-03-20.
- Two events less than 8.4 s apart still count as one.

Pyrocko's `Trace.peaks2` is meant to follow this rule but returns points on the
flanks of the peaks, so it is not used.

## Another source region: Oelsnitz/Triebel

In December 2020 a swarm was active south of Triebel, southwest of Oelsnitz,
about 25 km west of the sources of March 2024, while a larger one continued near
Luby. The extended Lassie and Qseek were run on two of its days with the settings
of the guide (40 MAD with the minimum of 3, `--lassie-refine 250`,
`--lassie-peaks strongest`) and nine open stations: SX.GUNZ, MULD, ROHR, TANN,
TRIB, WERD and WERN, TH.PLN and CZ.NKC. SX.TRIB is 1.6 km from the swarm.

The reference at Triebel is the manual catalog of S. Wendt, Collm observatory
(Leipzig), which used up to 17 stations, some of them not open. Neither program
used it for this table. An event counts as found when a detection of its own lies within
2 s. The station terms were learned from the WBNET events of eight other days.

| | 2020-12-22 Lassie | 2020-12-22 Qseek | 2020-12-31 Lassie | 2020-12-31 Qseek |
|---|---:|---:|---:|---:|
| Detections (Qseek: pick-supported) | 172 | 293 | 293 | 411 |
| of these within 5 s of a stronger one | 0 | 131 | 0 | 138 |
| False alarms on the time-shifted day | 5 | 2 | 14 | 2 |
| **Triebel:** manual events found | 44 of 76 | 42 of 76 | 70 of 95 | 67 of 95 |
| with ML ≥ 0 | 23 of 26 | 24 of 26 | 16 of 18 | 17 of 18 |
| Separate detections within 5 km | 45 | 42 | 68 | 65 |
| of these in the manual catalog | 43 | 40 | 67 | 65 |
| Median error, epicentre / depth [km] | 0.34 / 0.35 | 0.34 / 0.39 | 0.37 / 0.35 | 0.33 / 0.39 |
| **Luby:** WBNET events found | 40 of 42 | 42 of 42 | 48 of 54 | 50 of 54 |
| Median error, epicentre / depth [km] | 0.10 / 0.10 | 0.12 / 0.13 | 0.13 / 0.10 | 0.08 / 0.06 |

- Nearly all detections at Triebel are confirmed by the manual catalog. The two
  that are missing in it on 2020-12-22 were found by both programs.
- Most of the missed events are smaller than ML -0.4. Those with ML ≥ 0 all lie
  within 7 s of a stronger event at one of the two sources.
- Some weak detections lie between the two sources. Qseek places most of them at
  or near Luby, so they are probably badly located and not a third source.
- With at most 5 false alarms, Lassie and Qseek give 167 and 168 separate events
  at the two sources on the first day. On the second, Qseek is ahead with 272 to
  252.
- Without station terms, the median depth error at Triebel on 2020-12-22 is
  0.90 km for Lassie and 1.07 km for Qseek.

**Terms from another catalog.** For 2020-12-31 the terms were also learned from
the Collm catalog, which has 185 events at Triebel on the other eight days; WBNET
has 48. Of its 261 events in the whole search volume, 186 had enough picks to be
used. The median depth error at Triebel falls to 0.25 km for Lassie and 0.20 km
for Qseek, and the number of events found stays the same to within one. At Luby
the locations then agree with the Collm catalog instead of WBNET. The two
catalogs differ there by about 0.6 km and 1 km in depth, and the terms cannot
tell which is right. These terms are made with `ssst-terms --catalog`, see
[Other days, stations and regions](guide.md#other-days-stations-and-regions).

The false alarms of 2020-12-31 were counted with the terms from the Collm
catalog.

Catalog: Wendt, S. (2025), *Earthquakes in Saxony (Germany) and surroundings from
2006 up to 2023 -- onsets and locations*, Universität Leipzig,
[doi:10.25532/OPARA-771](https://doi.org/10.25532/OPARA-771), CC BY-NC-ND 4.0. It
is not part of this repository.

## A third region: the Mörsdorf swarm in the Hunsrück

A swarm has been active near Mörsdorf since 2024 (Laumann et al. 2026). The two
days with the most events in its catalog, 14 each, were run with the settings of
the guide, `--center 50.10 7.355` and nine open stations at 12 to 38 km: BQ.BGG
and NAST, LE.PYRM, BEUR, OCHT, ABH, OMED and LAGB, and 2D.DREA. The catalog was made with
Qseek and up to 55 stations and relocated with HypoDD, so it is not independent
of Qseek. The station terms were learned from it, from 67 events on the other
eleven days.

| | 2024-11-02 Lassie | 2024-11-02 Qseek | 2025-09-28 Lassie | 2025-09-28 Qseek |
|---|---:|---:|---:|---:|
| Catalogued events found | 14 of 14 | 14 of 14 | 14 of 14 | 14 of 14 |
| Further events within 5 km of the swarm | 5 | 6 | 3 | 7 |
| False alarms on the time-shifted day | 0 | 2 | 0 | 0 |
| Median error, epicentre / depth [km] | 0.13 / 0.22 | 0.10 / 0.19 | 0.15 / 0.29 | 0.11 / 0.17 |
| the same without station terms [km] | 1.97 / 0.58 | 1.96 / 0.42 | 1.98 / 0.58 | 2.14 / 0.40 |

- **The further events are real.** There are 14 in all. Their waveforms resemble
  those of catalogued events of the day (correlation 0.39 to 0.79, median of six
  stations); noise reaches at most 0.18.
- **Events close together:** Lassie misses one of them, about magnitude 0.6,
  because a stronger event came 5.6 s earlier. In this volume it keeps only the
  strongest event within about 11 s.
- **The errors show consistency, not absolute accuracy,** because the terms come
  from the same catalog. Without them, both programs place the swarm about 2 km
  southeast of it.
- **Ochtendung zone:** on 2024-11-02 Lassie also found 31 of the 32 events of the
  East Eifel catalog (Petersen et al. 2026), most of them 24.5 km north of the
  swarm. Qseek discards detections at the edge of the search volume.
- **Velocity model:** the start model of Zhang et al. (2025), Vp/Vs 1.61. The
  recordings give 1.616 ± 0.007. The Eifel model of the Qseek supplement has 1.53
  and doubles the misfit of the arrival times (0.30 instead of 0.15 s).

Sources: paper [doi:10.1785/0320260021](https://doi.org/10.1785/0320260021), its
catalog [doi:10.5281/zenodo.20037987](https://doi.org/10.5281/zenodo.20037987),
East Eifel catalog
[doi:10.5281/zenodo.21337033](https://doi.org/10.5281/zenodo.21337033), velocity
model [zenodo.org/records/14832044](https://zenodo.org/records/14832044).

## Magnitudes

Tested on six days in three source regions with `lassie3 magnitudes` and its
default settings (see the [guide](guide.md#magnitudes)). The table gives own minus catalog magnitude,
median and scatter, for the events both have:

| Day | Detections | with magnitude, `iaspei` / regional scale | Catalog (common events) | `iaspei` | regional scale |
|---|---:|---:|---|---:|---:|
| 2020-12-22 | 172 | 72 / 140 | Collm (31 / 46) | -0.04 ± 0.06 | +0.34 ± 0.11 |
| | | | WBNET (44 / 49) | -0.28 ± 0.08 | -0.02 ± 0.07 |
| 2020-12-31 | 293 | 144 / 246 | Collm (56 / 77) | -0.09 ± 0.05 | +0.32 ± 0.07 |
| | | | WBNET (63 / 63) | -0.33 ± 0.15 | -0.03 ± 0.07 (calibrated) |
| 2024-03-20 | 148 | 56 / 104 | WBNET (11 / 11) | -0.25 ± 0.09 | -0.01 ± 0.09 (calibrated) |
| 2024-03-21 | 514 | 201 / 368 | WBNET (62 / 62) | -0.36 ± 0.08 | -0.05 ± 0.08 |
| 2024-11-02 | 72 | 29 / 50 | Mörsdorf (13 / 13) | -0.20 ± 0.11 | -0.22 ± 0.11 |
| 2025-09-28 | 24 | 14 / 15 | Mörsdorf (12 / 12) | -0.35 ± 0.30 | -0.37 ± 0.29 |

The regional scale is `webnet` for the first four days and `uk-short-distance` for
Mörsdorf.

- **`iaspei` reproduces the Collm magnitudes, `webnet` those of WBNET.** The two
  catalogs themselves differ by about 0.35 for the same events, so always name the
  scale with a magnitude.
- **`webnet` has a calibrated constant.** The sources at hand contradict each other
  about it. It was set to -1.92 from 2020-12-31 and 2024-03-20; the other two days
  are the independent test.
- **Mörsdorf:** the small events come out lower than in the catalog, by up to 0.8,
  the two largest of 2025-09-28 0.2 higher. The recordings support the lower values: the
  event of 2024-11-02 06:15:54 is 0.5 to 0.9 units smaller than that of 04:54:01
  at each of six stations, but the catalog gives 0.53 and 0.55. Unfiltered, such
  events hardly exceed the noise, which has probably raised their catalog values.
- **Check against Qseek's own magnitudes** (`LocalMagnitude`, switched off in the
  runs here), same events above ML 0.3 of 2020-12-31, same formulas and nearly the
  same filters: 198 station magnitudes for `webnet` differ by +0.004 in the median,
  90 % by less than 0.01 from that. 166 for `southwest-germany` differ by +0.065,
  mostly because Qseek takes half of peak-to-peak instead of the largest deflection;
  with its definition 0.006 remain. Single stations differ by up to 0.24.
- **High-pass:** 2 Hz instead of 1 Hz gives a magnitude to more events (97
  instead of 72 on 2020-12-31 with `iaspei` and a signal-to-noise ratio of 3) and
  lowers the magnitudes by 0.02 to 0.04. The largest event tested has ML 2.3.
- **Stations:** GQ.LNDWU gives magnitudes 0.5 to 0.9 too high. Its StationXML file
  contradicts itself by a factor of 1.7 (0.24 units), about which the program warns; the
  rest is unexplained. The median limits the effect, and `station_corrections` can
  remove it.
- **A magnitude does not confirm an event.** The smallest events have none, because
  fewer than three stations stand out from the noise.

Sources: IASPEI (2013),
[Summary of Magnitude Working Group recommendations](http://download.iaspei.org/commissions/CSOI/Summary_WG_recommendations_20130327.pdf);
Luckett et al. [doi:10.1093/gji/ggy484](https://doi.org/10.1093/gji/ggy484);
Butcher et al. [doi:10.1785/0120160225](https://doi.org/10.1785/0120160225);
Stange [doi:10.1007/s10950-006-9010-6](https://doi.org/10.1007/s10950-006-9010-6),
coefficients as in Qseek; Horálek et al.
[doi:10.1023/A:1022198406514](https://doi.org/10.1023/A:1022198406514).
