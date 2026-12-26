# Data, velocity model and setup

## Data

`task data:download` fetches StationXML and miniSEED for the 14 days from 2024-03-16
to 2024-03-29, 5.8 GB for the nine open stations.

**Nine stations are open data:** the seven SX stations plus two found later,
**CZ.NKC** (the Nový Kostel site, whose broadband STS-2 is published openly in
the Czech Regional Seismic Network on GEOFON while the same site's WB.NKC
stream stays restricted) and **GQ.LNDWU** (BGR's Landwüst borehole site).
LNDWU also records a 200 Hz rotational sensor (`HJ1-3`); only its `HH?`
channels are used, which the `HH?` channel selection in `RunSettings.channels`
enforces for every station. The WB (7), 6A (4) and 1D (1) stations remain
restricted at GEOFON and need an EIDA token, without which the download
reports `fail` for their waveforms and fetches only the metadata:

```sh
EIDA_TOKEN=~/.eidatoken task data:download
```

Geometry matters for the result, not just the station count. The reference
events of 2024-03-20 lie at 50.37°N 12.49°E, ~10 km deep, near Klingenthal on
the German–Czech border, about 15 km north of Nový Kostel. The SX stations see
that source from the north-west quadrant only, at 5–25 km (TANN 5 km N, MULD
7 km NW, GUNZ 11 km W, WERN 12 km SW; WERD, ROHR and TRIB further out), so the
seven-station array has no southern or eastern coverage and depth is poorly
constrained. NKC (16 km S) and LNDWU (17 km SW) add the southern azimuths; the
east stays empty, and no open station sits above the source.

`task data:inventory` reports which stations actually have data for a given day.

`task prepare` writes one station list per day, and both detectors read that
file. To leave stations out, stage the day without them and start both runs by
hand, because the tasks stage the day again with every station:

```sh
uv run lassie3 prepare --blacklist CZ.NKC GQ.LNDWU
uv run lassie3 --tag seven run-lassie
uv run lassie3 --tag seven run-qseek
```

2024-03-20 is the default because all nine open stations have uninterrupted
100 Hz `HH?` coverage that day.

**The first part of [the comparison](comparison.md), up to "Nine stations and
station terms", was computed with the seven SX stations**, before
CZ.NKC and GQ.LNDWU were downloaded. Those runs are kept under the tag `sx7`
(`results/lassie/eger-2024-03-20-sx7.turd`, `results/qseek/eger-2024-03-20-sx7`,
`results/comparison-eger-2024-03-20-sx7.png`; the tagged variants and sweeps
under `results/archive-sx7/`), and `lassie3 --tag sx7 summary|review|plot`
reads them. Every untagged run from now on includes all nine stations.

## Velocity model

`RunSettings.WEST_BOHEMIA_ND` is an approximate layered model for the West
Bohemia / Vogtland region, not a verbatim published one. Both detectors read the
same file, so substituting your own keeps the comparison fair:

```sh
uv run lassie3 --velocity-model my_model.nd run-qseek
```

## The original packages

The source code of Lassie, Qseek and pyrocko is not changed; everything lassie3 adds
is in its own code, in `src/lassie3`. Every installed `.py` file was
compared byte-for-byte against a clean checkout of the locked commit (Lassie
14/14, Qseek 115/115, pyrocko 347/347 identical), nothing in `src/lassie3`
monkeypatches them, and the C extensions are compiled from the upstream
sources. The only changes are build flags (below) and, from `doctor`, which
copy of `libomp.dylib` the compiled extensions load — linkage, not code. The
boundary de-emphasis for Lassie and the pick filter for Qseek are applied when
reading the catalogs, after both detectors have finished. The station-term
variants add code, but only through the two tools' own extension points (a
`Shifter` subclass, a `TravelTimeCorrections` subclass), and so do the PhaseNet
signals (an `IFC` subclass); the baseline runs use none of them. For the refinement,
a run also records what Lassie's signals return, by wrapping their `preprocess`
method in that run (`Recording` in `src/lassie3/refine.py`).

## Upstream workarounds

Five upstream problems are worked around in this project rather than patched
in the dependencies:

1. **OpenMP conflict (crashes Qseek).** Qseek's C extensions link Homebrew's
   `libomp`; PyTorch loads its own. Two OpenMP runtimes in one process segfault
   as soon as PhaseNet touches a tensor. `lassie3 doctor` repoints Qseek's
   extensions at PyTorch's copy, and `run-qseek`, `ssst-terms`, `magnitudes`
   and `run-lassie` with PhaseNet do the same before they load either library.
   **`uv sync` reverts it**, which is why `task sync` runs `doctor` after.
2. **`Search.init_rundir` calls `Path.move`**, which pathlib does not provide,
   so `--force` cannot use Qseek's own no-backup path. `run_qseek.run` removes
   the run directory itself instead.
3. **pyrocko builds its stacker single-threaded on macOS.** Its `setup.py`
   enables OpenMP only if `cc -fopenmp` compiles, which Apple clang refuses, so
   `parstack` — most of Lassie's runtime — ignored `nparallel` entirely. The
   `pyrocko` entry in `[tool.uv.extra-build-variables]` passes the Apple-clang
   spelling (`-Xpreprocessor -fopenmp`, `-lomp`) instead. Two traps inside that
   fix: a `CFLAGS` variable *replaces* the interpreter's flags on macOS, silently
   dropping `-O3` (8x slower per thread) unless they are repeated; and `uv`
   reuses a previously built wheel after the variables change, so a real
   rebuild needs `uv sync --reinstall-package pyrocko --no-cache`. `doctor`
   then repoints all twelve pyrocko extensions at PyTorch's `libomp`, the same
   way it handles Qseek's.
4. **Lassie stops at a data gap in integer waveforms.** It fills gaps with
   zeros, but joins the pieces of a channel in place as floats, which numpy
   refuses for integer samples. `prepare` therefore stores channels that come
   in several pieces as floats, with the same values. The zeros are also a step
   for a sensor with an offset, which PhaseNet can take for an onset. With
   `--lassie-cf phasenet`, gaps longer than 0.5 s are bridged by a straight
   line, and no onset is accepted within 1 s of them. Lassie's own signals
   still see the zeros. In this data set only CZ.NKC on 2024-03-21 has a gap
   (2 s); no run of 2024-03-20 is affected.
5. **Qseek hangs when a waveform file has changed since its last run.** It
   reads through Squirrel's index without checking it, and an error while
   loading never reaches the search, which waits forever. `run-qseek` refreshes
   the index of the staged files first.

Three further pins live in `pyproject.toml` with comments: `setuptools<81` for
Lassie's build, `matplotlib<3.11` for `pyrocko.gui`, and the Homebrew libomp
include/lib paths Qseek needs at build time (Apple-Silicon-specific).
