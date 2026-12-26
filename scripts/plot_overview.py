"""The figure at the top of the README: at what depth each program puts the 13 catalogued earthquakes.

Reads the runs of 2024-03-20 made by `task all`, `task ssst` and the README's quick start (tag `my-run`).

    uv run python scripts/plot_overview.py
"""

from collections import Counter
from dataclasses import replace

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from pyrocko import orthodrome as od

from lassie3.compare import read_lassie, read_qseek
from lassie3.reference import accuracy, load, match
from lassie3.settings import PROJECT_DIR, RunSettings

BASE = RunSettings()
PANELS = (
    ("Lassie v1, as shipped", read_lassie, ""),
    ("Lassie, extended here", read_lassie, "my-run"),
    ("Qseek, same station terms", read_qseek, "ssst"),
)
INK, MUTED, GRID, ACCENT = "#222222", "#666666", "#e4e4e4", "#1f6feb"


def main() -> None:
    reference = load(BASE)
    lat0, lon0 = (np.mean([event[key] for event in reference]) for key in ("lat", "lon"))

    def place(lat: float, lon: float, depth: float) -> tuple[float, float]:
        """Kilometres east of the earthquakes' centre, and depth."""
        return round(float(od.latlon_to_ne(lat0, lon0, lat, lon)[1]) / 1e3, 2), round(depth / 1e3, 2)

    plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.edgecolor": MUTED,
                         "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED})
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.6), sharex=True, sharey=True, facecolor="white")
    for axis, (title, read, tag) in zip(axes, PANELS):
        pairs = match(read(replace(BASE, tag=tag)), reference)
        found = [(place(e["lat"], e["lon"], e["depth"]), place(m.lat, m.lon, m.depth)) for e, m in pairs if m]
        for (x0, y0), (x1, y1) in found:
            axis.plot((x0, x1), (y0, y1), color=ACCENT, lw=1, alpha=0.35, zorder=2)
        spots = Counter(spot for _, spot in found)
        axis.scatter(*zip(*spots), s=70, c=ACCENT, edgecolors="white", linewidths=1.5, zorder=3,
                     label="located by the program")
        axis.scatter(*zip(*(place(e["lat"], e["lon"], e["depth"]) for e in reference)), s=55, c=INK, marker="+",
                     linewidths=1.3, zorder=4, label="the 13 earthquakes in the catalog")
        if len(spots) < len(found) and tag == "":
            for spot, count in spots.items():
                if count > 1:
                    axis.annotate(f"×{count}", spot, xytext=(8, 5), textcoords="offset points")
        errors = accuracy(pairs)
        axis.set_title(f"{title}\n", loc="left", fontsize=12, fontweight="bold")
        axis.text(0, 1.03, f"median error: map {errors['epicentre_median_km']:.2f} km, "
                           f"depth {errors['depth_median_km']:.2f} km", transform=axis.transAxes, color=MUTED, fontsize=9.5)
        axis.set_xlabel("east [km]")
        axis.grid(color=GRID, lw=0.8)
        axis.set_axisbelow(True)
        axis.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("depth [km]")
    axes[0].set_ylim(16, -1)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncols=2, frameon=False)
    fig.tight_layout(rect=(0, 0.07, 1, 1))

    out = PROJECT_DIR / "docs" / "images" / "overview.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=150)
    print(out)


if __name__ == "__main__":
    main()
