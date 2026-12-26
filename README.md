# lassie3

**Find and locate small earthquakes in continuous seismic recordings.**

lassie3 extends the earthquake detector [Lassie](https://git.pyrocko.org/pyrocko/lassie)
with a neural network, a finer search and travel-time corrections. It then compares the
result with the newer detector [Qseek](https://github.com/pyrocko/qseek) on the same data.

![Depth sections of 13 earthquakes: Lassie as shipped puts them up to 8 km too shallow or 2 km too deep, the extended Lassie and Qseek put them within a few hundred metres of the catalog.](docs/images/overview.png)

*Thirteen earthquakes of 20 March 2024 on the German–Czech border, and where each program puts them.*

## What it does

Lassie and Qseek need no list of arrival times. They shift and stack the recordings
of all stations for every possible source and report where the sum peaks. lassie3
adds to Lassie, each as an option of its own:

- **PhaseNet signals:** a [neural network](https://doi.org/10.1093/gji/ggy423) marks the P and S waves, instead of Lassie's amplitude ratios.
- **Octree search:** the 2 km grid is refined to 250 m around every candidate.
- **Station terms:** travel-time corrections, learned from earthquakes with known locations.
- **Magnitudes:** five scales are included, and you can add your own.

Because every part can be switched on alone, you can see which one matters. And
false alarms are counted, not guessed: in the tests, each method also ran on a day
whose stations were shifted in time, where every detection is false.

| 2024-03-20, nine stations | Lassie v1 | lassie3 | Qseek with station terms |
|---|---:|---:|---:|
| Detections without a false alarm | 19 | **110** | 101 |
| Catalogued earthquakes among them | 10 of 13 | **13 of 13** | **13 of 13** |
| Median error on the map / in depth | 2.1 / 2.2 km | 0.2 / 0.15 km | 0.2 / 0.1 km |

This is one day with 13 earthquakes in one place, and the station terms come from the
same catalog. Tests on five more days in three regions agree; on busier days Qseek often
finds a few percent more. See [Results](docs/results.md).

## Installation

You need a Mac with Apple silicon, macOS 14 or newer and [Homebrew](https://brew.sh).
[macOS 13](docs/guide.md#good-to-know) works with an extra step; Intel Macs and Linux are
not set up.

```sh
brew install uv go-task libomp
git clone https://github.com/torstendahm/lassie3.git
cd lassie3
task sync
```

## Quick start

This reproduces the middle panel of the picture. The data are open, but large: 5.8 GB
for nine stations and 14 days. Failed downloads from the networks WB, 6A and 1D are
expected, because those stations are restricted.

```sh
task data:download
source .venv/bin/activate

lassie3 prepare          # waveforms, stations and velocity model of 2024-03-20
lassie3 ssst-terms       # station terms, learned from the other 13 days
lassie3 fetch-catalog    # the reference catalog, from the ISC

lassie3 --tag my-run --lassie-cf phasenet --lassie-refine 250 --lassie-peaks strongest \
    --station-terms run-lassie --lassie-mad-multiple 40

lassie3 --tag my-run summary
```

After the download this takes about 10 minutes on an Apple M2. `summary` then reports
119 detections, among them all 13 catalogued earthquakes:

```
"lassie": {
  "reference_events": 13,
  "recovered": 13,
  ...
  "origin_time_median_s": 0.03,
  "epicentre_median_km": 0.21,
  "depth_median_km": 0.15,
  ...
```

The detections are in `results/lassie/eger-2024-03-20-my-run.turd/`. For their
magnitudes, run

```sh
lassie3 --tag my-run --station-terms magnitudes --scale webnet
```

**Your own data:** `--data-dir` names a folder with miniSEED and StationXML files,
`--center LAT LON` the region. The [guide](docs/guide.md#other-days-stations-and-regions)
explains the rest.

**The comparison with Qseek:** `task all` runs both programs as shipped, `task ssst`
both with station terms.

## Documentation

| | |
|---|---|
| [User guide](docs/guide.md) | all options, choosing the threshold, magnitudes, your own data |
| [Results](docs/results.md) | what each extension gains, two more regions, magnitudes |
| [Lassie v1 and Qseek compared](docs/comparison.md) | both programs on identical inputs, and what the numbers do not show |
| [Data and setup](docs/data-and-setup.md) | stations, velocity model, problems in other packages and how they are avoided |

## Credits and licence

Built on [Lassie](https://git.pyrocko.org/pyrocko/lassie), [Qseek](https://github.com/pyrocko/qseek)
and [Pyrocko](https://pyrocko.org), which run unmodified, and on PhaseNet from
[SeisBench](https://github.com/seisbench/seisbench). The comparison was started in
[romnn/lassie3](https://github.com/romnn/lassie3). Licensed under the [GPL 3](LICENSE).
