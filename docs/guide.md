# User guide

## Using the extended Lassie

This project adds four options to Lassie v1. The first three work on their
own, the last one needs `--lassie-refine`. Without them Lassie runs as before.
The installed Lassie package itself is not changed; the options are added by the code of
this project.

| Option | What it does | When to use it |
|---|---|---|
| `--lassie-cf phasenet` | stacks PhaseNet's P and S probabilities instead of Lassie's STA/LTA and wave packets | for more events and fewer false alarms |
| `--lassie-refine 250` | refines the grid around every candidate by an octree, here down to 250 m, with exact travel times | for locations finer than the grid |
| `--station-terms` | adds source-specific station terms (SSST) to the travel times | when events with known locations are available nearby |
| `--lassie-peaks strongest` | chooses the strongest detections first and drops others only within 8.4 s of them | for days with many events that follow each other closely |

Magnitudes are calculated afterwards, by a command of their own, for a choice of
magnitude scales: see "Magnitudes" below.

### Example: one day

Run these commands in the project folder. The environment has to be activated
once per terminal window:

```sh
source .venv/bin/activate

# 1. Prepare waveforms, stations and velocity model of the day
lassie3 --day 2024-03-20 prepare

# 2. Learn the station terms from the catalog events of the other days (optional, once)
lassie3 --day 2024-03-20 ssst-terms

# 3. Detect and locate
lassie3 --day 2024-03-20 --tag my-run \
    --lassie-cf phasenet \
    --lassie-refine 250 \
    --lassie-peaks strongest \
    --station-terms \
    run-lassie --lassie-mad-multiple 40 --force

# 4. Compare with the reference catalog
lassie3 --day 2024-03-20 fetch-catalog
lassie3 --day 2024-03-20 --tag my-run summary

# 5. Magnitudes (optional)
lassie3 --day 2024-03-20 --tag my-run --station-terms magnitudes --scale webnet
```

Options for the whole run come before `run-lassie`, those for the detection
after it. Step 3 takes about 8 minutes for a day of nine stations on an Apple
M2. The first run takes up to a minute longer, because the exact travel times are
computed once. For a quick try, add `--day 2024-03-21 --hours 1` to every
command; the first hour of 2024-03-20 has no catalogued earthquake. See
"Choosing the threshold" before judging the number of detections.

`summary` always has a part for Qseek too. It stays empty until `run-qseek` was run
for the day; without a Qseek run of the same tag, it shows the one without a tag.

`--tag` names the run. Choose a new name for every setup, because `--force`
overwrites an existing run of the same name.

### Results

Everything is written to `results/lassie/eger-2024-03-20-my-run.turd/`:

| File | Content |
|---|---|
| `events.list` | the detections as Pyrocko events, with latitude, longitude and depth; opens in Pyrocko's Snuffler |
| `detections.list` | one line per detection: number, date, time, strength, latitude and longitude of the *grid centre*, then north offset, east offset and depth in metres |
| `ifm/` | the image function of the scan |
| `refined/` | the image function after the refinement |

To get a table for a spreadsheet or for plotting:

```python
import csv
from lassie3.compare import read_lassie
from lassie3.settings import RunSettings

with open("my-run.csv", "w", newline="") as file:
    table = csv.writer(file)
    table.writerow(["time", "latitude", "longitude", "depth_km", "strength"])
    for event in read_lassie(RunSettings(tag="my-run")):
        table.writerow([event.time.isoformat(), round(event.lat, 5), round(event.lon, 5),
                        event.depth / 1000, round(event.strength, 3)])
```

### Choosing the threshold

`--lassie-mad-multiple` sets how far a detection has to stand above the noise,
in multiples of the noise level (MAD). A higher value gives fewer detections
and fewer false alarms.

