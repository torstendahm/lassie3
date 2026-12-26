# lassie3

**Find and locate small earthquakes in continuous seismic recordings.**

lassie3 extends the earthquake detector [Lassie](https://git.pyrocko.org/pyrocko/lassie)
(version 1) with a neural network, a finer search and travel-time corrections, and
compares it with the newer detector [Qseek](https://github.com/pyrocko/qseek).

Use it if you work with Lassie, or want to see what each of these parts contributes. If
you just need a detector, Qseek does about as well.

![Depth sections of 13 earthquakes: Lassie v1 puts them up to 8 km too shallow or 2 km too deep, lassie3 and Qseek put most of them within a few hundred metres of the catalog.](docs/images/overview.png)

*Thirteen earthquakes of 20 March 2024 on the German–Czech border, and where each program puts them.
Lassie v1 is shown with its default threshold; the table below uses stricter ones.*

## What it does

Lassie and Qseek need no list of arrival times. They shift and stack the recordings
of all stations for every possible source and report where the sum peaks. lassie3
adds to Lassie v1, each as an option of its own:

- **PhaseNet signals:** a [neural network](https://doi.org/10.1093/gji/ggy423) marks the P and S waves, instead of Lassie's amplitude ratios.
- **Octree search:** the 2 km grid is refined to 250 m around every candidate.
- **Station terms:** travel-time corrections, learned from earthquakes with known locations.
- **Strongest first:** detections are chosen by strength, so that fewer earthquakes close in time are lost.

Magnitudes are calculated afterwards, with one of five included scales or your own.

**Which part matters?** PhaseNet brings the detections: 96 instead of 19 without a false
alarm. The octree and the station terms bring the accuracy, but only together: 0.2 km
instead of 0.7 or 1.0 km with one of them.

False alarms are counted, not guessed. In the tests, each method also ran on a day whose
stations were shifted in time, where every detection is false. The table uses the lowest
threshold that leaves none there; lassie3 and Qseek both use station terms.

| 2024-03-20, nine stations | Lassie v1 | lassie3 | Qseek |
|---|---:|---:|---:|
| Detections without a false alarm | 19 | 110 | 101 |
| Catalogued earthquakes among them | 10 of 13 | 13 of 13 | 13 of 13 |
| Median error on the map / in depth | 2.1 / 2.2 km | 0.2 / 0.15 km | 0.2 / 0.1 km |

This is one day with 13 earthquakes in one place, and the station terms come from the
same catalog. On five more days in three regions, lassie3 and Qseek find practically the
same number of catalogued earthquakes. See [Results](docs/results.md).

## Installation

You need a Mac with Apple silicon, macOS 14 or newer and [Homebrew](https://brew.sh).
Intel Macs and Linux are not set up.

```sh
brew install uv go-task libomp
git clone https://github.com/torstendahm/lassie3.git
cd lassie3
task sync
.venv/bin/lassie3 --help    # to check the installation
```

## Quick start

This locates the 13 earthquakes as in the middle panel of the picture. The data are open, but large: 5.8 GB
for nine stations and 14 days. Failed downloads from the networks WB, 6A and 1D are
expected, because those stations are restricted.

```sh
task data:download
source .venv/bin/activate

lassie3 prepare          # waveforms, stations and velocity model of 2024-03-20
lassie3 ssst-terms       # station terms, learned from the other 13 days
lassie3 fetch-catalog    # the reference catalog, from the ISC

# detect and locate, with a threshold of 40 times the noise level
lassie3 --tag my-run \
    --lassie-cf phasenet --lassie-refine 250 --lassie-peaks strongest --station-terms \
    run-lassie --lassie-mad-multiple 40

lassie3 --tag my-run summary
```

After the download this takes about 10 minutes on an Apple M2. You get 119 detections,
about 8 of them false alarms, and all 13 catalogued earthquakes. From the output of
`summary`, whose Qseek part stays empty until Qseek has run:

```
"reference_catalog": {
  ...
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

**Your own data:** choose them with `--data-dir`, `--day`, `--center LAT LON` and a
`--velocity-model` of the region. The [guide](docs/guide.md#other-days-stations-and-regions)
shows how the files have to be arranged.

**The comparison with Qseek:** `task all` runs both programs as shipped; after it,
`task ssst` runs both with station terms.

## Documentation

| Document | Content |
|---|---|
| [User guide](docs/guide.md) | the options, choosing the threshold, magnitudes, your own data |
| [Results](docs/results.md) | what each extension gains, two more regions, magnitudes |
| [Lassie v1 and Qseek compared](docs/comparison.md) | both programs on identical inputs, and what the numbers do not show |
| [Data and setup](docs/data-and-setup.md) | stations, velocity model, problems in other packages and how they are avoided |

## Credits and licence

lassie3 is an add-on to Lassie, not a changed copy of it. It installs the original
[Lassie](https://git.pyrocko.org/pyrocko/lassie), [Qseek](https://github.com/pyrocko/qseek)
and [Pyrocko](https://pyrocko.org) and adds everything new in its own code. Without the
new options, you get the search of Lassie v1.

PhaseNet comes from [SeisBench](https://github.com/seisbench/seisbench). The project
started as [romnn/lassie3](https://github.com/romnn/lassie3). It is licensed under the
[GPL 3](LICENSE).