With PhaseNet, the threshold also has a **minimum of 3**. One station adds at
most 2 to the image function, 1 for P and 1 for S, so a detection always needs
at least two stations. On quiet days a multiple of the noise alone can lie below
that. `run-lassie --lassie-min-threshold` changes the minimum, and 0 switches it
off. Lassie's own signals have a different scale and no minimum.

With the settings of the example and nine stations, three days gave these
detections; the false alarms were counted on the same day with the stations
shifted in time:

| `--lassie-mad-multiple` | 2024-03-20 | false alarms | 2024-03-21 | false alarms | 2020-12-22 | false alarms |
|---:|---:|---:|---:|---:|---:|---:|
| 30 (default) | 119 | 8 | 486 | 42 | 172 | 5 |
| 40 | 119 | 8 | 422 | 6 | 172 | 5 |
| 50 | 103 | 0 | 373 | 0 | 172 | 5 |
| 60 | 86 | 0 | 313 | 0 | 172 | 5 |

At every one of these levels, all 13 catalog events of the first day, 62 of the
64 of the second and 62 of the 66 of the third are found. With PhaseNet, 40 to 50
is therefore a good start. Without `--lassie-peaks strongest` the values are
slightly lower, 100 and 357 detections at 50 on the first two days. Lassie's own
signals need a lower multiple; there the default of 30 gave 38 detections and 1
false alarm on 2024-03-20.

The third day belongs to another source, the swarm near Oelsnitz/Triebel, and
is the reason for the minimum: it was so quiet that 40 MAD corresponds to 1.4,
less than one station can reach. Without the minimum, the run gives 297
detections there and 668 on the shifted day. In the example, 40 MAD corresponds
to 3.0. The minimum was chosen with these three days in view. On 2020-12-31,
which was not used for that, 40 MAD corresponds to 2.0; the minimum leaves 293
of 370 detections and 14 of 300 false alarms.

The noise level is measured on the run itself, so **use whole days**. A quiet
night hour alone has much less noise, and the threshold drops with it, down to
the minimum. An absolute threshold can be set with `--lassie-threshold` instead;
the minimum does not apply to it.

To try other values, a finished run does not have to be repeated. This works
at or above the value the run was made with. Close to the threshold, a new run
can differ by a detection or two:

```python
from lassie3.redetect import SavedRun
from lassie3.settings import RunSettings

run = SavedRun(RunSettings(tag="my-run"))
for multiple in (40, 50, 60):
    print(multiple, len(run.detect(max(run.level(multiple), 3.0))))  # 3.0: the minimum
```

A finished run is searched by the rule it was made with. `lassie_peaks="lassie"`
or `lassie_peaks="strongest"` in `RunSettings` applies the other one.

### Magnitudes

`magnitudes` is a follow-up step. It reads the detections of a finished run and
does not change them. Give it the same `--day`, `--tag`, `--station-terms` and
other options before the command as the run itself. For every event and station

1. PhaseNet picks P and S near the predicted arrivals. A station counts if one
   of them has a probability of 0.3 or more. The picks place the window;
   PhaseNet gives times and probabilities, but no amplitudes.
2. The recordings are restituted to ground motion with the StationXML files,
   high-pass filtered at 2 Hz and turned into what the scale asks for: velocity,
   displacement, or the trace of a Wood-Anderson seismograph.
3. The largest amplitude between P and 3 s after S is taken. It has to be twice
   the largest noise amplitude in the 5 s before P.

The event magnitude is the median of at least three stations.

**Choosing the scale:** `--scale` takes the name of a scale, several names, or
your own scale file:

```sh
# Which scales are there?
lassie3 magnitudes --list-scales

# One scale
lassie3 --day 2024-03-20 --tag my-run --station-terms magnitudes --scale iaspei

# Several scales side by side, the last one from your own file
lassie3 --day 2024-03-20 --tag my-run --station-terms \
    magnitudes --scale webnet iaspei my-scale.yaml
```

A new call replaces the magnitudes of the earlier one for the same run, so name
all scales you want to keep in one call. These scales come with the program:

| `--scale` | Made for | Amplitude | Distance [km] |
|---|---|---|---:|
| `iaspei` (default) | international standard, after Hutton and Boore (1987) | horizontal Wood-Anderson | 10 to 1000 |
| `uk-short-distance` | the same with a term for short distances, Luckett et al. (2019) | horizontal Wood-Anderson | 0 to 1000 |
| `new-ollerton` | very small, shallow events recorded nearby, Butcher et al. (2017) | horizontal Wood-Anderson | 0 to 17 |
| `southwest-germany` | southwest Germany, Stange (2006) | vertical Wood-Anderson | 10 to 1000 |
| `webnet` | West Bohemia/Vogtland, Horálek et al. (2000), constant calibrated here | velocity, all components | 0 to 100 |

Take the scale of the catalog you want to compare with: near the Czech border
`webnet` for WBNET, `iaspei` for Collm ([tested here](results.md#magnitudes)).
Elsewhere, `iaspei` is the standard; `uk-short-distance` also covers stations closer
than 10 km. Magnitudes of different scales differ by several tenths, so always name
the scale.

**Your own scale** is a small text file, here `my-scale.yaml` in the project folder:

```yaml
name: my-scale
reference: where it comes from
quantity: wood-anderson      # or velocity, displacement
wood_anderson: {period: 0.8, damping: 0.7, gain: 2080}
unit: mm                     # m, mm, um, nm; for velocity m/s, mm/s, um/s, nm/s
component: horizontal        # mean of both; or horizontal-max, vertical, total
distance: hypocentral        # or epicentral
range_km: [10, 200]
log_distance: 1.11           # ML = log10(A) + log_distance * log10(R)
per_km: 0.00189              #      + per_km * R
constant: 0.592              #      + constant
near_field: {factor: 0, decay_per_km: 0}      # + factor * exp(-decay_per_km * R)
station_corrections: {SX.ROHR: -0.24}         # added to the magnitude of the station
```

The gain has to match the constant: IASPEI uses nanometres of ground motion, gain
1 and -2.09; the same scale in millimetres on a seismograph of gain 2080 has 0.592.
Use the published pair.

The results are in `results/magnitudes/eger-2024-03-20-my-run-lassie/`:
`events.csv` (magnitude, error and number of stations per scale), `stations.csv`
(every amplitude and pick), `scales.yaml` (the scales and settings used),
`summary.md` and `magnitudes.png`. The figure compares with the fetched catalog and
with your own, given by `--catalog PATH` in the formats of `ssst-terms`.

- **More small events:** `--min-snr 1.5` or `--min-stations 2`.
- **Events above about magnitude 3:** use `--highpass 0.5`, because their energy
  reaches below 2 Hz. Clipped recordings are not recognised.
- **Qseek runs:** `--detector qseek`; its events with sufficient picks are used.

### Other days, stations and regions

The folders `data_moersdorf`, `data_oelsnitz_2020` and `catalogs` in the examples are
not part of the repository; replace them by your own. Where these data come from is
described in [Results](results.md).

- **Another day:** change `--day` in every command. The station terms of a day
  are learned from all other days, so the day itself never contributes. In the Python examples, add the day:
  `RunSettings(tag="my-run", day=datetime.date(2024, 3, 21))`.
- **Leaving out stations:** name them in step 1,
  `lassie3 --day 2024-03-20 prepare --blacklist SX.TRIB SX.WERD`, and repeat
  steps 2 and 3 as they are. Both detectors read the station list of step 1.
- **Another velocity model:** `--velocity-model FILE` in steps 1 to 3, in
  Pyrocko's `nd` format.
- **Other data:** put them into a folder of their own as
  `mseed/NET/STA/NET.STA.YYYY-MM-DD.mseed` and `stationxml/NET.STA.xml`, and
  start every command with `lassie3 --data-dir FOLDER --results-dir results/NAME`,
  so that they do not mix with the 2024 data. The scripts in `scripts/` use the
  standard folders only.
- **Another region:** the search volume reaches 25 km from 50.32° N, 12.35° E in
  each direction and 20 km down. `--center LAT LON` moves it, in steps 1 to 3
  and for `ssst-terms`. Give a velocity model of the region with
  `--velocity-model`, and use your own catalog for `ssst-terms`. PhaseNet, the
  refinement and the threshold rule need no change. Only `HH?` channels are read
  (`channels` in `src/lassie3/settings.py`). Example, the Mörsdorf swarm:

  ```sh
  lassie3 --center 50.10 7.355 --velocity-model data_moersdorf/zhang-initial-1d.nd \
      --data-dir data_moersdorf --results-dir results/moersdorf --day 2024-11-02 prepare
  ```

  Check Vp/Vs of the model first: a wrong ratio shifts all locations.
- **Your own catalog for the station terms:** `ssst-terms --catalog PATH` learns
  from it instead of WBNET. PATH is a Nordic file as written by SEISAN, a folder
  of them, or a CSV table with the columns `time` (UTC), `latitude`, `longitude`,
  `depth_km` and, if known, `magnitude`. Of its events, those inside the search
  volume on the other days with recordings are used:

  ```sh
  lassie3 --day 2020-12-31 --data-dir data_oelsnitz_2020 --results-dir results/oelsnitz \
      ssst-terms --catalog catalogs/Colm_Catalog
  ```

  The terms go to a folder that carries the name of the catalog, here
  `results/oelsnitz/ssst/eger-2020-12-31-Colm_Catalog/terms.json`. Give this file
  to step 3 with `--terms-file`, which takes the place of `--station-terms`.

### Good to know

- **Station terms belong to one velocity model and one source region.** Learn
  them again when either changes, or when you leave out or add stations;
  `ssst-terms` replaces the existing file. Farther than 3 km from the events
  they were learned from, only an average correction per station remains.
- **The locations follow the catalog the terms were learned from.** They improve
  on it only as far as its systematic errors allow; two catalogs that differ
  give two sets of locations, see
  [Another source region](results.md#another-source-region-oelsnitztriebel).
- **Without station terms, a refinement gains little** over a 1 km grid here,
  because the travel times then limit the location. With Lassie's own signals
  it gains little in any case, because they are too broad in time.
- **Disk space:** a run with refinement temporarily needs about 350 MB per day.
- **macOS 13:** the locked PyTorch 2.14 needs macOS 14. PyTorch 2.11 was used
  for the results in these documents. After installing it by hand, start the
  program as shown above and not with `uv run` or `task`, which would try to
  install the locked version again.

How these options were tested, and what they gain, is described in
[Results](results.md).

## Outputs

```
results/
  _stage/              inputs both detectors read (waveforms, stations, velocity model)
  lassie/<run>.turd/   detections.list, events.list, ifm/ stacks, figures/
  qseek/<run>/         csv/detections.csv, search.json, cake/ plots
  comparison-<run>.png        six-panel figure, including source-zone close-ups
  comparison-<run>-strict.png the same runs shown above stricter levels (`task plot:strict`)
  review-<run>.json           adversarial checks ([explained here](comparison.md#adversarial-review))
  ssst/eger-<day>/            station terms (terms.json), the picks behind them, terms.png
  comparison-<run>-ssst.png   the station-term pair in the six-panel layout (`-ssst-strict.png` above stricter levels)
  comparison-ssst-<run>.png   four-way figure: each detector with and without station terms
  compare-ssst-<run>.json     the four-way numbers
  magnitudes/<run>-<detector>/ events.csv, stations.csv, scales.yaml, summary.md, magnitudes.png
  archive-sx7/                seven-station variant runs and their figures ([explained here](data-and-setup.md#data))
```
